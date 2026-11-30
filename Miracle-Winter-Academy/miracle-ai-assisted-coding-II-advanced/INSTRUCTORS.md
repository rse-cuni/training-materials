# Instructor notes (spoilers)

Reference solutions: `solutions/*.patch` (apply with `git am` on a clone of the bundle).
All four pass the full test suite; each one's new tests fail without it.

## The codebase in one minute

- `python -m scpipe run CONFIG` → `cli.py` → `config.load_config()` (TOML → one frozen
  `Params` dataclass per step, validated) → `runner.run_pipeline()` → `io/readers.read_input()`
  → every step `STEPS[name].func(adata, params, ctx)` → `report.md`, `manifest.json`, `result.h5ad`.
- Steps register themselves with `@step(name, Params)`; readers with `@reader(format, suffixes)`.
  Adding a step or a reader needs **no change** to the runner or the config code.
- `CONTRIBUTING.md` is the specification for every change: Params with defaults and field
  docstrings, `ctx.record()` for every decision, report section, docs/steps.md, CHANGELOG,
  tests on the synthetic data, defaults keep the old behaviour, no `print`.
- PBMC 3k with `configs/pbmc3k.toml`: 2,638 of 2,700 cells, 9 clusters, ~8 s.

## #12 bug: `mito_prefix` ignored (main path, ~15 min)

- Planted in commit "QC: ribosomal fraction, flag gene groups in one pass" (0.4.0, Martin
  Král): `names.str.startswith("MT-")` instead of `params.mito_prefix`. `git log -p
  scpipe/steps/qc.py` or `git blame` shows it; at `v0.3.0` the code is correct.
- Clue in the code itself: the warning prints `params.mito_prefix` while the flag uses "MT-".
- Test first (rename the toy genes to `mt-`, `Params(mito_prefix="mt-")`, expect 10 genes):
  fails on main with `assert 0 == 10`; the fix is one line.
- Good review points: CHANGELOG line under Unreleased; commit message with `(#12)`; the
  test is in `tests/test_qc.py` and uses `toy_adata`, not real mouse data.
- Agents sometimes "fix" it by lower-casing all names (`str.lower().startswith("mt-")`):
  that changes behaviour for every dataset and ignores the parameter. Ask: what does
  CONTRIBUTING say about parameters?

## #15 adaptive QC (main path, ~25 min)

Reference: `filter` gets `method: Literal["fixed", "mad"] = "fixed"` and `nmads = 5.0`;
outliers on `log1p(total_counts)` and `log1p(n_genes_by_counts)` (both sides) and
`pct_counts_mt` (upper side); `obs["qc_outlier"]`; thresholds in the report (table) and the
manifest (`thresholds`, `method`).

- PBMC 3k with `method = "mad"`, `nmads = 5`: **2,554** cells kept (fixed: 2,638). Thresholds:
  counts 708–6,810, genes 366–1,820, mitochondrial ≤ 4.73 %. MAD here is a bit *stricter*
  than the tutorial's fixed numbers: a good discussion ("is adaptive always more lenient?").
- Toy data: removes all 15 damaged and 10 empty cells with no tuning.
- Review checklist for their (agent's) version:
    - default must stay `"fixed"` (existing configs unchanged: CONTRIBUTING);
    - MAD on the **log** scale for counts and genes, not on raw counts;
    - mitochondrial % on the upper side only (low mito is not a problem);
    - the thresholds that were actually used are reported, not just "5 MADs";
    - `method` validated (`Literal` gives "must be one of" in the config);
    - docs/steps.md and CHANGELOG;
    - no change to existing tests (only additions).
- Typical agent detours: a new separate step `qc_outliers` (acceptable if well argued, but
  the issue asked for the filter step), `scipy.stats.median_abs_deviation` with
  `scale="normal"` (that multiplies the MAD by 1.4826: a different threshold; ask which one
  the literature means), forgetting `qc_outlier`.

## #18 count tables (optional, worktree A)

Reference: `@reader("counts_table", suffixes=(".csv", ".csv.gz", ".tsv", ".tsv.gz", ".txt",
".txt.gz"))`; `pd.read_csv(..., index_col=0)`; **transpose** to cells × genes; sparse;
`var_names_make_unique()`.

- The trap is the orientation: a reader that forgets the transpose returns genes as cells,
  and nothing crashes. The reference test compares the shape and the values with the toy
  data written as a GEO-style table.
- `guess_format` already handles multi-part suffixes (`.tsv.gz`) through `endswith`.

## #21 cell cycle (optional, worktree B)

Reference: `scpipe/steps/cell_cycle.py` with `species` ("human"/"mouse") and `min_genes`;
gene lists in `scpipe/data/cell_cycle_genes.tsv` (Tirosh 2016 / Seurat `cc.genes`, 43 S +
54 G2M), read with `importlib.resources`; refuses to run before `normalize`; phases per
cluster in the report.

- **Trap: `.gitignore` contains `data/`, which also ignores `scpipe/data/`.** The new gene
  file is silently not committed: tests pass locally, the branch is broken for everybody
  else. The reference solution changes `.gitignore` to `/data/` and `/results/`. Ask the room:
  "Is every new file in the commit?" (`git status --ignored`, or clone the branch and run the
  tests).
- PBMC 3k (after `cluster`): 35 S and 41 G2M genes found (others were removed by
  `min_cells`), G1 1,704, S 830, G2M 104 cells. 830 "S-phase" resting blood cells is
  implausible: phase scores on sparse data are noisy. Good discussion of a result that runs
  but should not be trusted blindly.

## What a live agent did (Claude Code, dry run on 29 Nov)

With the prompts from the web page, on a fresh clone of the bundle:

- **Tour:** 18 s, a correct 15-line map of the code (entry points, registry, conventions).
- **#12:** 50 s. Made the branch, wrote a failing test (`assert 0 == 10`), found the
  commit that introduced the bug in the git history by itself, one-line fix, CHANGELOG line.
- **#15:** about 3 minutes of agent time, but ~14 minutes on the clock (the first test run
  in a fresh folder was slow). 15 new tests, no existing test changed (one end-to-end test
  *added* to `test_runner.py`), default kept as "fixed". It raised two good review points
  itself: unscaled MAD (best-practices book) vs. MAD × 1.4826 (scater, Germain et al.), and
  that with bug #12 the MAD for mito % on mouse data is 0. Plan for 20–25 minutes including
  the review.

## Timing (70 min)

| Min | |
|---|---|
| 0–5 | slides: reading someone else's code with an agent |
| 5–15 | set-up, tests green, tour: the agent explains the architecture |
| 15–30 | #12 test first |
| 30–55 | #15, then review against CONTRIBUTING |
| 55–65 | fast ones: #18 and #21 in two worktrees |
| 65–70 | wrap-up |
