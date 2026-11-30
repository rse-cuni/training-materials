# AI-assisted coding II: Advanced track

Materials for the Advanced-track session *AI-assisted coding II: improve and extend an
existing tool* (MIRACLE Winter Academy 2026, Tuesday 1 December, 15:05–16:15).
Session notes: <https://preislet.github.io/miracle-winter-academy-2026/workshops/ai-coding-2/#advanced>

`scpipe.bundle` is a complete Git repository in one file: **scpipe**, a configurable
single-cell preprocessing pipeline built on scanpy (about 1,700 lines of Python, 60 tests,
16 commits by four authors, releases 0.1.0–0.4.0) with four open issues in `ISSUES.md`.

## Set up

In the terminal (Git Bash on Windows), with the course environment:

```bash
cd ~/miracle-academy
curl -LO https://github.com/rse-cuni/training-materials/raw/main/Miracle-Winter-Academy/miracle-ai-assisted-coding-II-advanced/scpipe.bundle
git clone scpipe.bundle scpipe
cd scpipe
conda activate miracle
python -m pytest                 # 60 passed
python -m scpipe list-steps
```

Real data (optional, about 8 MB): `python -m scpipe fetch-example`, then
`python -m scpipe run configs/pbmc3k.toml`. If you did the Python session in the morning,
you can copy the data instead:

```bash
mkdir -p data/pbmc3k
cp -r ~/miracle-academy/miracle-python-singlecell/data/filtered_gene_bc_matrices data/pbmc3k/
```

## For instructors

| Path | What |
|---|---|
| `project/` | the final state of `main` (read it here without cloning) |
| `tools/build_history.py`, `make_bundle.sh` | build `scpipe.bundle` from `project/` (same commit hashes every time) |
| `solutions/*.patch` | reference solutions of the four issues, one commit each |
| `check_solutions.sh` | applies each solution to a fresh clone, runs the tests, and checks that its new tests fail without it |
| `INSTRUCTORS.md` | what is planted where, expected results, what agents tend to get wrong |

After any change to `project/`: `bash make_bundle.sh`, then
`bash check_solutions.sh <python of the miracle env>`.
