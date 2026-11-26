"""Summarise blood counts (CBC) per patient and save the result as an Excel file.

Task given to the agent:
    "Save the summary as an Excel file for my supervisor."

Reads data/cbc_samples.csv (synthetic data) and writes one row per patient to
results/summary.xlsx.
"""

from pathlib import Path

import pandas as pd

INPUT_FILE = Path("data/cbc_samples.csv")
OUTPUT_FILE = Path("results/summary.xlsx")


def summarise_per_patient(samples):
    """Return one row per patient with the visit count and mean blood counts."""
    summary = samples.groupby("patient_id").agg(
        visits=("date", "count"),
        mean_wbc=("wbc", "mean"),
        mean_hgb=("hgb", "mean"),
        mean_plt=("plt", "mean"),
    )
    return summary.round(1)


def main():
    samples = pd.read_csv(INPUT_FILE)
    print(f"Read {len(samples)} samples from {samples['patient_id'].nunique()} patients.")

    summary = summarise_per_patient(samples)

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    summary.to_excel(OUTPUT_FILE)
    print(f"Wrote {len(summary)} rows to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
