"""Core scientific calculations for the extreme heat day study.

Definitions used throughout the project:

* **Heat day** - a day whose maximum 2 m air temperature is *strictly above*
  the threshold (default 30 °C). Note that some national definitions use
  ">=" instead; with data rounded to 0.1 °C this changes the counts.
* **Heat day frequency** - mean number of heat days per year within the
  analysed season, averaged over all complete years of a period.

Missing days (NaN) are never counted as heat days and are excluded from
distribution statistics. Functions in this module work on plain NumPy arrays
or on the prepared table from :mod:`data_processing`; they do not read files.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

DEFAULT_QUANTILES = (0.5, 0.9, 0.95, 0.99)
GROUP_KEYS = ["location", "model", "scenario", "period"]


def is_heat_day(tmax: np.ndarray, threshold_c: float) -> np.ndarray:
    """Boolean mask of heat days; NaN values are never heat days."""
    tmax = np.asarray(tmax, dtype=float)
    with np.errstate(invalid="ignore"):
        return tmax > threshold_c


def count_heat_days(tmax: np.ndarray, threshold_c: float) -> int:
    """Number of days with maximum temperature above the threshold."""
    return int(is_heat_day(tmax, threshold_c).sum())


def exceedance_probability(tmax: np.ndarray, threshold_c: float) -> float:
    """Fraction of valid (non-NaN) days above the threshold."""
    tmax = np.asarray(tmax, dtype=float)
    n_valid = int(np.isfinite(tmax).sum())
    if n_valid == 0:
        return float("nan")
    return count_heat_days(tmax, threshold_c) / n_valid


def annual_heat_day_counts(df: pd.DataFrame, threshold_c: float) -> pd.DataFrame:
    """Heat days per year for each location, model, scenario and period.

    Expects the prepared table (columns ``date``, ``temperature_2m_max`` and
    the group keys). ``valid_days`` is reported so that years with remaining
    gaps can be identified.
    """
    data = df.assign(
        year=df["date"].dt.year,
        heat_day=is_heat_day(df["temperature_2m_max"].to_numpy(), threshold_c),
        valid=df["temperature_2m_max"].notna(),
    )
    counts = (
        data.groupby([*GROUP_KEYS, "year"], observed=True)
        .agg(heat_days=("heat_day", "sum"), valid_days=("valid", "sum"))
        .reset_index()
    )
    counts["heat_days"] = counts["heat_days"].astype(int)
    return counts


def heat_day_frequency(annual_counts: pd.DataFrame) -> pd.DataFrame:
    """Mean and inter-annual standard deviation of heat days per year."""
    return (
        annual_counts.groupby(GROUP_KEYS, observed=True)["heat_days"]
        .agg(heat_days_per_year="mean", interannual_std="std", n_years="count")
        .reset_index()
    )


def ks_statistic(sample_a: np.ndarray, sample_b: np.ndarray) -> float:
    """Two-sample Kolmogorov-Smirnov statistic (max distance between ECDFs).

    NaN values are ignored. Daily temperatures are autocorrelated, so the
    statistic is used as a descriptive distance, not for a p-value.
    """
    a = np.sort(np.asarray(sample_a, dtype=float)[np.isfinite(sample_a)])
    b = np.sort(np.asarray(sample_b, dtype=float)[np.isfinite(sample_b)])
    if a.size == 0 or b.size == 0:
        return float("nan")
    grid = np.concatenate([a, b])
    cdf_a = np.searchsorted(a, grid, side="right") / a.size
    cdf_b = np.searchsorted(b, grid, side="right") / b.size
    return float(np.max(np.abs(cdf_a - cdf_b)))


def compare_distributions(
    baseline: np.ndarray,
    future: np.ndarray,
    quantiles: tuple[float, ...] = DEFAULT_QUANTILES,
) -> dict[str, float]:
    """Compare two samples of daily maximum temperature.

    Returns the shift in mean, the ratio of standard deviations, the shift of
    selected quantiles and the KS distance. A larger shift in the upper
    quantiles than in the mean indicates a widening warm tail, which raises
    heat day frequency more than a uniform warming would.
    """
    baseline = np.asarray(baseline, dtype=float)
    future = np.asarray(future, dtype=float)
    baseline = baseline[np.isfinite(baseline)]
    future = future[np.isfinite(future)]
    if baseline.size < 2 or future.size < 2:
        raise ValueError("Need at least two valid values in each sample")

    result = {
        "mean_shift_c": float(future.mean() - baseline.mean()),
        "std_ratio": float(future.std(ddof=1) / baseline.std(ddof=1)),
        "ks_distance": ks_statistic(baseline, future),
    }
    q_base = np.quantile(baseline, quantiles)
    q_future = np.quantile(future, quantiles)
    for q, qb, qf in zip(quantiles, q_base, q_future):
        result[f"q{round(q * 100)}_shift_c"] = float(qf - qb)
    return result


def model_bias(model_tmax: np.ndarray, reference_tmax: np.ndarray) -> dict[str, float]:
    """Bias of a model against observations over the same (baseline) period.

    Climate models are not day-to-day synchronised with the weather, so the
    bias is computed from distributions (mean and 95th percentile), not from
    paired days.
    """
    model_tmax = np.asarray(model_tmax, dtype=float)
    reference_tmax = np.asarray(reference_tmax, dtype=float)
    model_tmax = model_tmax[np.isfinite(model_tmax)]
    reference_tmax = reference_tmax[np.isfinite(reference_tmax)]
    return {
        "mean_bias_c": float(model_tmax.mean() - reference_tmax.mean()),
        "q95_bias_c": float(np.quantile(model_tmax, 0.95) - np.quantile(reference_tmax, 0.95)),
    }


def compare_periods(
    df: pd.DataFrame,
    threshold_c: float,
    baseline_period: str,
    future_period: str,
    quantiles: tuple[float, ...] = DEFAULT_QUANTILES,
) -> pd.DataFrame:
    """Deterministic baseline-vs-future comparison for every location and model.

    Models without data in both periods (e.g. observations) are skipped.
    """
    rows = []
    for (location, model), group in df.groupby(["location", "model"], observed=True):
        base = group.loc[group["period"] == baseline_period, "temperature_2m_max"].to_numpy()
        fut = group.loc[group["period"] == future_period, "temperature_2m_max"].to_numpy()
        if base.size == 0 or fut.size == 0:
            continue

        n_years_base = group.loc[group["period"] == baseline_period, "date"].dt.year.nunique()
        n_years_fut = group.loc[group["period"] == future_period, "date"].dt.year.nunique()
        freq_base = count_heat_days(base, threshold_c) / n_years_base
        freq_fut = count_heat_days(fut, threshold_c) / n_years_fut

        rows.append(
            {
                "location": location,
                "model": model,
                "heat_days_baseline": freq_base,
                "heat_days_future": freq_fut,
                "heat_days_change": freq_fut - freq_base,
                **compare_distributions(base, fut, quantiles),
            }
        )
    return pd.DataFrame(rows)


def model_biases(df: pd.DataFrame, reference_model: str, baseline_period: str) -> pd.DataFrame:
    """Bias of every model relative to the reference over the baseline period."""
    base = df[df["period"] == baseline_period]
    rows = []
    for location, loc_data in base.groupby("location", observed=True):
        reference = loc_data.loc[loc_data["model"] == reference_model, "temperature_2m_max"]
        if reference.empty:
            continue
        for model, model_data in loc_data.groupby("model", observed=True):
            if model == reference_model:
                continue
            rows.append(
                {
                    "location": location,
                    "model": model,
                    **model_bias(model_data["temperature_2m_max"].to_numpy(), reference.to_numpy()),
                }
            )
    return pd.DataFrame(rows)
