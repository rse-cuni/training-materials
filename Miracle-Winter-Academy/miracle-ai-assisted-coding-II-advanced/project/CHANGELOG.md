# Changelog

## Unreleased

## 0.4.0 (2026-10-13)

- QC: ribosomal fraction (`pct_counts_ribo`, parameter `ribo_prefixes`); gene groups are
  now flagged in one pass over the gene names.

## 0.3.0 (2026-06-02)

- `CONTRIBUTING.md` with the project's conventions, `docs/architecture.md`.
- `docs/steps.md`: every step and parameter.

## 0.2.0 (2026-02-16)

- Test suite with synthetic data (`tests/conftest.py`): no network, under 30 seconds.

## 0.1.0 (2025-11-03)

- First release: TOML configuration with validation; step and reader registries; readers
  for 10x folders and h5ad files; steps `qc`, `filter`, `normalize`, `hvg`, `reduce`,
  `cluster`, `markers`; Markdown report and provenance manifest; command-line interface
  (`run`, `validate`, `list-steps`, `describe`, `fetch-example`).
