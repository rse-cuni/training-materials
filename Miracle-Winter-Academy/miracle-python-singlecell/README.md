# Python tools for single-cell analysis

Hands-on materials for the Advanced-track session *Python tools for single-cell
analysis* (MIRACLE Winter Academy 2026, Tuesday 1 December).
Session notes: <https://preislet.github.io/miracle-winter-academy-2026/workshops/python/#advanced>

Copy this folder to your own working folder before you start, so that the files
the notebooks create don't end up in the course repository.

| File | What it is |
|---|---|
| `01_anndata.ipynb` | Part 1: the AnnData object |
| `02_scanpy_workflow.ipynb` | Part 2: QC to annotated cell types with Scanpy (PBMC 3k) |
| `03_scvi_integration.ipynb` | Part 3: batch integration of PBMC 3k and 10k with scVI |
| `04_r_python.ipynb`, `04_read_in_R.R` | Part 4 (optional): the result in R with zellkonverter |
| `solutions/` | the same notebooks, solved, with their outputs (they run from the main folder) |
| `pbmc_data.py` | downloads and loads the two public 10x PBMC datasets |
| `CLAUDE.md`, `.claude/`, `tutor/` | the AI tutor (Claude Code) |
| `notes.md`, `progress.md` | written by the tutor while you work |

## Getting started

1. With the `miracle` environment active (plus `scvi-tools` for Part 3), start
   the data download (about 45 MB, it can take a few minutes):

   ```bash
   conda activate miracle
   python pbmc_data.py
   ```

2. Open this folder in Positron, select the `miracle` Python interpreter and open
   `01_anndata.ipynb`.
3. In Positron's terminal (in this folder) start the tutor: type `claude`, answer
   yes when asked whether you trust the folder, then type `start`.

The notebooks write into `data/`, `results/` and `models/` inside this folder.

The datasets are public 10x Genomics demo data: *3k PBMCs from a Healthy Donor*
and *10k PBMCs from a Healthy Donor (v3 chemistry)*.
