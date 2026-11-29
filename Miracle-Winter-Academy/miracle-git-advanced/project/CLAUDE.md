# cbc-report

R project: per-patient summaries of complete blood counts (synthetic data).
See README.md for the layout and the units.

## Commands
- Tests: `Rscript tests/run_tests.R` (must pass before every commit)
- Report: `Rscript scripts/report.R`

## Rules
- Work on a branch, never directly on `main`. One task, one branch.
- Run the tests before you commit. Never weaken or delete a test to make it
  pass; if a test looks wrong, stop and ask.
- Change only what the task asks for. Mention anything else you noticed instead
  of fixing it.
- Never edit `data/`: it is raw data.
- Never push to `main`, never force-push, never rewrite history.
