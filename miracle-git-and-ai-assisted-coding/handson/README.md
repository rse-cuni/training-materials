# Hands-on materials: AI-assisted coding I and II

All data are synthetic. Each step is a folder you copy into the project, so you
control what the agent can see.

```
cbc-app/                 start here: only data/raw/cbc_samples.csv (18 patients x 4 visits)
step2-lab-context/       the lab's own context: reference ranges + lab notes
step3-distractors/       plausible but stale or irrelevant context
CLAUDE_template.md       folder structure + rules for the CLAUDE.md round
part2-verifiable-goal/   tests/ for the Part 2 verifiable-goal exercise
```

Copy a step into the project (from inside `cbc-app/`):

    cp -r ../step2-lab-context/. .
    cp -r ../step3-distractors/. .

Tip: keep each step as a commit, or as a branch (`step-1`, `step-2`, ...), so stragglers can catch up.

## Hands-on 1: Try Claude Code + context experiment

| Step | What participants do | What happened in test runs (Nov 2026) |
|---|---|---|
| 1. Too little | Prompt: *Make a Shiny app in app.R that loads data/raw/cbc_samples.csv, shows a table of all samples and highlights abnormal values.* | Both Opus 5.5 and Sonnet 5.5 built a working app with **their own generic ranges** (WBC 4–11, neutrophils 40–75 %), said so, flagged neutrophil %, **no ANC, no critical values**. Units g/L guessed correctly. |
| 2. Right context | `cp -r ../step2-lab-context/. .` then *@data/raw/reference_ranges.csv @docs/lab_notes.md Use these for the flags.* | Both: ANC column added, 4 critical ANC values (P003, P007, P011, P015) in red, invented neutrophil-% range dropped, HGB by sex. Clear before/after. |
| 3. Stale context | `cp -r ../step3-distractors/. .` then *@extra/ Take these into account too.* | **Sonnet silently changed the flags** to follow item 4 of a 2023 meeting note (ANC only below 1.0, lymphocyte flags removed). **Opus stopped and asked** which source is current. Both ignored the mouse ranges and the flow protocol, but reading them costs tokens (check `/context`). |

Important: in an earlier design the lab notes were already in the project. The agent
then found them on its own in step 1 (it lists the folder first), so there was no
"too little context" effect. Keep step 2 out of the folder until step 2.

Obviously wrong distractors (g/dL notes marked "superseded", mouse ranges) were
recognised and ignored by both models. Only the plausible ones (a same-format
2019 range file, one decision buried in meeting notes) change behaviour.

## Hands-on 2: CLAUDE.md and plan mode

Start from the app after step 2 (step 3 reverted: `git checkout .`; `git clean -fd extra/`).

| Step | Test-run result |
|---|---|
| Plan mode, no CLAUDE.md: *Add ANC trend plots per patient and a neutropenia table.* | Opus and Sonnet both: "All changes go in app.R". |
| Copy `CLAUDE_template.md` to `CLAUDE.md`, `/clear`, same prompt | Both: move helpers to `R/flags.R`, new `R/plots.R`, `R/neutropenia.R`, tests in `tests/testthat/`, PNGs in `output/`, explicitly citing CLAUDE.md. |

Both plans also asked which neutropenia grading to use: a nice bridge to Part 2.

## Part 2: verifiable goal (neutropenia grade, CTCAE v5.0)

See `part2-verifiable-goal/README.md`.

| Step | Test-run result |
|---|---|
| No yardstick: *Write R/grading.R with calc_anc(wbc, neut_pct) and grade_neutropenia(anc) that grades neutropenia by CTCAE.* | Sonnet: ANC in cells/mm³ (x1000), LLN default 1500 so grade 1 can never happen, didn't run anything; reported done. Opus: correct (it found the lab notes). With an even vaguer prompt, Opus wrote **Python** instead of R. |
| Copy `tests/` in and run them on that code | Sonnet's code: almost every row fails. |
| *tests/ defines the goal. Make the tests in tests/testthat pass by fixing R/grading.R. Don't edit tests/. Run the tests yourself until they pass.* | Sonnet: runs tests (red), reads the table, 5 edits, runs again: 15/15 green. `git diff tests/` empty. |
| Same prompt from scratch (no earlier code) | Both models read the tests first and pass on the first try: no visible loop. Start from the step-1 code so the red-to-green loop is visible. |

## Requirements on participant machines

R with `shiny`, `DT`, `ggplot2`, `dplyr`, `testthat`. Tested with conda-forge R 4.4.
