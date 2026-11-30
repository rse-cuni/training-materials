"""Build the git history of scpipe from project/ (instructor tool).

    python tools/build_history.py <empty target folder>

The final state of every file is in project/. A few files had earlier versions; they
are defined below (QC before the ribosomal-fraction refactor, which introduced issue #12,
the step list before all steps existed, the version number, the changelog). Dates and
authors are fixed, so the commit hashes are the same on every build.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
PROJECT = HERE / "project"

PETRA = ("Petra Holubová", "petra.holubova@example.invalid")
MARTIN = ("Martin Král", "martin.kral@example.invalid")
LUCIE = ("Lucie Benešová", "lucie.benesova@example.invalid")
ONDREJ = ("Ondřej Novák", "ondrej.novak@example.invalid")


def final(path: str) -> str:
    return (PROJECT / path).read_text()


def with_version(text: str, version: str) -> str:
    text = re.sub(r'^version = "[^"]+"', f'version = "{version}"', text, flags=re.M)
    return re.sub(r'^__version__ = "[^"]+"', f'__version__ = "{version}"', text, flags=re.M)


def changelog_until(version: str) -> str:
    """The changelog as it was right after releasing ``version``."""
    text = final("CHANGELOG.md")
    head, _, body = text.partition("## Unreleased\n")
    sections = re.split(r"(?=^## \d)", body, flags=re.M)
    keep = [s for s in sections if s.strip() and _version_of(s) <= _parse(version)]
    return head + "## Unreleased\n\n" + "".join(keep).lstrip("\n")


def _parse(version: str) -> tuple[int, ...]:
    return tuple(int(x) for x in version.split("."))


def _version_of(section: str) -> tuple[int, ...]:
    return _parse(re.match(r"## ([\d.]+)", section).group(1))


README_STUB = """# scpipe

