"""Quality-control metrics per cell (nothing is removed here; see the filter step)."""

from __future__ import annotations

import logging
from dataclasses import dataclass

import numpy as np
import pandas as pd
import scanpy as sc
from anndata import AnnData

from scpipe.context import RunContext
from scpipe.plots import qc_violin
from scpipe.registry import step

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Params:
    mito_prefix: str = "MT-"
    """Gene-name prefix of mitochondrial genes: "MT-" for human, "mt-" for mouse."""
    ribo_prefixes: tuple[str, ...] = ("RPS", "RPL")
    """Gene-name prefixes of ribosomal protein genes."""

    def __post_init__(self) -> None:
        if not self.mito_prefix:
            raise ValueError("mito_prefix must not be empty")


@step("qc", Params)
def qc(adata: AnnData, params: Params, ctx: RunContext) -> AnnData:
    """Compute per-cell QC metrics: counts, genes, mitochondrial and ribosomal fractions."""
    names = adata.var_names
    # one pass over the gene names for both gene groups
    flags = pd.DataFrame({
        "mt": names.str.startswith("MT-"),
        "ribo": np.logical_or.reduce([names.str.startswith(p) for p in params.ribo_prefixes]),
    }, index=names)
    adata.var[["mt", "ribo"]] = flags

    sc.pp.calculate_qc_metrics(adata, qc_vars=["mt", "ribo"], percent_top=None, log1p=False, inplace=True)

    n_mt, n_ribo = int(flags["mt"].sum()), int(flags["ribo"].sum())
    if n_mt == 0:
        log.warning("no mitochondrial genes found with prefix %r", params.mito_prefix)
    ctx.record("mito_genes", n_mt)
    ctx.record("ribo_genes", n_ribo)

    summary = adata.obs[["total_counts", "n_genes_by_counts", "pct_counts_mt", "pct_counts_ribo"]].describe()
    table = summary.loc[["mean", "50%", "min", "max"]].T.reset_index(names="metric").round(1)
    ctx.report.add_text("Quality control", f"{n_mt} mitochondrial and {n_ribo} ribosomal genes found.")
    ctx.report.add_table("Quality control", table, caption="Per-cell QC metrics")
    figure = qc_violin(adata, ctx.figures_dir / "qc_violin.png")
    ctx.report.add_figure("Quality control", figure, "QC metrics per cell", ctx.output_dir)
    return adata
