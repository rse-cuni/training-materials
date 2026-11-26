"""Summarise blood counts (CBC) per patient and flag anaemia.

Task given to the agent:
    "Flag patients with anaemia (haemoglobin below 12)."

Reads data/cbc_samples.csv (synthetic data) and writes one row per patient to
results/summary.csv, with a column `anaemia` that is True when the patient's
lowest haemoglobin is below the threshold.
"""

from pathlib import Path

import pandas as pd

INPUT_FILE = Path("data/cbc_samples.csv")
OUTPUT_FILE = Path("results/summary.csv")
ANAEMIA_THRESHOLD = 12  # haemoglobin below 12, as requested


def summarise_per_patient(samples):
    """Return one row per patient with the visit count, mean blood counts and anaemia flag."""
    summary = samples.groupby("patient_id").agg(
        visits=("date", "count"),
        mean_wbc=("wbc", "mean"),
        mean_hgb=("hgb", "mean"),
        min_hgb=("hgb", "min"),
        mean_plt=("plt", "mean"),
    )
    summary["anaemia"] = summary["min_hgb"] < ANAEMIA_THRESHOLD
    return summary.round(1)


def main():
    samples = pd.read_csv(INPUT_FILE)
    print(f"Read {len(samples)} samples from {samples['patient_id'].nunique()} patients.")

    summary = summarise_per_patient(samples)
    print(f"{summary['anaemia'].sum()} of {len(summary)} patients flagged with anaemia.")

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    summary.to_csv(OUTPUT_FILE)
    print(f"Wrote {len(summary)} rows to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