A configurable single-cell RNA-seq preprocessing pipeline built on scanpy.
Work in progress.
"""

STEPS_INIT_QC_FILTER = '''"""Pipeline steps. Importing this package registers every step (see scpipe.registry)."""

from scpipe.steps import qc, filter  # noqa: F401, I001
'''

QC_OLD = '''"""Quality-control metrics per cell (nothing is removed here; see the filter step)."""

from __future__ import annotations

import logging
from dataclasses import dataclass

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

    def __post_init__(self) -> None:
        if not self.mito_prefix:
            raise ValueError("mito_prefix must not be empty")


@step("qc", Params)
def qc(adata: AnnData, params: Params, ctx: RunContext) -> AnnData:
    """Compute per-cell QC metrics: counts, genes and mitochondrial fraction."""
    adata.var["mt"] = adata.var_names.str.startswith(params.mito_prefix)
    sc.pp.calculate_qc_metrics(adata, qc_vars=["mt"], percent_top=None, log1p=False, inplace=True)

    n_mt = int(adata.var["mt"].sum())
    if n_mt == 0:
        log.warning("no mitochondrial genes found with prefix %r", params.mito_prefix)
    ctx.record("mito_genes", n_mt)

    summary = adata.obs[["total_counts", "n_genes_by_counts", "pct_counts_mt"]].describe()
    table = summary.loc[["mean", "50%", "min", "max"]].T.reset_index(names="metric").round(1)
    ctx.report.add_text("Quality control", f"{n_mt} mitochondrial genes found.")
    ctx.report.add_table("Quality control", table, caption="Per-cell QC metrics")
    figure = qc_violin(adata, ctx.figures_dir / "qc_violin.png")
    ctx.report.add_figure("Quality control", figure, "QC metrics per cell", ctx.output_dir)
    return adata
'''


def test_qc_old() -> str:
    text = final("tests/test_qc.py")
    text = text.replace(
        '    for column in ["total_counts", "n_genes_by_counts", "pct_counts_mt", "pct_counts_ribo"]:\n',
        '    for column in ["total_counts", "n_genes_by_counts", "pct_counts_mt"]:\n')
    text = text.replace('    assert adata.var["ribo"].sum() == 20\n', "")
    text = text.replace('    assert recorded == {"mito_genes": 10, "ribo_genes": 20}\n',
                        '    assert recorded == {"mito_genes": 10}\n')
    text = text[: text.index("\n\ndef test_custom_ribo_prefixes")] + "\n"
    return text.replace("import numpy as np\n\n", "")


def steps_doc_old() -> str:
    text = final("docs/steps.md")
    text = text.replace("Per-cell QC metrics; nothing is removed. Adds `total_counts`, `n_genes_by_counts`,\n"
                        "`pct_counts_mt`, `pct_counts_ribo` to `obs` and `mt`, `ribo` to `var`.",
                        "Per-cell QC metrics; nothing is removed. Adds `total_counts`, `n_genes_by_counts`,\n"
                        "`pct_counts_mt` to `obs` and `mt` to `var`.")
    return text.replace('| `ribo_prefixes` | `["RPS", "RPL"]` | gene-name prefixes of ribosomal protein genes |\n', "")


# (date, author, message, files from project/, {path: content}, tag)
COMMITS = [
    ("2025-09-15T10:12:00+02:00", PETRA, "Initial project layout",
     [".gitignore"], {"README.md": README_STUB,
                      "pyproject.toml": with_version(final("pyproject.toml"), "0.1.0.dev0"),
                      "scpipe/__init__.py": with_version(final("scpipe/__init__.py"), "0.1.0.dev0")}, None),
    ("2025-09-22T14:40:00+02:00", PETRA, "Step registry and TOML configuration",
     ["scpipe/registry.py", "scpipe/config.py"], {}, None),
    ("2025-09-29T09:05:00+02:00", MARTIN, "Readers for 10x folders and h5ad files",
     ["scpipe/io/__init__.py", "scpipe/io/readers.py"], {}, None),
    ("2025-10-08T16:20:00+02:00", PETRA, "Run context, Markdown report and provenance manifest",
     ["scpipe/context.py", "scpipe/report/__init__.py", "scpipe/report/markdown.py",
      "scpipe/provenance.py", "scpipe/plots.py"], {}, None),
    ("2025-10-14T11:30:00+02:00", PETRA, "QC and filter steps",
     ["scpipe/steps/filter.py"], {"scpipe/steps/qc.py": QC_OLD, "scpipe/steps/__init__.py": STEPS_INIT_QC_FILTER}, None),
    ("2025-10-21T13:15:00+02:00", MARTIN, "Normalize, HVG, reduce, cluster and markers steps",
     ["scpipe/steps/normalize.py", "scpipe/steps/hvg.py", "scpipe/steps/reduce.py",
      "scpipe/steps/cluster.py", "scpipe/steps/markers.py", "scpipe/steps/__init__.py"], {}, None),
    ("2025-10-28T15:45:00+01:00", PETRA, "Runner and command-line interface",
     ["scpipe/runner.py", "scpipe/cli.py", "scpipe/__main__.py", "scpipe/example.py",
      "configs/pbmc3k.toml", "configs/minimal.toml"], {}, None),
    ("2025-11-03T10:00:00+01:00", PETRA, "Release 0.1.0",
     [], {"CHANGELOG.md": changelog_until("0.1.0"),
          "pyproject.toml": with_version(final("pyproject.toml"), "0.1.0"),
          "scpipe/__init__.py": with_version(final("scpipe/__init__.py"), "0.1.0")}, "v0.1.0"),
    ("2026-01-19T17:10:00+01:00", LUCIE, "Synthetic test data and a test suite",
     ["tests/conftest.py", "tests/test_registry.py", "tests/test_config.py", "tests/test_readers.py",
      "tests/test_filter.py", "tests/test_downstream.py", "tests/test_runner.py",
      "tests/test_provenance.py", "tests/test_cli.py"], {"tests/test_qc.py": test_qc_old()}, None),
    ("2026-02-16T09:30:00+01:00", LUCIE, "Release 0.2.0",
     [], {"CHANGELOG.md": changelog_until("0.2.0"),
          "pyproject.toml": with_version(final("pyproject.toml"), "0.2.0"),
          "scpipe/__init__.py": with_version(final("scpipe/__init__.py"), "0.2.0")}, "v0.2.0"),
    ("2026-05-11T12:00:00+02:00", ONDREJ, "CONTRIBUTING and architecture docs",
     ["CONTRIBUTING.md", "docs/architecture.md", "README.md"], {}, None),
    ("2026-05-25T15:25:00+02:00", ONDREJ, "Document every step and parameter",
     [], {"docs/steps.md": steps_doc_old()}, None),
    ("2026-06-02T10:00:00+02:00", ONDREJ, "Release 0.3.0",
     [], {"CHANGELOG.md": changelog_until("0.3.0"),
          "pyproject.toml": with_version(final("pyproject.toml"), "0.3.0"),
          "scpipe/__init__.py": with_version(final("scpipe/__init__.py"), "0.3.0")}, "v0.3.0"),
    ("2026-09-30T14:50:00+02:00", MARTIN, "QC: ribosomal fraction, flag gene groups in one pass\n\n"
     "Adds pct_counts_ribo (parameter ribo_prefixes) and computes the mitochondrial and\n"
     "ribosomal gene flags together instead of in separate passes.",
     ["scpipe/steps/qc.py", "tests/test_qc.py", "docs/steps.md"], {}, None),
    ("2026-10-13T09:45:00+02:00", MARTIN, "Release 0.4.0",
     ["CHANGELOG.md", "pyproject.toml", "scpipe/__init__.py"], {}, "v0.4.0"),
    ("2026-11-20T16:05:00+01:00", PETRA, "Add ISSUES.md with the open issues from the tracker",
     ["ISSUES.md"], {}, None),
]


def git(repo: Path, *args: str, env: dict | None = None) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, env=env, capture_output=True)


def build(target: Path) -> None:
    if target.exists() and any(target.iterdir()):
        sys.exit(f"{target} is not empty")
    target.mkdir(parents=True, exist_ok=True)
    git(target, "init", "-q", "-b", "main")
    git(target, "config", "core.autocrlf", "false")
    for date, (name, email), message, files, overrides, tag in COMMITS:
        for path in files:
            dest = target / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PROJECT / path, dest)
        for path, content in overrides.items():
            dest = target / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content)
        git(target, "add", "-A")
        env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email, GIT_AUTHOR_DATE=date,
                   GIT_COMMITTER_NAME=name, GIT_COMMITTER_EMAIL=email, GIT_COMMITTER_DATE=date)
        git(target, "commit", "-q", "-m", message, env=env)
        if tag:
            git(target, "tag", "-a", tag, "-m", f"scpipe {tag[1:]}", env=env)

    tracked = subprocess.run(["git", "-C", str(target), "ls-files"], capture_output=True, text=True,
                             check=True).stdout.split()
    expected = sorted(str(p.relative_to(PROJECT)) for p in PROJECT.rglob("*")
                      if p.is_file() and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts
                      and p.name != ".DS_Store")
    missing = sorted(set(expected) - set(tracked))
    if missing:
        sys.exit(f"files in project/ that no commit adds: {missing}")
    for path in expected:
        if (target / path).read_bytes() != (PROJECT / path).read_bytes():
            sys.exit(f"main differs from project/ in {path}")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
