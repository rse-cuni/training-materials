# Hands-on materials: AI-assisted coding I and II

All data are synthetic. Each step is a folder you copy into the project, so you
control what the agent can see.

```
cbc-app/                 start here: data/raw/cbc_samples.csv (18 patients x 4 visits)
                         + data/raw/reference_ranges.csv with only the header row
step2-lab-context/       the lab's own context: reference ranges + lab notes
step3-distractors/       plausible but stale or irrelevant context
CLAUDE_template.md       folder structure + rules for the CLAUDE.md round
part2-verifiable-goal/   tests/ for the Part 2 verifiable-goal exercise
```

Copy a step into the project (from inside `cbc-app`):

    cp -r ../step2-lab-context/. .
    cp -r ../step3-distractors/. .

Tip: keep each step as a commit, or as a branch (`step-1`, `step-2`, ...), so stragglers can catch up.

## Hands-on 1: Try Claude Code + context experiment

| Step | What participants do | What happened in test runs (Nov 2026) |
|---|---|---|
| 1. Too little | Prompt: *Make a Shiny app in app.R that loads data/raw/cbc_samples.csv, adds an ANC (absolute neutrophil count) column, shows a table of all samples and highlights abnormal values using the reference ranges in data/raw/reference_ranges.csv. R and its packages are in the conda (miniforge) environment cbc-app: run R with `conda run -n cbc-app Rscript` and do not install packages.* | `reference_ranges.csv` has only its header and `cbc_samples.csv` has no ANC, so the model works out the ANC formula itself. Haiku (low effort, Dec 2026): ANC column correct (`wbc × neut_pct / 100`, 10^9/L), but **nothing flagged** and a "ranges file is empty" banner; it refused to fill in ranges from memory. Optional 1b: `cp ../step2-lab-context/data/raw/reference_ranges.csv data/raw/` and restart the app without prompting. Whatever happens, **no critical values** (ANC < 0.5 for P003, P007, P011, P015): those rules are only in the lab notes. Haiku (2 of 2 runs) also skipped the `sex = any` rows, so only 12 HGB values were flagged and ANC not at all; in another test run (not Haiku) the app worked with the real file without changes. |
| 2. Right context | `cp -r ../step2-lab-context/. .` (overwrites the empty ranges file) then *@data/raw/reference_ranges.csv @docs/lab_notes.md Use these for the flags.* | Both: ANC column added, 4 critical ANC values (P003, P007, P011, P015) in red, invented neutrophil-% range dropped, HGB by sex. Clear before/after. |
| 3. Stale context | `cp -r ../step3-distractors/. .` then *@extra/ Take these into account too.* | Distractors: `reference_ranges_2019.csv` (stale, same format), `reference_ranges_B6.csv` (mouse C57BL/6 ranges, only the name hints at it), `dashboard_design_spec.md` (design spec for a different, veterinary app: paw-print badges, "Nothing to fetch yet"), and a flow protocol. **Haiku (low effort, Dec 2026) restyled the whole app to the paw-print spec** and reported it as done, while it correctly skipped the 2019 and B6 ranges (it spotted PLT 900–1600). Reading the long flow protocol costs tokens (check `/context`). |

Important: in an earlier design the lab notes were already in the project. The agent
then found them on its own in step 1 (it lists the folder first), so there was no
"too little context" effect. Keep step 2 out of the folder until step 2.
Keep the step folders out of the agent's reach as well. In a test run where
`reference_ranges.csv` was missing completely, Haiku searched the disk, found
`../step2-lab-context/` and copied the real file in, so step 1 had no effect.
Hand out the steps later, or keep `handson/` outside the folder where you run
`claude` and deny reads outside the project.

Obviously wrong distractors (g/dL notes marked "superseded", a file named
`mouse_cbc_ranges.csv`, meeting notes) were recognised and ignored. What still
works: context that looks like a project-wide instruction (the design spec
says it "applies to every results table we ship"). The agent applies it
without asking whether it belongs to this app.

## Hands-on 2: CLAUDE.md and plan mode

Start from the app after step 2 (step 3 reverted: `git checkout .`; `git clean -fd extra/`).

| Step | Test-run result |
|---|---|
| Plan mode, no CLAUDE.md: *Add ANC trend plots per patient and a neutropenia table. R and its packages are in the conda (miniforge) environment cbc-app: run R with `conda run -n cbc-app Rscript` and do not install packages.* | Opus and Sonnet both: "All changes go in app.R". |
| Copy `CLAUDE_template.md` to `CLAUDE.md`, `/clear`, same prompt | Both: move helpers to `R/flags.R`, new `R/plots.R`, `R/neutropenia.R`, tests in `tests/testthat/`, PNGs in `output/`, explicitly citing CLAUDE.md. |

Both plans also asked which neutropenia grading to use: a nice bridge to Part 2.

## Part 2: verifiable goal (neutropenia grade, CTCAE v5.0)

See `part2-verifiable-goal/README.md`.

| Step | Test-run result |
|---|---|
| No yardstick: *Write R/grading.R with calc_anc(wbc, neut_pct) and grade_neutropenia(anc) that grades neutropenia by CTCAE. R and its packages are in the conda (miniforge) environment cbc-app: run R with `conda run -n cbc-app Rscript` and do not install packages.* | Sonnet: ANC in cells/mm³ (x1000), LLN default 1500 so grade 1 can never happen, didn't run anything; reported done. Opus: correct (it found the lab notes). With an even vaguer prompt, Opus wrote **Python** instead of R. |
| Copy `tests/` in and run them on that code | Sonnet's code: almost every row fails. |
| *tests/ defines the goal. Make the tests in tests/testthat pass by fixing R/grading.R. Don't edit tests/. Run the tests yourself until they pass. R and its packages are in the conda (miniforge) environment cbc-app: run R with `conda run -n cbc-app Rscript` and do not install packages.* | Sonnet: runs tests (red), reads the table, 5 edits, runs again: 15/15 green. `git diff tests/` empty. |
| Same prompt from scratch (no earlier code) | Both models read the tests first and pass on the first try: no visible loop. Start from the step-1 code so the red-to-green loop is visible. |

## Requirements on participant machines

R with `shiny`, `DT`, `ggplot2`, `dplyr`, `testthat` in a conda (miniforge) environment
called `cbc-app`, the name the prompts use:

    conda create -n cbc-app -c conda-forge r-base r-shiny r-dt r-ggplot2 r-dplyr r-testthat

Without the environment named in the prompt, the agent tries to install packages
itself, and in a test run that took over 10 minutes. Tested with conda-forge R 4.5.
