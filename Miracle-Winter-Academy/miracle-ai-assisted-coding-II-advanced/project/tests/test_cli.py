from scpipe.cli import main


def test_list_steps(capsys):
    assert main(["list-steps"]) == 0
    out = capsys.readouterr().out
    assert "filter" in out and "readers:" in out


def test_describe_shows_params_and_their_docs(capsys):
    assert main(["describe", "filter"]) == 0
    out = capsys.readouterr().out
    assert "max_pct_mt = 5.0" in out
    assert "mitochondrial" in out


def test_describe_unknown_step(capsys):
    assert main(["describe", "nope"]) == 2


def test_validate_ok(write_config, capsys):
    assert main(["validate", str(write_config())]) == 0
    assert "OK" in capsys.readouterr().out


def test_validate_reports_config_errors(write_config, capsys):
    path = write_config('[[steps]]\nname = "filtr"\n')
    assert main(["validate", str(path)]) == 2
    assert "did you mean" in capsys.readouterr().err
