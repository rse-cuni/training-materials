# cbc-report

A small R project: per-patient summaries of complete blood counts, with clinical
flags for anaemia and neutropenia. All data are synthetic.

```
data/cbc_samples.csv      18 patients x 4 visits (raw data: never edit)
R/flags.R                 clinical flags (anaemia, neutropenia)
R/summary.R               one row per patient
scripts/report.R          writes results/report.csv
tests/testthat/           tests for R/
tests/run_tests.R         runs all tests
```

## Run

From this folder:

```bash
Rscript tests/run_tests.R      # all tests must pass
Rscript scripts/report.R       # writes results/report.csv
```

Needs R and the package `testthat`.

## Units

| Column | Unit |
|---|---|
| `wbc`, `lymph`, `plt` | 10^9/L |
| `neut_pct` | % of white cells |
| `hgb` | g/L |
