"""Figures for the report. Matplotlib only, saved as PNG; nothing is shown on screen."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from anndata import AnnData  # noqa: E402

QC_COLUMNS = {"total_counts": "counts per cell", "n_genes_by_counts": "genes per cell",
              "pct_counts_mt": "% mitochondrial"}


def _save(fig: plt.Figure, path: Path) -> Path:
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


def qc_violin(adata: AnnData, path: Path) -> Path:
    fig, axes = plt.subplots(1, len(QC_COLUMNS), figsize=(9, 3))
    for ax, (column, label) in zip(axes, QC_COLUMNS.items()):
        ax.violinplot(adata.obs[column].to_numpy(), showmedians=True)
        ax.set_title(label)
        ax.set_xticks([])
    return _save(fig, path)


def variance_ratio(adata: AnnData, path: Path, n_pcs: int) -> Path:
    ratio = adata.uns["pca"]["variance_ratio"]
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.plot(np.arange(1, ratio.size + 1), ratio, marker="o", markersize=3)
    ax.axvline(n_pcs + 0.5, color="grey", linestyle="--", linewidth=1)
    ax.set_yscale("log")
    ax.set_xlabel("principal component")
    ax.set_ylabel("variance ratio")
    return _save(fig, path)


def umap_by(adata: AnnData, key: str, path: Path) -> Path:
    coords = adata.obsm["X_umap"]
    labels = adata.obs[key]
    fig, ax = plt.subplots(figsize=(5, 4.5))
    for i, group in enumerate(labels.cat.categories):
        mask = (labels == group).to_numpy()
        ax.scatter(coords[mask, 0], coords[mask, 1], s=4, color=plt.cm.tab20(i % 20), label=str(group))
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(f"UMAP: {key}")
    ax.legend(markerscale=3, fontsize=7, frameon=False, bbox_to_anchor=(1, 1), loc="upper left")
    return _save(fig, path)
