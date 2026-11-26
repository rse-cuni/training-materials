# Lab notes (fictional teaching lab)

All data in this project are synthetic. No real patients.

## Columns in data/raw/cbc_samples.csv
- `wbc`   white blood cells, 10^9/L
- `neut_pct` neutrophils, % of WBC
- `hgb`   haemoglobin, **g/L** (not g/dL)
- `plt`   platelets, 10^9/L
- `lymph` lymphocytes, 10^9/L

## Derived values
- ANC (absolute neutrophil count) = wbc * neut_pct / 100, in 10^9/L.

## Flags
- Use data/raw/reference_ranges.csv. Haemoglobin ranges depend on sex.
- Below `low` -> "L", above `high` -> "H".
- Critical values (show in red): ANC < 0.5, PLT < 20, HGB < 70.
