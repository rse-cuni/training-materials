from scpipe.provenance import Provenance, sha256_of


def test_checksum_is_stable(toy_h5ad):
    assert sha256_of(toy_h5ad) == sha256_of(toy_h5ad)


def test_checksum_of_a_folder_changes_with_content(tmp_path):
    (tmp_path / "a.txt").write_text("1")
    first = sha256_of(tmp_path)
    (tmp_path / "a.txt").write_text("2")
    assert sha256_of(tmp_path) != first


def test_record_goes_to_the_right_step():
    prov = Provenance()
    prov.start_step("qc", {"mito_prefix": "MT-"})
    prov.start_step("filter", {})
    prov.record("qc", "mito_genes", 13)
    steps = prov.to_dict()["steps"]
    assert steps[0]["recorded"] == {"mito_genes": 13}
    assert steps[1]["recorded"] == {}


def test_versions_are_tracked():
    versions = Provenance().versions
    assert "python" in versions and "scanpy" in versions
