import pytest

from scpipe.steps.filter import Params, filter_cells
from scpipe.steps.qc import Params as QCParams
from scpipe.steps.qc import qc

TOY = Params(min_genes=60, max_genes=350, max_pct_mt=15)


@pytest.fixture
def qc_adata(toy_adata, ctx):
    return qc(toy_adata, QCParams(), ctx)


def test_filter_removes_damaged_and_empty(qc_adata, ctx):
    adata = filter_cells(qc_adata, TOY, ctx)
    kept = adata.obs["truth"].value_counts()
    assert kept.get("damaged", 0) == 0
    assert kept.get("empty", 0) == 0


def test_filter_keeps_almost_all_good_cells(qc_adata, ctx):
    n_good = qc_adata.obs["truth"].isin(["A", "B", "C"]).sum()
    adata = filter_cells(qc_adata, TOY, ctx)
    assert adata.obs["truth"].isin(["A", "B", "C"]).sum() >= 0.95 * n_good


def test_thresholds_hold(qc_adata, ctx):
    adata = filter_cells(qc_adata, TOY, ctx)
    assert adata.obs["n_genes_by_counts"].between(60, 350).all()
    assert (adata.obs["pct_counts_mt"] <= 15).all()


def test_filter_records_what_it_removed(qc_adata, ctx):
    ctx.current_step = "filter"
    adata = filter_cells(qc_adata, TOY, ctx)
    recorded = ctx.provenance.to_dict()["steps"][-1]["recorded"]
    assert recorded["cells_before"] == qc_adata.n_obs
    assert recorded["cells_after"] == adata.n_obs
    assert set(recorded["removed_by_reason"]) == {"too few genes", "too many genes", "high mitochondrial %"}


def test_filter_needs_qc(toy_adata, ctx):
    with pytest.raises(RuntimeError, match="run the qc step"):
        filter_cells(toy_adata, TOY, ctx)


@pytest.mark.parametrize("kwargs, message", [
    ({"min_genes": 300, "max_genes": 200}, "larger than min_genes"),
    ({"max_pct_mt": 0}, "percentage"),
    ({"max_pct_mt": 150}, "percentage"),
    ({"min_cells": -1}, ">= 0"),
])
def test_invalid_params(kwargs, message):
    with pytest.raises(ValueError, match=message):
        Params(**kwargs)
