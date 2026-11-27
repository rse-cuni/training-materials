"""Download and load the two public 10x PBMC datasets used in the notebooks.

The files are downloaded once into the folder `data/` next to this file and read
from there afterwards. To download both at once (before opening the notebooks), run:

    python pbmc_data.py

Datasets (10x Genomics, freely available):
- PBMC 3k:  2,700 cells, v1 chemistry, genome hg19
- PBMC 10k: about 11,800 cells, v3 chemistry, genome GRCh38
"""

import os
import shutil
import sys
import tarfile
import urllib.request
import warnings
from pathlib import Path

import scanpy as sc

DATA_DIR = Path(__file__).resolve().parent / "data"

PBMC3K_URL = "https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz"
PBMC10K_URL = "https://cf.10xgenomics.com/samples/cell-exp/3.0.0/pbmc_10k_v3/pbmc_10k_v3_filtered_feature_bc_matrix.h5"


def _download(url, target):
    """Download `url` to `target` unless it is already there."""
    if target.exists():
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    # one temporary file per process: a notebook and pbmc_data.py may download at the same time
    partial = target.with_name(f"{target.name}.{os.getpid()}.part")
    print(f"Downloading {target.name} ...", flush=True)
    # 10x refuses Python's default user agent, so identify like a browser download tool
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (pbmc_data.py)"})
    try:
        with urllib.request.urlopen(request) as response, open(partial, "wb") as out:
            shutil.copyfileobj(response, out)
    except OSError as err:
        partial.unlink(missing_ok=True)
        sys.exit(f"Download failed ({err}).\nDownload {url}\nby hand and save it as {target}")
    partial.replace(target)
    return target


def load_pbmc3k():
    """PBMC 3k as AnnData with raw counts in .X (gene symbols as var_names)."""
    archive = _download(PBMC3K_URL, DATA_DIR / "pbmc3k_filtered_gene_bc_matrices.tar.gz")
    matrix_dir = DATA_DIR / "filtered_gene_bc_matrices" / "hg19"
    if not matrix_dir.exists():
        with tarfile.open(archive) as tar:
            tar.extractall(DATA_DIR, filter="data")
    adata = sc.read_10x_mtx(matrix_dir, var_names="gene_symbols")
    adata.var_names_make_unique()
    return adata


def load_pbmc10k():
    """PBMC 10k as AnnData with raw counts in .X (gene symbols as var_names)."""
    path = _download(PBMC10K_URL, DATA_DIR / "pbmc_10k_v3_filtered_feature_bc_matrix.h5")
    with warnings.catch_warnings():  # duplicated gene symbols: made unique on the next line
        warnings.filterwarnings("ignore", message="Variable names are not unique")
        adata = sc.read_10x_h5(path)
    adata.var_names_make_unique()
    return adata


if __name__ == "__main__":
    for name, load in [("PBMC 3k", load_pbmc3k), ("PBMC 10k", load_pbmc10k)]:
        adata = load()
        print(f"{name}: {adata.n_obs} cells x {adata.n_vars} genes")
    print(f"Data are in {DATA_DIR}")
