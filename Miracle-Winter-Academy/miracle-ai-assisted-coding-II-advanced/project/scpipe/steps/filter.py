"""Remove low-quality cells and rarely detected genes."""

from __future__ import annotations

import logging
from dataclasses import dataclass

import pandas as pd
import scanpy as sc
from anndata import AnnData

from scpipe.context import RunContext
from scpipe.registry import step

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Params:
    min_genes: int = 200
    """Remove cells with fewer detected genes (empty droplets, broken cells)."""
    max_genes: int = 2500
    """Remove cells with more detected genes (likely doublets)."""
    max_pct_mt: float = 5.0
    """Remove cells with a higher percentage of mitochondrial counts (dying cells)."""
    min_cells: int = 3
    """Remove genes detected in fewer cells."""

    def __post_init__(self) -> None:
        if self.min_genes < 0 or self.min_cells < 0:
            raise ValueError("min_genes and min_cells must be >= 0")
        if self.max_genes <= self.min_genes:
            raise ValueError(f"max_genes ({self.max_genes}) must be larger than min_genes ({self.min_genes})")
        if not 0 < self.max_pct_mt <= 100:
            raise ValueError(f"max_pct_mt is a percentage (0-100], got {self.max_pct_mt}")


@step("filter", Params)
def filter_cells(adata: AnnData, params: Params, ctx: RunContext) -> AnnData:
    """Filter cells by fixed QC thresholds, then genes by the number of cells they occur in."""
    _require_qc(adata)
    obs = adata.obs
    reasons = pd.DataFrame({
        "too few genes": obs["n_genes_by_counts"] < params.min_genes,
        "too many genes": obs["n_genes_by_counts"] > params.max_genes,
        "high mitochondrial %": obs["pct_counts_mt"] > params.max_pct_mt,
    })
    keep = ~reasons.any(axis=1)
    n_before, n_genes_before = adata.n_obs, adata.n_vars

    adata = adata[keep.to_numpy()].copy()
    sc.pp.filter_genes(adata, min_cells=params.min_cells)

    removed = {reason: int(flag.sum()) for reason, flag in reasons.items()}
    log.info("kept %d of %d cells", adata.n_obs, n_before)
    ctx.record("cells_before", n_before)
    ctx.record("cells_after", adata.n_obs)
    ctx.record("removed_by_reason", removed)
    ctx.record("genes_removed", n_genes_before - adata.n_vars)

    table = pd.DataFrame({"reason": list(removed), "cells": list(removed.values())})
    ctx.report.add_text(
        "Filtering",
        f"Kept {adata.n_obs} of {n_before} cells and {adata.n_vars} of {n_genes_before} genes. "
        f"Thresholds: {params.min_genes}-{params.max_genes} genes, at most {params.max_pct_mt}% "
        f"mitochondrial counts, genes in at least {params.min_cells} cells.",
    )
    ctx.report.add_table("Filtering", table, caption="Cells failing each criterion (a cell can fail several)")
    return adata


def _require_qc(adata: AnnData) -> None:
    missing = {"n_genes_by_counts", "pct_counts_mt"} - set(adata.obs.columns)
    if missing:
        raise RuntimeError(f"run the qc step before filter (missing: {', '.join(sorted(missing))})")
