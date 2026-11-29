# Open issues

Copied from the issue tracker. Pick one, make a branch, follow [CONTRIBUTING.md](CONTRIBUTING.md).

---

## #12 `mito_prefix = "mt-"` has no effect: mouse data get 0 % mitochondrial counts

**Type:** bug · **Reported by:** Jana K. (mouse liver project) · **Since:** 0.4.0?

I set `mito_prefix = "mt-"` in the `qc` step for our mouse data, as the docs say. The
report says "0 mitochondrial … genes found", `pct_counts_mt` is 0 for every cell, and the
filter step therefore never removes a dying cell. Our genes are definitely called `mt-Co1`,
`mt-Nd1`, … I think this worked in 0.3.0, but I am not sure.

The log even says `no mitochondrial genes found with prefix 'mt-'`.

---

## #15 Adaptive QC thresholds (MAD) instead of fixed numbers

**Type:** feature · **Requested by:** Tomáš P. · **Priority:** high

Fixed thresholds (`max_genes = 2500`, `max_pct_mt = 5`) depend on the chemistry and the
tissue: what fits PBMC 3k (10x v1) throws away good cells in a v3 dataset. The current best
practice (Germain et al. 2020; *Single-cell best practices*, chapter "Quality control") is to
call a cell an outlier when a QC metric is more than *k* median absolute deviations (MADs)
from the median:

- `log1p(total_counts)`: too low **or** too high;
- `log1p(n_genes_by_counts)`: too low **or** too high;
- `pct_counts_mt`: too high only.

Proposal: the `filter` step gets `method = "fixed"` (today's behaviour, the default) or
`"mad"`, and `nmads` (default 5). With `"mad"`, mark outliers in `obs["qc_outlier"]`, remove
them, and report the thresholds that were actually used (in the report and the manifest),
so a reader can see what "5 MADs" meant for this dataset. `min_cells` for genes applies in
both methods.

---

## #18 Read count tables (CSV/TSV) as published on GEO

**Type:** feature · **Requested by:** Sára V.

Many GEO datasets come as one text table: **genes in rows, cells in columns**, gene symbols in
the first column, cell barcodes in the header, optionally gzipped (`.csv.gz`, `.tsv.gz`,
`.txt.gz`). Please add a reader for these, so that `[input] path = "GSE…_counts.tsv.gz"`
just works.

---

## #21 Cell-cycle scores

**Type:** feature · **Requested by:** Luděk S.

Proliferating cells sometimes form their own cluster only because they are cycling. A step
`cell_cycle` that adds `S_score`, `G2M_score` and `phase` (with
`scanpy.tl.score_genes_cell_cycle`) would let us see that in the report: how many cells are
in each phase, per cluster if clusters exist. Use the standard gene lists of Tirosh et al.
2016 (the ones Seurat ships as `cc.genes`); they belong in a data file in the package, not in
the code.
