from dataclasses import dataclass

import pytest

from scpipe.registry import READERS, STEPS, get_step, step

BUILTIN_STEPS = {"qc", "filter", "normalize", "hvg", "reduce", "cluster", "markers"}


def test_builtin_steps_are_registered():
    assert BUILTIN_STEPS <= set(STEPS)


def test_builtin_readers_are_registered():
    assert {"10x_mtx", "h5ad"} <= set(READERS)


def test_every_step_has_a_summary_and_dataclass_params():
    for entry in STEPS.values():
        assert entry.summary, f"step {entry.name} has no docstring"
        assert hasattr(entry.params, "__dataclass_fields__")


def test_registering_a_name_twice_fails():
    @dataclass(frozen=True)
    class Params:
        pass

    with pytest.raises(ValueError, match="registered twice"):
        step("qc", Params)(lambda adata, params, ctx: adata)


def test_params_must_be_a_dataclass():
    with pytest.raises(TypeError):
        step("not-a-step", dict)


def test_get_step_unknown():
    with pytest.raises(KeyError, match="unknown step"):
        get_step("does-not-exist")
