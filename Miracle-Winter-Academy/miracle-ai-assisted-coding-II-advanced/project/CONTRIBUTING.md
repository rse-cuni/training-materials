# Contributing to scpipe

These conventions keep scpipe predictable: every run can be explained from its
configuration and manifest. A change that ignores them will not be merged, however well
it works.

## Before you start

- One issue, one branch: `fix/<issue>-<short-name>` or `feature/<issue>-<short-name>`.
- Read the issue and [docs/architecture.md](docs/architecture.md). Find the code it touches
  and its tests before you change anything.
- Run the tests first: `python -m pytest` must be green on a clean checkout.

## Steps

A step is one module in `scpipe/steps/`:

1. A frozen dataclass `Params` with a default for every field and a docstring under each
   field (shown by `python -m scpipe describe`). Check values in `__post_init__` and raise
   `ValueError` with a message that says what is allowed.
2. A function decorated with `@step("<name>", Params)` and the signature
   `(adata: AnnData, params: Params, ctx: RunContext) -> AnnData`. The first line of its
   docstring is the summary shown by `list-steps`.
3. Import the module in `scpipe/steps/__init__.py`, in pipeline order.
4. Everything the step decides goes into the provenance with `ctx.record(key, value)`
   (numbers of cells removed, thresholds used, genes found), and is described for humans
   in `ctx.report`.
5. Parameters come from `params`. Never hard-code a value that a parameter exists for.
6. Never remove or change raw counts: they live in `adata.layers["counts"]` after
   `normalize`. A step that filters cells returns a copy (`adata[mask].copy()`).
7. No `print`: use `log = logging.getLogger(__name__)`.

## Readers

A reader is a function in `scpipe/io/readers.py` decorated with
`@reader("<format>", suffixes=(...))`. It returns **cells × genes** with raw integer counts
in `.X` and unique gene symbols as `var_names` (`var_names_make_unique()`).

## Configuration

- New parameters are `snake_case` and **must keep the old behaviour by default**: an
  existing configuration has to give the same result after your change.
- Document every new step and parameter in [docs/steps.md](docs/steps.md).

## Tests

- Every change comes with tests in `tests/`. A bug fix starts with a test that fails
  without the fix.
- Tests use the synthetic data in `tests/conftest.py` (`toy_adata`, `toy_h5ad`,
  `write_config`). No network and no real datasets in tests; the whole suite stays under
  30 seconds.
- Never weaken or delete an existing test to make a change pass. If a test looks wrong,
  say so in the pull request.

## Changelog and commits

- Add a line under `## Unreleased` in [CHANGELOG.md](CHANGELOG.md), with the issue number.
- Commit messages in the imperative, with the issue: `Fix mito_prefix being ignored (#12)`.
