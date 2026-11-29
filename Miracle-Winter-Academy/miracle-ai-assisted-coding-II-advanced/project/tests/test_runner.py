import json

import anndata as ad
import pytest

from scpipe.config import load_config
from scpipe.runner import run_pipeline


@pytest.fixture
def result(write_config):
    return run_pipeline(load_config(write_config()))


def test_outputs_are_written(result):
    assert result.report_path.exists()
    assert result.manifest_path.exists()
    assert result.h5ad_path.exists()


def test_result_h5ad_has_clusters(result):
    adata = ad.read_h5ad(result.h5ad_path)
    assert "leiden" in adata.obs
    assert "counts" in adata.layers


def test_manifest_lists_every_step_with_params(result):
    manifest = json.loads(result.manifest_path.read_text())
    names = [s["name"] for s in manifest["steps"]]
    assert names == ["qc", "filter", "normalize", "hvg", "reduce", "cluster", "markers"]
    filter_entry = manifest["steps"][1]
    assert filter_entry["params"]["min_genes"] == 60
    assert filter_entry["n_obs"] < manifest["input"]["n_obs"]
    assert "scanpy" in manifest["versions"]


def test_report_has_a_section_per_step(result):
    text = result.report_path.read_text()
    for title in ["Quality control", "Filtering", "Normalisation", "Clustering", "Marker genes"]:
        assert f"## {title}" in text


def test_stop_after(write_config):
    result = run_pipeline(load_config(write_config()), stop_after="filter", write_h5ad=False)
    manifest = json.loads(result.manifest_path.read_text())
    assert [s["name"] for s in manifest["steps"]] == ["qc", "filter"]
    assert result.h5ad_path is None


def test_stop_after_unknown_step(write_config):
    with pytest.raises(ValueError, match="not a step"):
        run_pipeline(load_config(write_config()), stop_after="umap")
