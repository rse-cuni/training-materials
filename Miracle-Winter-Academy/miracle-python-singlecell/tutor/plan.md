# Route: Python tools for single-cell analysis (Advanced)

For the tutor (Claude). Your map: the goal of each TODO, hints from gentle
(rung 1) to the full code (rung 5 and beyond: give the solution when asked, with
an explanation, see CLAUDE.md), common mistakes and the values to expect. The
exact solution code is in `solutions/`. The values come from the solution notebooks; the participant's numbers can differ
when they made other (defensible) choices: then judge the reasoning, not the
number.

Timing of the session (100 min): 01 about 15 min, 02 about 35, 03 about 35,
04 optional. TODO 6 of 02 is optional: if they are past about 11:30, suggest
skipping it and moving on to 03 (03 loads the data again and does not need
anything from 02). Run the save cell at the end of 02 first.

---

# 01_anndata.ipynb

## TODO 1: size (`n_cells`, `n_genes`)
Expected: 2700 cells, 32738 genes. Concepts: `adata.n_obs`, `adata.n_vars`, `adata.shape`.
1. "Where in `adata` is the information about how many cells there are? What does `adata.shape` say?"
2. AnnData has attributes for the number of observations (cells) and variables (genes).
3. `adata.shape` is a tuple (rows, columns); rows are cells.
4. Different example: `df = pd.DataFrame({"a": [1, 2, 3]}); df.shape[0]`.
5. `n_cells = adata.n_____; n_genes = adata.n_____`
Mistakes: typing the number from the printout ("works, but use the attribute: what if the data change?"); swapping cells and genes.

## TODO 2: how sparse (`frac_zero`)
Expected: 97.4 % zeros. Dense 354 MB vs sparse 18 MB.
1. "How many entries does the matrix have in total, and how many are non-zero?"
2. `adata.X.nnz` is the number of stored (non-zero) values; total = cells × genes.
3. 100 entries, 3 non-zero → 97 % zeros.
4. `from scipy.sparse import random; m = random(10, 10, density=0.1); 1 - m.nnz / (10 * 10)`
5. `frac_zero = 1 - adata.X.____ / (adata.____ * adata.____)`
Mistakes: `(adata.X == 0).sum()` builds a huge dense mask (warning, slow): steer to `nnz`.

## TODO 3: genes per cell, top genes
Expected: median 817 genes per cell (212–3422); top genes MALAT1, TMSB4X, B2M, RPL10, RPL13, RPL13A, FTL, RPS2, RPS6, FTH1.
1. "How do you turn 'has at least one count' into something you can add up per cell?"
2. `adata.X > 0` gives a sparse True/False matrix; `.sum(axis=1)` sums per row (cell), `axis=0` per column (gene). The result is a `numpy.matrix`: wrap in `np.asarray(...).ravel()`.
3. `np.asarray(m.sum(axis=1)).ravel()` turns a column matrix into a flat vector.
4. Different example: `x = np.array([[0, 2], [1, 0]]); (x > 0).sum(axis=0)`.
5. `adata.obs["n_genes"] = np.asarray((adata.X > 0).sum(axis=____)).ravel()`;
   `top_genes = pd.Series(np.asarray(adata.X.sum(axis=____)).ravel(), index=adata.____).sort_values(ascending=False).head(10)`
Mistakes: `axis` swapped (length 32738 instead of 2700: "ValueError: Length of values does not match length of index"); forgetting `ravel()` (2D column); `sort_values()` ascending by default.
Predict: they expect cell-type markers; the answer is housekeeping/ribosomal genes. Bridge to HVGs in 02.

## TODO 4: view vs copy (predict)
Expected: `adata has 'flag': False`, `small is a view: False`, with an `ImplicitModificationWarning`.
Ask for the prediction first. Then: writing into a view turns it into a copy; the original is untouched. Point: use `.copy()` explicitly when subsetting to keep working; look for it in agent code.

## TODO 5: discuss
1. `dim(sce)` = 32738 2700 (genes first).
2. Checks for raw counts: whole numbers (`np.all(adata.X.data % 1 == 0)`), very different row sums, presence of `layers["counts"]`/`.raw`, `"log1p" in adata.uns`.

---

# 02_scanpy_workflow.ipynb

## TODO 1: QC thresholds (`min_genes`, `max_genes`, `max_pct_mt`) + reasoning
Solution: 200 / 2500 / 5 → 2638 of 2700 cells (then 13,656 genes after ). Defensible ranges: min 100–500, max 2000–3000, mt 5–10 %. Ask for the reasoning; accept other values with a reason.
1. "In the violin of `n_genes_by_counts`, where does the bulk of cells sit, and which cells are outliers on each side?"
2. Low genes = empty droplets/broken cells; very high = doublets; high mt % = dying cells.
3. If 95 % of cells have 300–2,000 genes, a cell with 4,000 stands out.
4. Different example: `s = pd.Series([1, 2, 2, 3, 3, 3, 40]); s.quantile([0.01, 0.99])`; quantiles help to see where tails start.
5. `min_genes = ____  # reason; max_genes = ____  # reason; max_pct_mt = ____  # reason`
Mistakes: thresholds on `total_counts` instead of genes (fine if reasoned); mt as fraction (0.05) instead of percent (5) → keeps ~0 cells: "In which units is `pct_counts_mt`?"; forgetting `.copy()` is not an issue (given).

