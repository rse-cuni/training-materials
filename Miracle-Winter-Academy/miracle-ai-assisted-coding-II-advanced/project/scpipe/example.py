"""Download the PBMC 3k example dataset (10x Genomics, public)."""

from __future__ import annotations

import shutil
import tarfile
import urllib.request
from pathlib import Path

PBMC3K_URL = "https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz"


def fetch_example(dest: Path) -> Path:
    """Download and unpack PBMC 3k into ``dest``; returns the 10x matrix folder."""
    matrix_dir = dest / "pbmc3k" / "filtered_gene_bc_matrices" / "hg19"
    if matrix_dir.exists():
        return matrix_dir
    archive = dest / "pbmc3k_filtered_gene_bc_matrices.tar.gz"
    dest.mkdir(parents=True, exist_ok=True)
    if not archive.exists():
        # 10x refuses Python's default user agent
        request = urllib.request.Request(PBMC3K_URL, headers={"User-Agent": "Mozilla/5.0 (scpipe)"})
        partial = archive.with_name(archive.name + ".part")
        with urllib.request.urlopen(request) as response, open(partial, "wb") as out:
            shutil.copyfileobj(response, out)
        partial.replace(archive)
    with tarfile.open(archive) as tar:
        tar.extractall(dest / "pbmc3k", filter="data")
    return matrix_dir
