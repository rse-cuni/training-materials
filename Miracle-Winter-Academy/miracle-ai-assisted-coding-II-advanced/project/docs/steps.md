# Steps and parameters

The same information is available from the command line: `python -m scpipe describe <step>`.

## Readers

| Format | Input |
|---|---|
| `10x_mtx` | 10x Genomics folder with `matrix.mtx(.gz)`, `genes.tsv`/`features.tsv(.gz)`, `barcodes.tsv(.gz)` |
| `h5ad` | AnnData file (`.h5ad`) with raw counts in `.X` |

## `qc`

Per-cell QC metrics; nothing is removed. Adds `total_counts`, `n_genes_by_counts`,
`pct_counts_mt`, `pct_counts_ribo` to `obs` and `mt`, `ribo` to `var`.

| Parameter | Default | Meaning |
|---|---|---|
| `mito_prefix` | `"MT-"` | gene-name prefix of mitochondrial genes (`"mt-"` for mouse) |
| `ribo_prefixes` | `["RPS", "RPL"]` | gene-name prefixes of ribosomal protein genes |

## `filter`

Removes cells outside fixed QC thresholds, then genes seen in too few cells.

| Parameter | Default | Meaning |
|---|---|---|
| `min_genes` | `200` | minimum detected genes per cell |
| `max_genes` | `2500` | maximum detected genes per cell (doublets) |
| `max_pct_mt` | `5.0` | maximum percentage of mitochondrial counts |
| `min_cells` | `3` | minimum cells a gene must be detected in |

## `normalize`

| Parameter | Default | Meaning |
|---|---|---|
| `target_sum` | `1e4` | counts per cell after normalisation |
| `log1p` | `true` | apply `log(1 + x)` |

## `hvg`

| Parameter | Default | Meaning |
|---|---|---|
| `n_top_genes` | `2000` | number of highly variable genes |
| `flavor` | `"seurat"` | `"seurat"` or `"cell_ranger"` |

## `reduce`

| Parameter | Default | Meaning |
|---|---|---|
| `n_comps` | `50` | principal components computed |
| `n_pcs` | `10` | components used for the neighbour graph |
| `n_neighbors` | `15` | neighbours per cell |
| `umap` | `true` | compute a UMAP embedding |

## `cluster`

| Parameter | Default | Meaning |
|---|---|---|
| `resolution` | `0.5` | Leiden resolution: higher gives more clusters |
| `key` | `"leiden"` | `obs` column for the labels |

## `markers`

| Parameter | Default | Meaning |
|---|---|---|
| `groupby` | `"leiden"` | `obs` column with the groups |
| `method` | `"wilcoxon"` | `"wilcoxon"`, `"t-test"` or `"logreg"` |
| `n_genes` | `5` | top genes per group in the report |
