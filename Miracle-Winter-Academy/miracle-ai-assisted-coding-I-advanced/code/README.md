# cbc-toolkit

Small toolkit for complete blood count (CBC) data, used in the MIRACLE Winter Academy session
**AI-assisted coding I (Advanced)**. The data are synthetic: 18 patients, 4 visits each.

| Path | What it is |
|---|---|
| `data/cbc_samples.csv` | Input data, one row per sample. Read-only. |
| `src/cbc/io.py` | `load_samples()`: read the CSV and check its columns |
| `src/cbc/flags.py` | Absolute neutrophil count, neutropenia and anaemia flags |
| `tests/test_cbc.py` | Tests for `src/cbc/` |
| `scripts/old_report.py` | Legacy report script: the refactoring target |
| `pyproject.toml` | Project metadata, dependencies and pytest settings |

Units: `wbc`, `plt`, `lymph` in 10^9/L, `neut_pct` in %, `hgb` in g/L.

## Run

Use the course `miracle` conda environment and run everything from this folder:

```bash
conda activate miracle
python -m pytest                 # run the tests
python scripts/old_report.py     # writes results/report.csv
```

## Licence

CC BY 4.0, Charles University. Written with help from Claude Code (Anthropic); reviewed by the
course instructors.
