"""Shared test data: a small synthetic dataset, fast enough for every test.

300 cells x 400 genes, raw integer counts:
- 3 cell populations (``obs["truth"]`` = "A", "B", "C"), each with 15 marker genes;
- 10 mitochondrial genes ("MT-..."), 20 ribosomal genes ("RPL..."/"RPS...");
- 15 damaged cells (``truth`` = "damaged"): high mitochondrial fraction, few counts;
- 10 near-empty droplets (``truth`` = "empty"): very few counts.
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import scipy.sparse as sp
from anndata import AnnData

from scpipe.registry import load_builtin

load_builtin()

N_GENES = 400
POPULATIONS = {"A": 95, "B": 95, "C": 85}
N_DAMAGED, N_EMPTY = 15, 10


def gene_names() -> list[str]:
    mito = [f"MT-ND{i}" for i in range(1, 6)] + [f"MT-CO{i}" for i in range(1, 4)] + ["MT-ATP6", "MT-CYB"]
    ribo = [f"RPL{i}" for i in range(1, 11)] + [f"RPS{i}" for i in range(1, 11)]
    markers = [f"{pop}MARK{i}" for pop in POPULATIONS for i in range(1, 16)]
    rest = [f"GENE{i:03d}" for i in range(1, N_GENES - len(mito) - len(ribo) - len(markers) + 1)]
    return mito + ribo + markers + rest


def make_toy(seed: int = 0) -> AnnData:
    rng = np.random.default_rng(seed)
    genes = gene_names()
    is_mito = np.array([g.startswith("MT-") for g in genes])
    base = rng.lognormal(mean=-0.6, sigma=1.0, size=N_GENES)  # mean counts per gene
    base[is_mito] *= 4

    rows, truth = [], []
    for pop, n in POPULATIONS.items():
        mean = base.copy()
        mean[[g.startswith(f"{pop}MARK") for g in genes]] *= 12
        for _ in range(n):
            size = rng.lognormal(mean=0.0, sigma=0.25)
            rows.append(rng.poisson(mean * size))
            truth.append(pop)
    for _ in range(N_DAMAGED):
        mean = base * 0.35
        mean[is_mito] *= 25
        rows.append(rng.poisson(mean))
        truth.append("damaged")
    for _ in range(N_EMPTY):
        rows.append(rng.poisson(base * 0.05))
        truth.append("empty")

    counts = sp.csr_matrix(np.vstack(rows).astype(np.float32))
    obs = pd.DataFrame({"truth": pd.Categorical(truth)}, index=[f"cell{i:03d}" for i in range(len(truth))])
    var = pd.DataFrame(index=genes)
    return AnnData(X=counts, obs=obs, var=var)


@pytest.fixture
def toy_adata() -> AnnData:
    return make_toy()


@pytest.fixture
def toy_h5ad(tmp_path: Path) -> Path:
    path = tmp_path / "toy.h5ad"
    make_toy().write_h5ad(path)
    return path


# Thresholds that suit the toy data (it has 400 genes, not 30,000).
TOY_STEPS = """
[[steps]]
name = "qc"

[[steps]]
name = "filter"
min_genes = 60
max_genes = 350
max_pct_mt = 15

[[steps]]
name = "normalize"

[[steps]]
name = "hvg"
n_top_genes = 100

[[steps]]
name = "reduce"
n_comps = 20
n_pcs = 10
umap = false

[[steps]]
name = "cluster"
resolution = 0.5

[[steps]]
name = "markers"
"""


@pytest.fixture
def write_config(tmp_path: Path, toy_h5ad: Path):
    """Write a config for the toy data; ``steps`` replaces the default step list."""

    def write(steps: str = TOY_STEPS, name: str = "toy") -> Path:
        text = textwrap.dedent(f"""
            [pipeline]
            name = "{name}"
            seed = 0
            output_dir = "out"

            [input]
            path = "{toy_h5ad.name}"
            """) + textwrap.dedent(steps)
        path = tmp_path / "config.toml"
        path.write_text(text)
        return path

    return write


@pytest.fixture
def ctx(tmp_path: Path):
    from scpipe.context import RunContext

    return RunContext(output_dir=tmp_path)
