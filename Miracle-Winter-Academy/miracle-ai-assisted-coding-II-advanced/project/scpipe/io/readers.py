"""Input readers. Every reader returns cells x genes with raw integer counts in ``.X``
and unique gene symbols as ``var_names``."""

from __future__ import annotations

import logging
from pathlib import Path

import anndata as ad
import scanpy as sc
from anndata import AnnData

from scpipe.registry import READERS, reader

log = logging.getLogger(__name__)


@reader("10x_mtx")
def read_10x_mtx(path: Path) -> AnnData:
    """10x Genomics Market Exchange folder (matrix.mtx, genes/features.tsv, barcodes.tsv)."""
    adata = sc.read_10x_mtx(path, var_names="gene_symbols")
    adata.var_names_make_unique()
    return adata


@reader("h5ad", suffixes=(".h5ad",))
def read_h5ad(path: Path) -> AnnData:
    """AnnData file; ``.X`` must hold raw counts."""
    adata = ad.read_h5ad(path)
    adata.var_names_make_unique()
    return adata


def guess_format(path: Path) -> str:
    """The reader format for a path: by suffix, or a 10x folder."""
    if path.is_dir():
        if any((path / name).exists() for name in ("matrix.mtx", "matrix.mtx.gz")):
            return "10x_mtx"
        raise ValueError(f"{path} is a folder but not a 10x matrix folder (no matrix.mtx)")
    name = path.name.lower()
    for fmt, entry in READERS.items():
        if any(name.endswith(suffix) for suffix in entry.suffixes):
            return fmt
    known = ", ".join(sorted(READERS))
    raise ValueError(f"cannot tell the format of {path.name}; set [input] format to one of: {known}")


def read_input(path: Path, fmt: str | None = None) -> AnnData:
    """Read the pipeline input with the reader for ``fmt`` (guessed if not given)."""
    if not path.exists():
        raise FileNotFoundError(f"input not found: {path}")
    fmt = fmt or guess_format(path)
    if fmt not in READERS:
        raise ValueError(f"unknown input format {fmt!r}; known: {', '.join(sorted(READERS))}")
    adata = READERS[fmt].func(path)
    log.info("read %s (%s): %d cells x %d genes", path, fmt, adata.n_obs, adata.n_vars)
    return adata
