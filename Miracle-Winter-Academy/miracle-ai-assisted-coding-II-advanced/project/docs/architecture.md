# Architecture

```text
python -m scpipe run configs/pbmc3k.toml
        │
        ▼
cli.py ──► config.py: load_config()        TOML → PipelineConfig
        │      │  checks every [[steps]] table against the step's Params dataclass
        │      ▼
        └► runner.py: run_pipeline()
               │  io/readers.py: read_input()        reader chosen by format or path
               │  for each step: registry.STEPS[name].func(adata, params, ctx)
               │  writes report.md, manifest.json, result.h5ad
               ▼
           steps/*.py   qc → filter → normalize → hvg → reduce → cluster → markers
```

## Modules

| Module | Responsibility |
|---|---|
| `registry.py` | `@step` and `@reader` decorators; the `STEPS` and `READERS` tables. `load_builtin()` imports `scpipe.steps` and `scpipe.io`, which registers everything. |
| `config.py` | Reads TOML, resolves paths relative to the config file, turns each step table into its `Params` dataclass (type checks, `Literal` choices, `__post_init__` validation). Raises `ConfigError` with a readable message. |
| `runner.py` | Reads the input, runs the steps in order, times them, writes the outputs. |
| `context.py` | `RunContext`: what a step gets besides data and parameters: `output_dir`, `seed`, `report`, `provenance`, `record()`. |
| `provenance.py` | The manifest: versions, config checksum, input checksum, and per step: parameters, seconds, cell/gene counts, recorded values. |
| `report/markdown.py` | `Report`: sections with text, tables and figures, written as Markdown. |
| `plots.py` | Matplotlib figures for the report (PNG). |
| `io/readers.py` | Input readers and format guessing. |
| `steps/` | One module per step, each with its `Params`. |
| `cli.py` | Commands `run`, `validate`, `list-steps`, `describe`, `fetch-example`. |
| `example.py` | Download of the PBMC 3k example data. |

## Data flow and invariants

- The AnnData object flows through the steps; each step returns it (filtering steps return
  a new, smaller object).
- `.X` holds raw counts until `normalize`; from then on raw counts are in
  `layers["counts"]` and `adata.raw` holds all genes, normalised (used by `markers`).
- QC columns in `obs` come from `qc` and are used by `filter`; `filter` refuses to run
  without them.
- Every step records what it decided in the manifest. A result without a manifest entry for
  a decision is a bug.

## Adding things

See [CONTRIBUTING.md](../CONTRIBUTING.md): a step is a module with `Params` and `@step`; a
reader is a function with `@reader`. Neither needs changes to the runner or the config code.
