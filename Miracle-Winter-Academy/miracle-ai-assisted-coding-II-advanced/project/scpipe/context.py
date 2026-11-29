"""The run context passed to every step: output folder, report and provenance."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from scpipe.provenance import Provenance
from scpipe.report.markdown import Report


@dataclass
class RunContext:
    """What a step may use besides its data and parameters.

    Steps record every decision that changes the data with :meth:`record` (it ends up
    in ``manifest.json``) and describe it for humans in ``report``.
    """

    output_dir: Path
    seed: int = 0
    report: Report = field(default_factory=Report)
    provenance: Provenance = field(default_factory=Provenance)
    current_step: str | None = None

    @property
    def figures_dir(self) -> Path:
        path = self.output_dir / "figures"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def record(self, key: str, value: Any) -> None:
        """Store a value in the provenance of the current step."""
        self.provenance.record(self.current_step or "pipeline", key, value)
