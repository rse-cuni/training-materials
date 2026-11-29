# scpipe

A configurable single-cell RNA-seq preprocessing pipeline built on
[scanpy](https://scanpy.readthedocs.io). A TOML file says which steps run in which order
and with which parameters; scpipe validates it, runs the steps, and writes the result
together with a Markdown report and a provenance manifest.

```text
input (10x, h5ad) → qc → filter → normalize → hvg → reduce → cluster → markers
                                                     results/<name>/
                                                       result.h5ad     the processed AnnData
                                                       report.md       what happened, with figures
                                                       manifest.json   versions, parameters, checksums
```

## Quick start

Needs Python ≥ 3.11 with scanpy (the course `miracle` environment has everything).
Run from this folder:

```bash
python -m scpipe fetch-example             # PBMC 3k, about 8 MB, into data/
python -m scpipe run configs/pbmc3k.toml   # about 10 s
python -m pytest                           # the test suite, about 10 s
```

## Commands

| Command | What it does |
|---|---|
| `python -m scpipe run CONFIG` | run a pipeline (`--stop-after STEP`, `--no-h5ad`) |
| `python -m scpipe validate CONFIG` | check a configuration without running it |
| `python -m scpipe list-steps` | the available steps and input readers |
| `python -m scpipe describe STEP` | the parameters of a step, with defaults |
| `python -m scpipe fetch-example` | download the PBMC 3k example data |

## Configuration

```toml
[pipeline]
name = "pbmc3k"
seed = 0
output_dir = "../results/pbmc3k"     # relative to this file

[input]
path = "../data/pbmc3k/filtered_gene_bc_matrices/hg19"
format = "10x_mtx"                   # optional: guessed from the path

[[steps]]                            # one table per step, in run order
name = "filter"
min_genes = 200
max_pct_mt = 5
```

Every parameter of every step: [docs/steps.md](docs/steps.md). How the code is organised:
[docs/architecture.md](docs/architecture.md). Before you change anything:
[CONTRIBUTING.md](CONTRIBUTING.md).

## Project

- Open issues: [ISSUES.md](ISSUES.md)
- Changes per version: [CHANGELOG.md](CHANGELOG.md)
- Licence: CC BY 4.0. A teaching project of the MIRACLE Winter Academy 2026 (Charles
  University); the code is meant to be read, extended and argued with.
