# Part 2 hands-on: a verifiable goal

Flow:
1. Without the yardstick: ask for `R/grading.R` (prompt on the slide). Note what it chose.
2. Copy `tests` into your `cbc-app` project and run the tests on that code: how many fail?
3. Ask the agent to make them pass without editing `tests`. Watch red -> green.
4. `git diff tests/` must be empty.

Goal: `R/grading.R` with two functions
- `calc_anc(wbc, neut_pct)`: ANC in 10^9/L, rounded to 2 decimals
- `grade_neutropenia(anc, lln = 2.0)`: integer CTCAE v5.0 grade 0-4, NA for NA

The yardstick is `tests/expected_grades.csv` (hand-checked cases, mostly at the
boundaries) plus `tests/testthat/test-grading.R`.

Why this example:
- Boundaries (exactly 1.5, 1.0, 0.5, LLN) are where code usually goes wrong (`<` vs `<=`).
- CTCAE v6 moved the neutrophil cut-points. An agent working from memory may mix
  v5 and v6; the test table decides, not the model's memory (row with ANC 1.2).
- An agent under pressure may "fix" the tests instead of the code: check `git diff tests/`.

CTCAE v5.0 neutrophil count decreased (10^9/L):
grade 1 <LLN-1.5, grade 2 <1.5-1.0, grade 3 <1.0-0.5, grade 4 <0.5.
Source: NCI CTCAE v5.0 quick reference.

Run the tests from the project root:

    conda run -n cbc-app Rscript -e 'testthat::test_dir("tests/testthat")'
