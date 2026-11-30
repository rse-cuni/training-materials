"""Load and validate a pipeline configuration (TOML).

A configuration has three parts::

    [pipeline]          name, seed, output_dir (relative to the config file)
    [input]             path (relative to the config file), format (optional)
    [[steps]]           one table per step, in run order: name = "...", then its parameters

Every step's parameters are checked against its ``Params`` dataclass: unknown names,
wrong types and invalid values are reported before anything runs.
"""

from __future__ import annotations

import dataclasses
import difflib
import tomllib
import typing
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from scpipe.registry import STEPS, load_builtin


class ConfigError(ValueError):
    """The configuration is invalid; the message says what to change."""


@dataclass
class PipelineConfig:
    name: str
    input_path: Path
    input_format: str | None
    output_dir: Path
    seed: int = 0
    steps: list[tuple[str, Any]] = field(default_factory=list)
    source: Path | None = None


def load_config(path: str | Path) -> PipelineConfig:
    """Read a TOML configuration file and validate it."""
    path = Path(path)
    try:
        with open(path, "rb") as handle:
            raw = tomllib.load(handle)
    except FileNotFoundError:
        raise ConfigError(f"configuration file not found: {path}") from None
    except tomllib.TOMLDecodeError as err:
        raise ConfigError(f"{path}: not valid TOML: {err}") from None
    return parse_config(raw, base_dir=path.parent, source=path)


def parse_config(raw: dict[str, Any], base_dir: Path, source: Path | None = None) -> PipelineConfig:
    load_builtin()
    _check_keys(raw, {"pipeline", "input", "steps"}, "top level")
    pipeline = raw.get("pipeline", {})
    _check_keys(pipeline, {"name", "seed", "output_dir"}, "[pipeline]")
    inp = raw.get("input")
    if not inp or "path" not in inp:
        raise ConfigError("[input] needs a path")
    _check_keys(inp, {"path", "format"}, "[input]")

    steps_raw = raw.get("steps", [])
    if not steps_raw:
        raise ConfigError("no [[steps]] given")
    steps = [_parse_step(i, entry) for i, entry in enumerate(steps_raw, start=1)]

    return PipelineConfig(
        name=str(pipeline.get("name", "scpipe")),
        input_path=(base_dir / inp["path"]).resolve(),
        input_format=inp.get("format"),
        output_dir=(base_dir / pipeline.get("output_dir", "results")).resolve(),
        seed=int(pipeline.get("seed", 0)),
        steps=steps,
        source=source,
    )


def _parse_step(index: int, entry: dict[str, Any]) -> tuple[str, Any]:
    entry = dict(entry)
    name = entry.pop("name", None)
    where = f"[[steps]] #{index}"
    if name is None:
        raise ConfigError(f"{where} has no name")
    if name not in STEPS:
        close = difflib.get_close_matches(name, STEPS, n=1)
        hint = f" (did you mean {close[0]!r}?)" if close else ""
        raise ConfigError(f"{where}: unknown step {name!r}{hint}")
    params_cls = STEPS[name].params
    return name, build_params(params_cls, entry, f"{where} ({name})")


def build_params(params_cls: type, values: dict[str, Any], where: str = "parameters") -> Any:
    """Create a Params instance from config values, with readable errors."""
    hints = typing.get_type_hints(params_cls)
    allowed = {f.name for f in dataclasses.fields(params_cls)}
    _check_keys(values, allowed, where)
    converted = {}
    for key, value in values.items():
        converted[key] = _convert(value, hints[key], f"{where}: {key}")
    try:
        return params_cls(**converted)
    except (TypeError, ValueError) as err:
        raise ConfigError(f"{where}: {err}") from None


def _convert(value: Any, hint: Any, where: str) -> Any:
    origin = typing.get_origin(hint)
    if origin in (list, tuple):
        if not isinstance(value, list):
            raise ConfigError(f"{where} must be a list, got {value!r}")
        return tuple(value) if origin is tuple else list(value)
    if origin is typing.Literal:
        if value not in typing.get_args(hint):
            choices = ", ".join(repr(c) for c in typing.get_args(hint))
            raise ConfigError(f"{where} must be one of {choices}, got {value!r}")
        return value
    if hint is float and isinstance(value, int) and not isinstance(value, bool):
        return float(value)
    if isinstance(hint, type) and not isinstance(value, hint):
        raise ConfigError(f"{where} must be {hint.__name__}, got {value!r}")
    return value


def _check_keys(values: dict[str, Any], allowed: set[str], where: str) -> None:
    unknown = sorted(set(values) - allowed)
    if unknown:
        raise ConfigError(f"{where}: unknown key(s) {', '.join(unknown)}; allowed: {', '.join(sorted(allowed))}")
