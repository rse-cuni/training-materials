import pytest

from scpipe.io.readers import guess_format, read_input


def test_h5ad_roundtrip(toy_h5ad, toy_adata):
    adata = read_input(toy_h5ad)
    assert adata.shape == toy_adata.shape
    assert list(adata.var_names[:3]) == list(toy_adata.var_names[:3])


def test_guess_format_by_suffix(toy_h5ad):
    assert guess_format(toy_h5ad) == "h5ad"


def test_guess_format_10x_folder(tmp_path):
    folder = tmp_path / "matrix"
    folder.mkdir()
    (folder / "matrix.mtx").write_text("")
    assert guess_format(folder) == "10x_mtx"


def test_folder_without_matrix(tmp_path):
    with pytest.raises(ValueError, match="not a 10x matrix folder"):
        guess_format(tmp_path)


def test_unknown_suffix(tmp_path):
    path = tmp_path / "counts.xlsx"
    path.write_text("")
    with pytest.raises(ValueError, match="cannot tell the format"):
        guess_format(path)


def test_unknown_format(toy_h5ad):
    with pytest.raises(ValueError, match="unknown input format"):
        read_input(toy_h5ad, "loom")


def test_missing_input(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_input(tmp_path / "nothing.h5ad")
