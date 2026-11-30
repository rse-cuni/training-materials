"""Command-line interface: ``python -m scpipe <command>``."""

from __future__ import annotations

import argparse
import dataclasses
import logging
import sys
import typing
from pathlib import Path

from scpipe import __version__
from scpipe.config import ConfigError, load_config
from scpipe.example import fetch_example
from scpipe.registry import READERS, STEPS, load_builtin


def _cmd_run(args: argparse.Namespace) -> int:
    from scpipe.runner import run_pipeline  # imports scanpy: only when needed

    config = load_config(args.config)
    result = run_pipeline(config, stop_after=args.stop_after, write_h5ad=not args.no_h5ad)
    print(f"done: {result.adata.n_obs} cells x {result.adata.n_vars} genes")
    print(f"report:   {result.report_path}")
    print(f"manifest: {result.manifest_path}")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    print(f"{args.config}: OK ({len(config.steps)} steps: {', '.join(n for n, _ in config.steps)})")
    return 0


def _cmd_list_steps(args: argparse.Namespace) -> int:
    width = max(len(name) for name in STEPS)
    for name, step in STEPS.items():
        print(f"{name:<{width}}  {step.summary}")
    print("\nreaders: " + ", ".join(sorted(READERS)))
    return 0


def _cmd_describe(args: argparse.Namespace) -> int:
    if args.step not in STEPS:
        print(f"unknown step {args.step!r}; see: python -m scpipe list-steps", file=sys.stderr)
        return 2
    step = STEPS[args.step]
    print(f"{step.name}: {step.summary}\n")
    hints = typing.get_type_hints(step.params)
    docs = _field_docs(step.params)
    for field in dataclasses.fields(step.params):
        hint = getattr(hints[field.name], "__name__", str(hints[field.name]).replace("typing.", ""))
        print(f"  {field.name} = {field.default!r}   ({hint})")
        if field.name in docs:
            print(f"      {docs[field.name]}")
    return 0


def _field_docs(params: type) -> dict[str, str]:
    """Docstrings written under dataclass fields (read from the source)."""
    import ast
    import inspect

    try:
        tree = ast.parse(inspect.getsource(params))
    except (OSError, TypeError):
        return {}
    docs, body = {}, tree.body[0].body
    for node, following in zip(body, body[1:]):
        if (isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
                and isinstance(following, ast.Expr) and isinstance(following.value, ast.Constant)):
            docs[node.target.id] = str(following.value.value).strip()
    return docs


def _cmd_fetch_example(args: argparse.Namespace) -> int:
    path = fetch_example(Path(args.dest))
    print(f"example data in {path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="scpipe", description="Configurable single-cell preprocessing.")
    parser.add_argument("--version", action="version", version=f"scpipe {__version__}")
    parser.add_argument("-v", "--verbose", action="store_true", help="debug logging")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run a pipeline")
    run.add_argument("config", help="TOML configuration file")
    run.add_argument("--stop-after", metavar="STEP", help="stop after this step")
    run.add_argument("--no-h5ad", action="store_true", help="do not write result.h5ad")
    run.set_defaults(func=_cmd_run)

    validate = sub.add_parser("validate", help="check a configuration without running it")
    validate.add_argument("config")
    validate.set_defaults(func=_cmd_validate)

    sub.add_parser("list-steps", help="list the available steps and readers").set_defaults(func=_cmd_list_steps)

    describe = sub.add_parser("describe", help="parameters of one step")
    describe.add_argument("step")
    describe.set_defaults(func=_cmd_describe)

    fetch = sub.add_parser("fetch-example", help="download the PBMC 3k example data (about 8 MB)")
    fetch.add_argument("--dest", default="data", help="folder to download into (default: data)")
    fetch.set_defaults(func=_cmd_fetch_example)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    load_builtin()
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(levelname)s %(name)s: %(message)s")
    try:
        return args.func(args)
    except ConfigError as err:
        print(f"configuration error: {err}", file=sys.stderr)
        return 2
