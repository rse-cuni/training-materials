"""A small Markdown report: one section per step, with text, tables and figures."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd


@dataclass
class Section:
    title: str
    blocks: list[str] = field(default_factory=list)


@dataclass
class Report:
    title: str = "scpipe report"
    sections: list[Section] = field(default_factory=list)

    def section(self, title: str) -> Section:
        """The section with this title, created at the end if it does not exist yet."""
        for existing in self.sections:
            if existing.title == title:
                return existing
        new = Section(title)
        self.sections.append(new)
        return new

    def add_text(self, title: str, text: str) -> None:
        self.section(title).blocks.append(text.strip())

    def add_table(self, title: str, table: pd.DataFrame, caption: str | None = None) -> None:
        block = table.to_markdown(index=False) if _has_tabulate() else _simple_table(table)
        if caption:
            block = f"*{caption}*\n\n{block}"
        self.section(title).blocks.append(block)

    def add_figure(self, title: str, path: Path, caption: str, relative_to: Path) -> None:
        self.section(title).blocks.append(f"![{caption}]({path.relative_to(relative_to).as_posix()})")

    def to_markdown(self) -> str:
        parts = [f"# {self.title}"]
        for sec in self.sections:
            parts.append(f"## {sec.title}")
            parts.extend(sec.blocks)
        return "\n\n".join(parts) + "\n"

    def write(self, path: Path) -> None:
        path.write_text(self.to_markdown())


def _has_tabulate() -> bool:
    try:
        import tabulate  # noqa: F401
    except ImportError:
        return False
    return True


def _simple_table(table: pd.DataFrame) -> str:
    """Markdown table without the optional `tabulate` package."""
    header = "| " + " | ".join(str(c) for c in table.columns) + " |"
    rule = "|" + "|".join("---" for _ in table.columns) + "|"
    rows = ["| " + " | ".join(_fmt(v) for v in row) + " |" for row in table.itertuples(index=False)]
    return "\n".join([header, rule, *rows])


def _fmt(value: object) -> str:
    if isinstance(value, float):
        return f"{value:.3g}"
    return str(value)
