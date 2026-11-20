"""Aggregation of bootstrap results, summary statistics and figures.

Two sources of uncertainty are reported separately:

* sampling uncertainty within one model - the bootstrap confidence interval;
* structural uncertainty between models - the spread of the ensemble.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

GROUP_KEYS = ["location", "model", "scenario", "period"]
PERIOD_COLORS = {"baseline": "#4C72B0", "future": "#DD8452"}


def load_batch_results(simulation_dir: str | Path) -> pd.DataFrame:
    """Concatenate all batch CSV files and check that batches do not overlap."""
    paths = sorted(Path(simulation_dir).glob("*.csv"))
    if not paths:
        raise FileNotFoundError(f"No batch results in {simulation_dir}")
    results = pd.concat((pd.read_csv(p) for p in paths), ignore_index=True)

    duplicated = results.duplicated(subset=[*GROUP_KEYS, "iteration"])
    if duplicated.any():
        raise ValueError(
            f"{duplicated.sum()} duplicated iterations - batches from runs with "
            "different batch sizes were probably mixed in one directory"
        )
    if results[["threshold_c", "base_seed", "block_length"]].nunique().gt(1).any():
        raise ValueError("Batch files come from runs with different parameters")
    return results


def summarise_bootstrap(
    results: pd.DataFrame, metric: str = "heat_days_per_year", confidence_level: float = 0.95
) -> pd.DataFrame:
    """Mean, standard deviation and percentile confidence interval per series."""
    alpha = 1.0 - confidence_level
    grouped = results.groupby(GROUP_KEYS, observed=True)[metric]
    summary = grouped.agg(n_iterations="count", mean="mean", std="std").reset_index()
    summary["ci_low"] = grouped.quantile(alpha / 2).to_numpy()
    summary["ci_high"] = grouped.quantile(1 - alpha / 2).to_numpy()
    summary.insert(4, "metric", metric)
    return summary


def change_signal(
    results: pd.DataFrame,
    baseline_period: str,
    future_period: str,
    metric: str = "heat_days_per_year",
    confidence_level: float = 0.95,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Bootstrap distribution of the future-minus-baseline change per model.

    Baseline and future replicates are drawn independently, so pairing them by
    iteration number gives a valid sample of the difference. Only iterations
    present in both periods are used.

    Returns (per-iteration differences, summary table).
    """
    base = results[results["period"] == baseline_period]
    fut = results[results["period"] == future_period]
    merged = base.merge(
        fut, on=["location", "model", "iteration"], suffixes=("_baseline", "_future")
    )
    merged["change"] = merged[f"{metric}_future"] - merged[f"{metric}_baseline"]
    deltas = merged[["location", "model", "iteration", "change"]]

    alpha = 1.0 - confidence_level
    grouped = deltas.groupby(["location", "model"], observed=True)["change"]
    summary = grouped.agg(n_iterations="count", mean_change="mean", std_change="std").reset_index()
    summary["ci_low"] = grouped.quantile(alpha / 2).to_numpy()
    summary["ci_high"] = grouped.quantile(1 - alpha / 2).to_numpy()
    summary["prob_increase"] = grouped.apply(lambda x: float((x > 0).mean())).to_numpy()
    return deltas, summary


def ensemble_summary(change_summary: pd.DataFrame) -> pd.DataFrame:
    """Multi-model mean and spread of the projected change per location.

    ``model_agreement`` is the fraction of models whose bootstrap CI lies
    entirely above zero (a robust increase).
    """
    rows = []
    for location, group in change_summary.groupby("location"):
        rows.append(
            {
                "location": location,
                "n_models": len(group),
                "ensemble_mean_change": group["mean_change"].mean(),
                "model_min_change": group["mean_change"].min(),
                "model_max_change": group["mean_change"].max(),
                "inter_model_std": group["mean_change"].std(),
                "mean_bootstrap_std": group["std_change"].mean(),
                "model_agreement": float((group["ci_low"] > 0).mean()),
            }
        )
    return pd.DataFrame(rows)


def plot_heat_day_frequency(
    summary: pd.DataFrame, location: str, threshold_c: float, output_path: Path
) -> None:
    """Bar chart of heat days per year with bootstrap CIs, per model and period."""
    data = summary[(summary["location"] == location) & (summary["metric"] == "heat_days_per_year")]
    models = list(dict.fromkeys(data["model"]))
    periods = list(dict.fromkeys(data["period"]))
    width = 0.8 / len(periods)
    x = np.arange(len(models))

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for i, period in enumerate(periods):
        sub = data[data["period"] == period].set_index("model").reindex(models)
        err = np.vstack([sub["mean"] - sub["ci_low"], sub["ci_high"] - sub["mean"]])
        ax.bar(
            x + (i - (len(periods) - 1) / 2) * width,
            sub["mean"],
            width,
            yerr=err,
            capsize=3,
            label=period,
            color=PERIOD_COLORS.get(period),
        )
    ax.set_xticks(x, models, rotation=15)
    ax.set_ylabel(f"Days per year with Tmax > {threshold_c:g} °C")
    ax.set_title(f"Extreme heat day frequency - {location}")
    ax.legend(title="Period")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_change_distributions(deltas: pd.DataFrame, location: str, output_path: Path) -> None:
    """Histogram of the bootstrap change distribution for each model."""
    data = deltas[deltas["location"] == location]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for model, group in data.groupby("model"):
        ax.hist(group["change"], bins=40, alpha=0.5, label=model)
    ax.axvline(0, color="black", linewidth=1)
    ax.set_xlabel("Change in heat days per year (future - baseline)")
    ax.set_ylabel("Bootstrap replicates")
    ax.set_title(f"Projected change and its uncertainty - {location}")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_tmax_distributions(
    prepared: pd.DataFrame, location: str, threshold_c: float, output_path: Path
) -> None:
    """Seasonal Tmax histograms per model, baseline vs future, with the threshold."""
    data = prepared[prepared["location"] == location]
    models = list(dict.fromkeys(data["model"]))
    fig, axes = plt.subplots(1, len(models), figsize=(3.2 * len(models), 3.5), sharey=True)
    axes = np.atleast_1d(axes)
    bins = np.arange(np.floor(data["temperature_2m_max"].min()), data["temperature_2m_max"].max() + 1)
    for ax, model in zip(axes, models):
        for period, group in data[data["model"] == model].groupby("period"):
            ax.hist(
                group["temperature_2m_max"].dropna(),
                bins=bins,
                density=True,
                alpha=0.5,
                label=period,
                color=PERIOD_COLORS.get(period),
            )
        ax.axvline(threshold_c, color="red", linestyle="--", linewidth=1)
        ax.set_title(model, fontsize=9)
        ax.set_xlabel("Tmax (°C)")
    axes[0].set_ylabel("Density")
    axes[-1].legend()
    fig.suptitle(f"Seasonal daily maximum temperature - {location}")
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
