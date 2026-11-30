import numpy as np

from scpipe.steps.qc import Params, qc


def test_qc_adds_metrics(toy_adata, ctx):
    adata = qc(toy_adata, Params(), ctx)
    for column in ["total_counts", "n_genes_by_counts", "pct_counts_mt", "pct_counts_ribo"]:
        assert column in adata.obs
    assert adata.var["mt"].sum() == 10
    assert adata.var["ribo"].sum() == 20


def test_damaged_cells_have_high_mito_fraction(toy_adata, ctx):
    adata = qc(toy_adata, Params(), ctx)
    damaged = adata.obs.loc[adata.obs["truth"] == "damaged", "pct_counts_mt"]
    healthy = adata.obs.loc[adata.obs["truth"].isin(["A", "B", "C"]), "pct_counts_mt"]
    assert damaged.median() > 4 * healthy.median()


def test_qc_removes_nothing(toy_adata, ctx):
    n = toy_adata.n_obs
    adata = qc(toy_adata, Params(), ctx)
    assert adata.n_obs == n


def test_qc_records_gene_counts(toy_adata, ctx):
    ctx.current_step = "qc"
    qc(toy_adata, Params(), ctx)
    recorded = ctx.provenance.to_dict()["steps"][-1]["recorded"]
    assert recorded == {"mito_genes": 10, "ribo_genes": 20}


def test_qc_writes_a_figure(toy_adata, ctx):
    qc(toy_adata, Params(), ctx)
    assert (ctx.figures_dir / "qc_violin.png").exists()


def test_custom_ribo_prefixes(toy_adata, ctx):
    adata = qc(toy_adata, Params(ribo_prefixes=("RPL",)), ctx)
    assert adata.var["ribo"].sum() == 10
    assert np.all(adata.obs["pct_counts_ribo"] >= 0)
