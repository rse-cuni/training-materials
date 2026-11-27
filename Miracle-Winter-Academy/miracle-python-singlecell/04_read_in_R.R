# Part 4 (optional): read the AnnData file from Part 2 into R.
# Run from this folder:  Rscript 04_read_in_R.R   (or line by line in Positron)
# Needs the Bioconductor packages SingleCellExperiment, zellkonverter, rhdf5 and HDF5Array.

suppressPackageStartupMessages({
  library(SingleCellExperiment)
  library(zellkonverter)
})

# reader = "R" reads the file directly in R. Without it, zellkonverter first
# installs its own Python environment (slow, several GB).
# Read the warnings it prints: does everything arrive?
sce <- readH5AD("results/pbmc3k_processed.h5ad", reader = "R")
sce
metadata(sce)  # what happened to adata.uns?

# Genes x cells: the transpose of adata.shape in Python.
dim(sce)

# The matrices: which one holds counts, which one log-normalised values?
assayNames(sce)
genes <- c("CD3E", "MS4A1", "LYZ")
assay(sce, "counts")[genes, 1:3]
assay(sce, "X")[genes, 1:3]

# Per-cell information: categorical columns arrive as factors.
head(colData(sce))
class(sce$cell_type)
table(sce$cell_type)

# Embeddings from Python.
reducedDimNames(sce)
head(reducedDim(sce, "X_umap"))

# The same cell and gene as in the notebook (TODO 2): change them to your pair.
gene <- "CD3E"
cell <- colnames(sce)[1]
c(cell = cell, counts = assay(sce, "counts")[gene, cell], X = assay(sce, "X")[gene, cell])
