# Writes results/report.csv: one row per patient.
# Run from the project folder:  Rscript scripts/report.R
for (f in list.files("R", full.names = TRUE)) source(f)

cbc <- read.csv("data/cbc_samples.csv")
report <- summarise_patients(cbc)

dir.create("results", showWarnings = FALSE)
write.csv(report, "results/report.csv", row.names = FALSE)
cat("report:", nrow(report), "patients,",
    sum(report$anaemic_visits > 0), "with anaemia,",
    sum(report$neutropenic_visits > 0), "with neutropenia\n")
