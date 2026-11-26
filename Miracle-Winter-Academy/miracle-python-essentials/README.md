# Python essentials for reading and reviewing code

Hands-on materials for the Basic-track session *Python essentials for reading and
reviewing code* (MIRACLE Winter Academy 2026, Tuesday 1 December).
Session notes: <https://preislet.github.io/miracle-winter-academy-2026/workshops/python/#basic>

Copy this folder to your own working folder before you start, so that the files
the scripts create don't end up in the course repository.

| File | What it is |
|---|---|
| `hello.py` | A first script: prints a greeting and which Python runs it |
| `summary.py` | Reads the blood-count data and writes a per-patient summary to `results/` |
| `summary_v1.py` – `summary_v3.py` | Versions of `summary.py` changed for a task, each with a problem to find (prepared by the instructors for demonstration) |
| `data/cbc_samples.csv` | Synthetic complete blood counts: 18 patients x 4 visits (the same data as in *AI-assisted coding I*) |

Run the scripts from inside this folder, with the `miracle` environment active:

```bash
conda activate miracle
python hello.py
python summary.py
```

All data are synthetic.
