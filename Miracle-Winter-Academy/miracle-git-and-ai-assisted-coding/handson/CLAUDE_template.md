# CBC app

Shiny app for exploring synthetic blood counts. Data are synthetic; never add real patient data.

## Folder structure (keep to it)
- `data/raw/`        input data, read-only: never modify or overwrite
- `data/processed/`  data written by scripts
- `R/`               functions only, one topic per file (e.g. `R/flags.R`, `R/plots.R`)
- `app.R`            the Shiny app only: UI and server, calls functions from `R/`
- `tests/testthat/`  tests for the functions in `R/`
- `output/`          figures and generated tables
- `docs/`            notes for humans

## Rules
- R with tidyverse; no new packages without asking first.
- SI units: 10^9/L for cells, g/L for haemoglobin. Reference ranges come from `data/raw/reference_ranges.csv`.
- Small functions with roxygen comments; no copy-pasted code between files.
- After a change: run the tests, then summarise what changed in 3 bullets.
