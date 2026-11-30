"""Leiden clustering on the neighbour graph."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import scanpy as sc
from anndata import AnnData

from scpipe.context import RunContext
from scpipe.plots import umap_by
from scpipe.registry import step


@dataclass(frozen=True)
class Params:
    resolution: float = 0.5
    """Higher values give more, smaller clusters."""
    key: str = "leiden"
    """Column of obs to store the cluster labels in."""

    def __post_init__(self) -> None:
        if self.resolution <= 0:
            raise ValueError("resolution must be positive")


@step("cluster", Params)
def cluster(adata: AnnData, params: Params, ctx: RunContext) -> AnnData:
    """Leiden communities of the neighbour graph, stored in obs[key]."""
    if "neighbors" not in adata.uns:
        raise RuntimeError("run the reduce step before cluster")
    sc.tl.leiden(adata, resolution=params.resolution, key_added=params.key,
                 flavor="igraph", n_iterations=2, random_state=ctx.seed)
    sizes = adata.obs[params.key].value_counts().sort_index()
    ctx.record("n_clusters", int(sizes.size))
    ctx.record("cluster_sizes", {str(k): int(v) for k, v in sizes.items()})

    table = pd.DataFrame({"cluster": sizes.index.astype(str), "cells": sizes.to_numpy()})
    ctx.report.add_text("Clustering", f"{sizes.size} clusters at resolution {params.resolution}.")
    ctx.report.add_table("Clustering", table)
    if "X_umap" in adata.obsm:
        figure = umap_by(adata, params.key, ctx.figures_dir / "umap_clusters.png")
        ctx.report.add_figure("Clustering", figure, "UMAP coloured by cluster", ctx.output_dir)
    return adata
