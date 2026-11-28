"""Reading CBC data."""

import pandas as pd

REQUIRED_COLUMNS = ["patient_id", "sex", "age", "date", "wbc", "neut_pct", "hgb", "plt", "lymph"]


def load_samples(path):
    """Read a CBC table (one row per sample) and check that all columns are there."""
    samples = pd.read_csv(path, parse_dates=["date"])
    missing = set(REQUIRED_COLUMNS) - set(samples.columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")
    return samples
