"""Library-size normalisation and log transform; raw counts are kept."""

from __future__ import annotations

from dataclasses import dataclass

import scanpy as sc
from anndata import AnnData

from scpipe.context import RunContext
from scpipe.registry import step


@dataclass(frozen=True)
class Params:
    target_sum: float = 1e4
    """Counts per cell after normalisation."""
    log1p: bool = True
    """Apply log(1 + x) after normalising."""

    def __post_init__(self) -> None:
        if self.target_sum <= 0:
            raise ValueError("target_sum must be positive")


@step("normalize", Params)
def normalize(adata: AnnData, params: Params, ctx: RunContext) -> AnnData:
    """Normalise every cell to target_sum counts and log-transform; raw counts go to layers["counts"]."""
    if "counts" not in adata.layers:
        adata.layers["counts"] = adata.X.copy()
    sc.pp.normalize_total(adata, target_sum=params.target_sum)
    if params.log1p:
        sc.pp.log1p(adata)
    adata.raw = adata  # all genes, normalised: used for plots and marker genes later
    ctx.report.add_text(
        "Normalisation",
        f"Counts scaled to {params.target_sum:g} per cell" + (", then log(1 + x)." if params.log1p else "."),
    )
    return adata
