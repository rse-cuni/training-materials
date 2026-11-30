import pytest

from scpipe.config import ConfigError, load_config
from scpipe.steps.filter import Params as FilterParams


def test_load_toy_config(write_config, toy_h5ad):
    config = load_config(write_config())
    assert config.name == "toy"
    assert config.input_path == toy_h5ad.resolve()
    assert [name for name, _ in config.steps] == ["qc", "filter", "normalize", "hvg", "reduce", "cluster", "markers"]


def test_paths_are_relative_to_the_config_file(write_config, tmp_path):
    config = load_config(write_config())
    assert config.output_dir == (tmp_path / "out").resolve()


def test_params_become_dataclasses_with_defaults(write_config):
    config = load_config(write_config())
    params = dict(config.steps)["filter"]
    assert isinstance(params, FilterParams)
    assert params.min_genes == 60
    assert params.min_cells == 3  # default


def test_int_is_accepted_for_float(write_config):
    params = dict(load_config(write_config()).steps)["filter"]
    assert params.max_pct_mt == 15.0
    assert isinstance(params.max_pct_mt, float)


def test_unknown_step_suggests_a_name(write_config):
    path = write_config('[[steps]]\nname = "filtr"\n')
    with pytest.raises(ConfigError, match="did you mean 'filter'"):
        load_config(path)


def test_unknown_parameter_lists_the_allowed_ones(write_config):
    path = write_config('[[steps]]\nname = "filter"\nmax_gene = 100\n')
    with pytest.raises(ConfigError, match="unknown key.*max_gene.*allowed"):
        load_config(path)


def test_wrong_type(write_config):
    path = write_config('[[steps]]\nname = "filter"\nmin_genes = "200"\n')
    with pytest.raises(ConfigError, match="must be int"):
        load_config(path)


def test_invalid_value_from_params_validation(write_config):
    path = write_config('[[steps]]\nname = "filter"\nmin_genes = 300\nmax_genes = 200\n')
    with pytest.raises(ConfigError, match="must be larger than min_genes"):
        load_config(path)


def test_literal_choices(write_config):
    path = write_config('[[steps]]\nname = "hvg"\nflavor = "seurat_v9"\n')
    with pytest.raises(ConfigError, match="must be one of"):
        load_config(path)


def test_missing_file():
    with pytest.raises(ConfigError, match="not found"):
        load_config("no/such/config.toml")
