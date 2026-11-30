"""Marker genes per cluster."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import pandas as pd
import scanpy as sc
from anndata import AnnData

from scpipe.context import RunContext
from scpipe.registry import step


@dataclass(frozen=True)
class Params:
    groupby: str = "leiden"
    """Column of obs with the groups to compare."""
    method: Literal["wilcoxon", "t-test", "logreg"] = "wilcoxon"
    """Test of scanpy.tl.rank_genes_groups."""
    n_genes: int = 5
    """Top genes per group shown in the report."""


@step("markers", Params)
def markers(adata: AnnData, params: Params, ctx: RunContext) -> AnnData:
    """Rank genes that distinguish each group from all others (on adata.raw if present)."""
    if params.groupby not in adata.obs:
        raise RuntimeError(f"obs[{params.groupby!r}] not found: run the cluster step first")
    sc.tl.rank_genes_groups(adata, params.groupby, method=params.method, use_raw=adata.raw is not None)

    rows = []
    for group in adata.obs[params.groupby].cat.categories:
        top = sc.get.rank_genes_groups_df(adata, group=group).head(params.n_genes)
        rows.append({"cluster": group, "top genes": ", ".join(top["names"])})
    table = pd.DataFrame(rows)
    ctx.record("top_genes", dict(zip(table["cluster"], table["top genes"])))
    ctx.report.add_table("Marker genes", table,
                         caption=f"Top {params.n_genes} genes per cluster ({params.method}, BH-corrected)")
    return adata
