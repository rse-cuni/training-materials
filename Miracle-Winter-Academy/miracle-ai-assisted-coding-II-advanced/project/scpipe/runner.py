"""Run a configured pipeline: read the input, run the steps in order, write the results."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from pathlib import Path

from anndata import AnnData

from scpipe.config import PipelineConfig
from scpipe.context import RunContext
from scpipe.io.readers import guess_format, read_input
from scpipe.provenance import git_commit, sha256_of
from scpipe.registry import get_step

log = logging.getLogger(__name__)

PACKAGE_DIR = Path(__file__).resolve().parent


@dataclass
class RunResult:
    adata: AnnData
    output_dir: Path
    report_path: Path
    manifest_path: Path
    h5ad_path: Path | None


def run_pipeline(config: PipelineConfig, *, stop_after: str | None = None, write_h5ad: bool = True) -> RunResult:
    """Run every step of ``config``; with ``stop_after``, stop after that step."""
    if stop_after is not None and stop_after not in [name for name, _ in config.steps]:
        raise ValueError(f"stop_after={stop_after!r} is not a step of this pipeline")

    out = config.output_dir
    out.mkdir(parents=True, exist_ok=True)
    ctx = RunContext(output_dir=out, seed=config.seed)
    ctx.report.title = f"scpipe report: {config.name}"
    ctx.provenance.scpipe_commit = git_commit(PACKAGE_DIR)
    ctx.provenance.config = {
        "name": config.name,
        "source": str(config.source) if config.source else None,
        "sha256": sha256_of(config.source) if config.source else None,
        "seed": config.seed,
    }

    fmt = config.input_format or guess_format(config.input_path)
    adata = read_input(config.input_path, fmt)
    ctx.provenance.input = {"path": str(config.input_path), "format": fmt,
                            "sha256": sha256_of(config.input_path),
                            "n_obs": adata.n_obs, "n_vars": adata.n_vars}
    ctx.report.add_text("Input", f"{config.input_path.name} ({fmt}): {adata.n_obs} cells x {adata.n_vars} genes.")

    for name, params in config.steps:
        step = get_step(name)
        ctx.current_step = name
        ctx.provenance.start_step(name, params)
        log.info("step %s", name)
        started = time.perf_counter()
        adata = step.func(adata, params, ctx)
        ctx.provenance.finish_step(name, time.perf_counter() - started, adata.n_obs, adata.n_vars)
        if name == stop_after:
            log.info("stopping after %s", name)
            break
    ctx.current_step = None

    report_path = out / "report.md"
    manifest_path = out / "manifest.json"
    ctx.report.write(report_path)
    ctx.provenance.write(manifest_path)
    h5ad_path = None
    if write_h5ad:
        h5ad_path = out / "result.h5ad"
        adata.write_h5ad(h5ad_path)
    log.info("results in %s", out)
    return RunResult(adata, out, report_path, manifest_path, h5ad_path)