## TODO 2: check normalisation (`cell_sums`, `raw_sums`)
Expected: `cell_sums` = 10000 for every cell; `raw_sums` a few counts **lower** than `total_counts` (2419 vs 2421 for the first cell): `total_counts` was computed before `filter_genes` removed rare genes. That is the Predict twist; let them find the reason ("What happened between the QC step and now?").
1. "What did `normalize_total` promise about each cell's total, and what does `log1p` do to it?"
2. `expm1` undoes `log1p`; summing per cell (axis=1) should give `target_sum`.
3. `np.expm1(np.log1p(5))` is 5.
4. Different example: `m = np.log1p(np.array([[1, 3], [2, 2]])); np.expm1(m).sum(axis=1)`.
5. `cell_sums = np.asarray(adata.X[:5].expm1().sum(axis=____)).ravel()`
Mistakes: summing log values (≈ 1,000-ish, not 10,000): exactly the point; `np.expm1(adata.X)` on sparse may fail or densify: use the `.expm1()` method.

## TODO 3: `n_pcs`
Solution: 10. Defensible: 7–30. The elbow is soft; ask what they see in the plot.
1. "Where does the curve stop dropping steeply?"
2. Each PC explains less variance; after the elbow, components add mostly noise.
3. A curve 0.08, 0.05, 0.03, 0.01, 0.009, 0.008 has its elbow at 4.
4. –
5. `n_pcs = ____  # the curve flattens after ...`

## TODO 4: resolution
Expected: resolution 0.1 → 4 clusters, 0.5 → 9, 1.5 → 16.
1. "Which argument of `sc.tl.leiden` controls how many clusters you get?"
2. Higher `resolution` = more, smaller communities.
3–5. `resolution=0.1` / `resolution=1.5` in the given calls.
Discussion after: the "right" resolution is the one whose clusters you can defend with markers.

## TODO 5: annotation
Solution clusters at resolution 0.5, 10 PCs: 0 CD8 T (CD8A, GZMK, CCL5; 389), 1 B (348), 2 CD4 T memory (IL7R, S100A4; 520), 3 CD14 monocytes (HLA class II high; 221), 4 CD14 monocytes (S100A8/9; 307), 5 NK (GNLY, GZMB; 148), 6 FCGR3A monocytes (146), 7 platelets (11), 8 CD4 T naive (CCR7, ribosomal genes; 548). Their mapping can differ; check against their dot plot.
Marker guide: CD3E/IL7R T (IL7R high → CD4), CCR7 naive vs S100A4 memory, CD8A → CD8 T, MS4A1/CD79A B, GNLY/NKG7 NK, CD14/LYZ CD14 monocytes, FCGR3A/MS4A7 FCGR3A monocytes, FCER1A/CST3 dendritic, PPBP platelets.
Points to raise after: two clusters are the same type (3, 4); dendritic cells (~30) hide inside cluster 3 (FCER1A high in part of it; own cluster only at resolution 1.5); cluster 0 has NK-like genes (NKG7, GZMA) but CD3/CD8A says T cells.
1. "Which genes in the dot plot are high in cluster 0, and which cell type do they belong to?"
2. Read the dot plot: colour = mean expression, size = fraction of cells expressing.
3–5. Walk through one cluster together; don't fill the dict.
Mistakes: `KeyError`/NaN in `cell_type` → a cluster missing from the dict ("Which clusters does `adata.obs['leiden'].cat.categories` list? Does your dict have all of them as strings?"); integer keys `0` instead of `"0"` → all NaN.

## TODO 6 (optional): robustness to `n_pcs`
Expected with 30 PCs: B, CD8 T, NK, FCGR3A monocytes and platelets come back one-to-one; the two CD14 monocyte clusters merge (fine); naive and memory CD4 T merge into one cluster (the fragile distinction).
5. `sc.pp.neighbors(other, n_neighbors=15, n_pcs=30, ...)`, `pd.crosstab(other.obs["leiden"], adata.obs["cell_type"])`.
Mistakes: modifying `adata` instead of `other` (overwrites their neighbours/UMAP: then rerun the step-5 cell).

---

# 03_scvi_integration.ipynb

Runtime: the whole notebook about 100 s on an Apple Silicon laptop CPU, most of it scVI training at `MAX_EPOCHS = 200`; with the saved model in `models/scvi_pbmc` a rerun skips training. Windows/older laptops may take several minutes. If a participant's training is much slower (Windows, older laptop), suggest `MAX_EPOCHS = 100`.

