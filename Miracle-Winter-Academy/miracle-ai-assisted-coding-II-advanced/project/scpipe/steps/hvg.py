"""Highly variable genes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import scanpy as sc
from anndata import AnnData

from scpipe.context import RunContext
from scpipe.registry import step


@dataclass(frozen=True)
class Params:
    n_top_genes: int = 2000
    """Number of genes to select."""
    flavor: Literal["seurat", "cell_ranger"] = "seurat"
    """Method of scanpy.pp.highly_variable_genes (both work on log-normalised data)."""

    def __post_init__(self) -> None:
        if self.n_top_genes < 10:
            raise ValueError("n_top_genes must be at least 10")


@step("hvg", Params)
def hvg(adata: AnnData, params: Params, ctx: RunContext) -> AnnData:
    """Mark highly variable genes in var["highly_variable"] (genes are not removed)."""
    n_top = min(params.n_top_genes, adata.n_vars)
    sc.pp.highly_variable_genes(adata, n_top_genes=n_top, flavor=params.flavor)
    n_hvg = int(adata.var["highly_variable"].sum())
    ctx.record("n_highly_variable", n_hvg)
    ctx.report.add_text("Highly variable genes", f"{n_hvg} genes selected ({params.flavor}).")
    return adata
