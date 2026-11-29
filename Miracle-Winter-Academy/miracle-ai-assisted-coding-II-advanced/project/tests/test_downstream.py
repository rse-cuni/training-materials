import numpy as np
import pytest

from scpipe.steps import cluster, filter, hvg, markers, normalize, qc, reduce


@pytest.fixture
def processed(toy_adata, ctx):
    adata = qc.qc(toy_adata, qc.Params(), ctx)
    adata = filter.filter_cells(adata, filter.Params(min_genes=60, max_genes=350, max_pct_mt=15), ctx)
    adata = normalize.normalize(adata, normalize.Params(), ctx)
    return adata


def test_normalize_keeps_raw_counts(processed):
    assert "counts" in processed.layers
    assert np.all(processed.layers["counts"].data % 1 == 0)


def test_normalize_sums_to_target(processed):
    sums = np.asarray(processed[:5].X.expm1().sum(axis=1)).ravel()
    assert np.allclose(sums, 1e4, rtol=1e-3)


def test_hvg_marks_genes(processed, ctx):
    adata = hvg.hvg(processed, hvg.Params(n_top_genes=100), ctx)
    assert adata.var["highly_variable"].sum() == 100


def test_reduce_and_cluster_find_the_populations(processed, ctx):
    adata = hvg.hvg(processed, hvg.Params(n_top_genes=100), ctx)
    adata = reduce.reduce(adata, reduce.Params(n_comps=20, n_pcs=10, umap=False), ctx)
    adata = cluster.cluster(adata, cluster.Params(resolution=0.3), ctx)
    # every true population should be dominated by one cluster
    table = adata.obs.groupby(["truth", "leiden"], observed=True).size().unstack(fill_value=0)
    purity = (table.max(axis=1) / table.sum(axis=1)).loc[["A", "B", "C"]]
    assert (purity > 0.9).all()


def test_markers_find_the_marker_genes(processed, ctx):
    adata = hvg.hvg(processed, hvg.Params(n_top_genes=100), ctx)
    adata = reduce.reduce(adata, reduce.Params(n_comps=20, n_pcs=10, umap=False), ctx)
    adata = cluster.cluster(adata, cluster.Params(resolution=0.3), ctx)
    ctx.current_step = "markers"
    markers.markers(adata, markers.Params(n_genes=3), ctx)
    top = ctx.provenance.to_dict()["steps"][-1]["recorded"]["top_genes"]
    assert all("MARK" in genes for genes in top.values())


def test_reduce_needs_hvg(processed, ctx):
    with pytest.raises(RuntimeError, match="run the hvg step"):
        reduce.reduce(processed, reduce.Params(), ctx)


def test_reduce_params_validation():
    with pytest.raises(ValueError, match="cannot exceed"):
        reduce.Params(n_comps=10, n_pcs=20)
