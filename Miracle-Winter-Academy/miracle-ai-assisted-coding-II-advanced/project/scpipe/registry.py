"""Registries for pipeline steps and input readers.

A step is a function ``(adata, params, ctx) -> AnnData`` registered with :func:`step`,
together with the dataclass that holds its parameters. A reader is a function
``(path) -> AnnData`` registered with :func:`reader`. Registration happens at import
time: ``scpipe.steps`` and ``scpipe.io`` import every module they contain.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from anndata import AnnData

StepFunc = Callable[[AnnData, Any, "RunContext"], AnnData]  # noqa: F821
ReaderFunc = Callable[[Path], AnnData]


@dataclass(frozen=True)
class Step:
    name: str
    func: StepFunc
    params: type
    summary: str


@dataclass(frozen=True)
class Reader:
    format: str
    func: ReaderFunc
    suffixes: tuple[str, ...]
    summary: str


STEPS: dict[str, Step] = {}
READERS: dict[str, Reader] = {}


def _summary(func: Callable) -> str:
    doc = (func.__doc__ or "").strip()
    return doc.splitlines()[0] if doc else ""


def step(name: str, params: type) -> Callable[[StepFunc], StepFunc]:
    """Register a pipeline step under ``name`` with its parameter dataclass."""
    if not dataclasses.is_dataclass(params):
        raise TypeError(f"parameters of step {name!r} must be a dataclass, got {params!r}")

    def register(func: StepFunc) -> StepFunc:
        if name in STEPS:
            raise ValueError(f"step {name!r} is registered twice")
        STEPS[name] = Step(name=name, func=func, params=params, summary=_summary(func))
        return func

    return register


def reader(fmt: str, suffixes: tuple[str, ...] = ()) -> Callable[[ReaderFunc], ReaderFunc]:
    """Register an input reader for format ``fmt`` (and the file suffixes it handles)."""

    def register(func: ReaderFunc) -> ReaderFunc:
        if fmt in READERS:
            raise ValueError(f"reader {fmt!r} is registered twice")
        READERS[fmt] = Reader(format=fmt, func=func, suffixes=tuple(suffixes), summary=_summary(func))
        return func

    return register


def load_builtin() -> None:
    """Register the steps and readers that come with scpipe (safe to call repeatedly)."""
    import scpipe.io  # noqa: F401
    import scpipe.steps  # noqa: F401


def get_step(name: str) -> Step:
    load_builtin()
    try:
        return STEPS[name]
    except KeyError:
        raise KeyError(f"unknown step {name!r}") from None
