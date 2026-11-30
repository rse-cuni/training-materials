# Instructor notes (spoilers)

## `agent/lymphopenia`: review an agent's pull request

Commit message: "Add lymphopenia flag … While here, simplify flag_anaemia() and update
the tests to match. All tests pass." The tests do pass. Things to find in the diff:

1. **Out of scope:** `flag_anaemia()` now uses 120 g/L for everyone. Men's threshold
   (130 g/L, WHO) is gone. Nobody asked for that.
2. **A test was changed to fit the code:** `test-flags.R` now says
   `expect_false(flag_anaemia(125, "M"))`, under the test name "anaemia thresholds
   differ for women and men", which is now false. `test-summary.R` changed its
   expected `anaemic_visits` from `c(1, 1)` to `c(0, 1)`.
3. **The new flag has no test.**
4. The report output does **not** change (no man in the data has haemoglobin
   between 120 and 129), so running the report would not reveal it either.

Good outcome: a review comment on GitHub ("Request changes"), then either fix on the
branch (revert the anaemia part, add a lymphopenia test) or ask the agent to.
`CLAUDE.md` says "never weaken or delete a test": the agent broke a project rule.

## `feature/round-report` + `feature/units-in-names`: merge conflict

Both change the `mean_wbc` line in `R/summary.R`. Merge one pull request on GitHub
(e.g. round-report); the other then shows "This branch has conflicts". Resolve
locally:

```bash
git switch feature/units-in-names
git fetch origin              # local main is behind: round-report was merged on GitHub
git merge origin/main         # CONFLICT (content): Merge conflict in R/summary.R
```

The conflict block covers two lines on each side (`mean_wbc…` and `min_hgb…`).
Correct resolution keeps both intentions:

```r
      mean_wbc_10e9_per_L = round(mean(p$wbc), 1),
      min_hgb_g_per_L = min(p$hgb),
```

A hasty resolution that keeps only one side's `mean_wbc` line drops `min_hgb`; the
test "summary columns" then fails (`[ FAIL 1 … ]`). Then `git add`, `git commit`,
run the tests, `git push`, and merge the pull request on GitHub.

## `agent/faster-summary`: tests as a gate

Rewrites `summarise_patients()` with `aggregate()`. The bug is one token:
`flag_anaemia(cbc$hgb, cbc$sex[1])` uses the **first row's sex for everyone**. In the
data the first patient is a man, so women with haemoglobin 120–129 g/L are flagged.

```text
Rscript tests/run_tests.R
FAILURE: 'test-summary.R:21:3'
Expected `s$anaemic_visits` to equal `c(1, 1)`.
[ FAIL 1 | WARN 0 | SKIP 0 | PASS 12 ]

Rscript scripts/report.R
report: 18 patients, 6 with anaemia, 4 with neutropenia     # main: 3 with anaemia
```

Ask first: "Would you have seen it in the diff?" Most people won't. Point: the test
was written for exactly this requirement ("anaemia uses each patient's own sex"), and
it catches what review missed. Contrast with `agent/lymphopenia`: there the tests
were green because the agent changed them. Tests catch what they test; review checks
the tests.

## Worktrees: two agents in parallel (live, nothing prepared)

```bash
git worktree add ../cbc-plt -b agent/thrombocytopenia
git worktree add ../cbc-plot -b agent/hgb-plot
```

Suggested tasks: (1) "Add a thrombocytopenia flag (platelets below 150 x 10^9/L) with
tests and a column in the summary." (2) "Add scripts/plot_hgb.R: haemoglobin over the
visits, one line per patient, base R, saved to results/hgb.png." Run `claude` in each
folder. Both may touch `README.md`; that is a second, natural conflict.

Clean up: `git worktree list`, `git worktree remove ../cbc-plt`.

## Optional CI

`ci/tests.yml` → `.github/workflows/tests.yml`, commit, push (token needs
*Workflows: Read and write*). On GitHub the run takes about 1–2 minutes (testthat from
the Posit package manager binaries). Push `agent/faster-summary` changes and watch the
check go red on its pull request.
