# Single-cell practical: mass cytometry data

MIRACLE Winter Academy 2026, single-cell practical.

- `slides/`: the introduction (CyTOF, FCS files, these data), as PowerPoint and PDF.
- `data/`: 13 FCS files from mass cytometry (CyTOF) of human B-cell development.

## The files

- The names are `sample_XX_<tissue>.fcs`, where the tissue is `BM` (bone marrow), `PB` (peripheral blood) or `BC`
  (buffy coat). There are 7 BM, 3 PB and 3 BC files with 6 000 to 178 000 cells each. The numbers are random.
  Nothing else about the samples is given.
- Most samples were enriched for B cells before staining (RosetteSep, which removes the other cells). Some were not.
- Values are raw ion counts (dual counts). Nothing has been transformed or normalised.
- Every file has the same 64 channels in the same order. `$PnR` is 16384 for every channel, above every value. A few
  saturated values sit at exactly 12000.
- Cells are in random order, so the `Time` channel is unusable. Each file keeps a random 90 to 100 % of its cells.
- The samples were measured on two instruments (Helios, CyTOF XT). DNA and cisplatin levels differ between files,
  so gate each file on its own.

## The channels

The marker name is in `$PnS` (the label, e.g. `148Nd_CD34`); the metal is in `$PnN` (e.g. `Nd148Di`). `i_` in a
label means an intracellular stain.

- B-cell development: CD34, TdT, CD10, CD19, PAX5, CD79a, CD20, CD22, CD24, CD38, CD27.
- Immunoglobulins and more: IgM (surface `144Nd_IgM`, intracellular `172Yb_i_IgM`), IgD, kappa, lambda, CD9, CD25,
  CD44, CD73, CXCR4, CXCR5, HLA-DR.
- Cell state: Ki-67, BCL-2, cleaved PARP, caspase-3, caspase-7. `165Ho_Biotin` is Annexin V (biotinylated, detected
  with an anti-biotin metal antibody), which marks early apoptosis.
- Caspase-3 and CD73 are named by mass only: `Mass142Di`, `Mass176Di`.
- Barcodes: the samples were barcoded with metal-tagged anti-CD45 and anti-HLA-I antibodies and separated before
  export. These channels mark the sample, not the cell type:
  - CD45: 89Y, 110Cd, 113In.
  - HLA-I: 106Cd, 116Cd, 175Lu.
  - 106Cd, 113In and 175Lu carry no marker label in the files.
- Quality control: DNA (`191Ir_DNA1`, `193Ir_DNA2`), viability (`198Pt_Cisplatin`, high in dead cells),
  `Event_length` (doublets), beads (`140Ce_Beads`, almost none left). `Center`, `Offset` and `Residual` are
  instrument parameters of the ion cloud.
- No usable signal: CD135 (156Gd). CD127 (149Sm) is only weak.
- Other unlabelled channels are empty or background: 138Ba and 208Pb (common contaminants), 194Pt and 195Pt
  (platinum isotopes, i.e. cisplatin), 102Pd, 103Rh, 104Pd, 105Pd, 115In, 131Xe, 190BCKG and others.

## Reading the files

R (flowCore):

```r
library(flowCore)
ff <- read.FCS("data/sample_01_BC.fcs", transformation = FALSE, truncate_max_range = FALSE)
x  <- exprs(ff)                   # cells x channels, raw counts
ch <- pData(parameters(ff))       # name = $PnN (metal), desc = $PnS (marker)
colnames(x) <- ch$desc
```

Python: FlowKit, readfcs or FlowIO.
