# Version control with Git: Advanced track

Exercise repository for the Advanced-track session *Version control with Git*
(MIRACLE Winter Academy 2026, Monday 30 November).
Session notes: <https://preislet.github.io/miracle-winter-academy-2026/workshops/git/#advanced>

`cbc-report.bundle` is a complete Git repository in one file: a small R project
(per-patient summaries of synthetic blood counts, with testthat tests), its
history, and four branches to work with.

| Branch | What it is |
|---|---|
| `main` | the project |
| `agent/lymphopenia` | a change prepared by an AI agent: review it as a pull request |
| `feature/round-report` | a colleague's change |
| `feature/units-in-names` | another colleague's change |
| `agent/faster-summary` | an agent's refactoring: run the tests before you merge it |

## Set up

In the terminal (Git Bash on Windows). Replace `<you>` with your GitHub username;
the GitHub repository `miracle-academy` must exist and be empty.

```bash
cd ~/miracle-academy
curl -LO https://github.com/rse-cuni/training-materials/raw/main/Miracle-Winter-Academy/miracle-git-advanced/cbc-report.bundle
git clone cbc-report.bundle cbc-report
cd cbc-report
git fetch --update-head-ok origin 'refs/heads/*:refs/heads/*'   # every branch as a local branch
git remote remove origin
git remote add origin https://github.com/<you>/miracle-academy.git
git push -u origin main          # main first: it becomes the default branch
git push -u origin --all         # then all the other branches
```

Check that it works:

```bash
Rscript tests/run_tests.R      # [ FAIL 0 | WARN 0 | SKIP 0 | PASS 13 ]
Rscript scripts/report.R       # report: 18 patients, 3 with anaemia, 4 with neutropenia
```

## For instructors

- `project/` is the final state of `main`; `branches/*.patch` are the four branches.
- `bash make_bundle.sh` rebuilds `cbc-report.bundle` from them (same commit hashes
  every time). Rebuild and commit the bundle after any change.
- What is planted in each branch, and the expected results: `INSTRUCTORS.md`.
