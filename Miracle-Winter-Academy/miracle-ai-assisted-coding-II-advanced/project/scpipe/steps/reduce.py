"""PCA, neighbour graph and (optionally) UMAP."""

from __future__ import annotations

from dataclasses import dataclass

import scanpy as sc
from anndata import AnnData

from scpipe.context import RunContext
from scpipe.plots import variance_ratio
from scpipe.registry import step


@dataclass(frozen=True)
class Params:
    n_comps: int = 50
    """Principal components to compute."""
    n_pcs: int = 10
    """Principal components used for the neighbour graph."""
    n_neighbors: int = 15
    """Neighbours per cell in the graph."""
    umap: bool = True
    """Compute a UMAP embedding (slow the first time: numba compiles it)."""

    def __post_init__(self) -> None:
        if self.n_pcs > self.n_comps:
            raise ValueError(f"n_pcs ({self.n_pcs}) cannot exceed n_comps ({self.n_comps})")


@step("reduce", Params)
def reduce(adata: AnnData, params: Params, ctx: RunContext) -> AnnData:
    """PCA on the highly variable genes, k-nearest-neighbour graph, and UMAP."""
    if "highly_variable" not in adata.var:
        raise RuntimeError("run the hvg step before reduce")
    n_comps = min(params.n_comps, adata.n_obs - 1, int(adata.var["highly_variable"].sum()) - 1)
    sc.tl.pca(adata, n_comps=n_comps, mask_var="highly_variable", random_state=ctx.seed)
    sc.pp.neighbors(adata, n_neighbors=params.n_neighbors, n_pcs=min(params.n_pcs, n_comps),
                    random_state=ctx.seed)
    if params.umap:
        sc.tl.umap(adata, random_state=ctx.seed)

    explained = float(adata.uns["pca"]["variance_ratio"][: params.n_pcs].sum())
    ctx.record("variance_explained_by_n_pcs", round(explained, 4))
    figure = variance_ratio(adata, ctx.figures_dir / "pca_variance.png", params.n_pcs)
    ctx.report.add_text("Dimensionality reduction",
                        f"{params.n_pcs} of {n_comps} PCs used; they explain {explained:.1%} of the variance.")
    ctx.report.add_figure("Dimensionality reduction", figure, "Variance explained per PC", ctx.output_dir)
    return adata