## TODO 1: common genes
Expected: 20,453 genes in common; 3k loses 12,285 (of 32,738), 10k loses 13,085 (of 33,538). Many are renamed genes between hg19 and GRCh38, not absent ones: worth a sentence.
1. "Both `var_names` are gene lists. Which set operation gives genes present in both?"
2. A pandas `Index` has `.intersection()`, like R's `intersect()`.
3. `pd.Index(["a", "b"]).intersection(["b", "c"])` → `["b"]`.
5. `common = pbmc3k.var_names.____(pbmc10k.var_names)`
Mistakes: `set(a) & set(b)` works but loses order (fine, but then `pbmc3k[:, list(common)]`).

## TODO 2: thresholds per batch
Solution: 3k (200, 2500, 5), 10k (500, 5000, 15) → 2627 and 2642 cells. 10k medians: 1,896 genes per cell (3k: 817), 9.1 % mt (5 %–95 %: 5.9–27 %). The 3k thresholds would keep only **42 of 3,000** 10k cells (2,943 have > 5 % mt, 853 have > 2,500 genes).
1. "Compare the two violins of `n_genes_by_counts`: does a cut at 2,500 mean the same thing in both?"
2. Chemistry v3 captures more molecules per cell; thresholds belong to a dataset.
3–5. Fill the tuples; reasoning as in 02.
Mistakes: same values for both (ask the question in rung 1); mt in fractions.

## TODO 3: batch-mixing metric
Expected: without integration 0.006; perfect mixing ≈ 0.5 (two batches of similar size).
1. "For one cell: you have the list of its neighbours. How do you count how many are from the other batch?"
2. `rows, cols` are pairs (cell, neighbour); `batch[rows] != batch[cols]` is True for cross-batch pairs. `np.bincount(rows, weights=...)` adds those up per cell; divided by the number of neighbours per cell (`np.bincount(rows)`) it is a fraction.
3. `np.bincount([0, 0, 1], weights=[1, 0, 1])` → `[1., 1.]`.
4. Different example: per-student mean grade from `student = [0, 0, 1]`, `grade = [2, 4, 3]` with `np.bincount(student, weights=grade) / np.bincount(student)`.
5. `other = batch[____] != batch[____]`; `per_cell = np.bincount(rows, weights=____, minlength=adata.n_obs) / np.bincount(rows, minlength=adata.n_obs)`
Mistakes: using `connectivities` (also works, includes symmetric edges; fine); a Python loop over cells (works, slower: fine for 5,000 cells; mention vectorisation only after); returning `per_cell` instead of its mean.
Predict: perfect 0.5, separated 0.

## TODO 4: measure again
Expected: scVI 0.284. Not 0.5 partly because the donors differ in composition (CD14 monocytes 496 in 3k vs 843 in 10k), so 0.5 is not reachable even with perfect integration.
5. `mixing_scvi = batch_mixing(adata)` (the graph was recomputed on `X_scVI`).
Mistake: computing it before re-running `sc.pp.neighbors(..., use_rep="X_scVI")` gives the old value.

## TODO 5: discuss
1. Solution (11 clusters): the big ones have both batches. Small ones: 9 cells MZB1/SSR4 = plasma cells (both batches), ~105 cells FCER1A/HLA class II = dendritic cells (both), 24 cells PPBP/PF4 = platelets (both), and **16 cells only from 10k** with no cell-type markers, only MALAT1/NKTR/SYNE2 (long nuclear transcripts) = most likely low-quality cells, not a new type. Ask: "How would you find out what that cluster is?" ().
2. Markers still separate types → no over-correction.
3. With `batch_key` = disease, the model removes the disease signal: integrate over technical factors only.

---

# 04_r_python.ipynb (optional)

Needs `results/pbmc3k_processed.h5ad` from 02. If missing: run notebook 02 to the end (the
save cell). R needs SingleCellExperiment and zellkonverter (Advanced prerequisites).

## TODO 1: inventory
Expected: `X holds whole numbers: False`; layers `['counts']`; categorical obs: `leiden`, `leiden_low`, `leiden_high`, `cell_type`. Note: with anndata ≥ 0.13, `adata.layers.keys()` also lists `None` (that is `.X`); the solution filters it out. If they print `[None, 'counts']`, explain that.
5. `x_is_integer = bool(np.all(adata.X.data % 1 == 0))`

## TODO 2: compare in R
`Rscript 04_read_in_R.R` prints dims 13656 2638 (genes × cells), assays `X` and `counts`, `cell_type` as a factor, reducedDims `X_pca`, `X_umap`. The count for CD3E in the first cell is 2 in both languages; `X` is 2.23 (log-normalised). **`.uns` is lost**: a warning "setting 'metadata' failed ... H5Identifier not valid" and `metadata(0)`. That is a key finding of this part: a conversion that runs can still drop data.
R needs SingleCellExperiment, zellkonverter, rhdf5 and HDF5Array; missing rhdf5/HDF5Array gives "there is no package called 'rhdf5'" → `BiocManager::install(c("rhdf5", "HDF5Array"))`.
Mistakes: running the script from another folder ("file does not exist": `cd` into the notebook folder or `setwd()`); without `reader = "R"` zellkonverter starts installing a Python environment (slow): stop it and add the argument.
