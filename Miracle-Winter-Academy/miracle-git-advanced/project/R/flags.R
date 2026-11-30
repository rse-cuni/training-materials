# Clinical flags for complete blood counts.
# Units: hgb in g/L; wbc, lymph and plt in 10^9/L; neut_pct in %.

# Absolute neutrophil count (10^9/L).
anc <- function(wbc, neut_pct) {
  wbc * neut_pct / 100
}

# Anaemia: haemoglobin below 120 g/L in women and below 130 g/L in men (WHO).
flag_anaemia <- function(hgb, sex) {
  stopifnot(all(sex %in% c("F", "M")))
  threshold <- ifelse(sex == "F", 120, 130)
  hgb < threshold
}

# Neutropenia: absolute neutrophil count below 1.5 x 10^9/L.
flag_neutropenia <- function(anc) {
  anc < 1.5
}
