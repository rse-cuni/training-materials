"""Provenance: everything needed to know how a result was produced.

Written as ``manifest.json`` next to the results: package versions, the configuration
and its checksum, a checksum of the input, and for every step its parameters, run time,
cell and gene counts and the values it recorded.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import platform
import subprocess
from dataclasses import dataclass, field
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any

import numpy as np

TRACKED_PACKAGES = ("scanpy", "anndata", "numpy", "pandas", "scipy", "igraph", "leidenalg")


def sha256_of(path: Path) -> str:
    """Checksum of a file, or of all files in a folder (sorted by name)."""
    digest = hashlib.sha256()
    files = sorted(p for p in path.rglob("*") if p.is_file()) if path.is_dir() else [path]
    for file in files:
        digest.update(file.name.encode())
        with open(file, "rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
    return digest.hexdigest()


def package_versions() -> dict[str, str]:
    versions = {"python": platform.python_version()}
    for name in TRACKED_PACKAGES:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = "not installed"
    return versions


def git_commit(path: Path) -> str | None:
    """The commit of the scpipe checkout, if it is a git repository."""
    try:
        out = subprocess.run(["git", "-C", str(path), "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=5, check=True)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() or None


def _jsonable(value: Any) -> Any:
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return _jsonable(dataclasses.asdict(value))
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, np.generic):
        return value.item()
    return value


@dataclass
class Provenance:
    started: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    versions: dict[str, str] = field(default_factory=package_versions)
    config: dict[str, Any] = field(default_factory=dict)
    input: dict[str, Any] = field(default_factory=dict)
    steps: list[dict[str, Any]] = field(default_factory=list)
    scpipe_commit: str | None = None

    def start_step(self, name: str, params: Any) -> None:
        self.steps.append({"name": name, "params": _jsonable(params), "recorded": {}})

    def finish_step(self, name: str, seconds: float, n_obs: int, n_vars: int) -> None:
        entry = self._entry(name)
        entry.update(seconds=round(seconds, 3), n_obs=n_obs, n_vars=n_vars)

    def record(self, step: str, key: str, value: Any) -> None:
        self._entry(step)["recorded"][key] = _jsonable(value)

    def _entry(self, name: str) -> dict[str, Any]:
        for entry in reversed(self.steps):
            if entry["name"] == name:
                return entry
        self.start_step(name, {})
        return self.steps[-1]

    def to_dict(self) -> dict[str, Any]:
        return _jsonable(dataclasses.asdict(self))

    def write(self, path: Path) -> None:
        path.write_text(json.dumps(self.to_dict(), indent=2) + "\n")
