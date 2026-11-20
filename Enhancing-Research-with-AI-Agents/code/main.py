"""Entry point for the extreme heat day experiment.

    python main.py                      # full pipeline
    python main.py --stage prepare      # only data preparation
    python main.py --stage simulate     # bootstrap (needs prepared data)
    python main.py --stage analyse      # summaries and figures (needs simulations)

All outputs are written below ``output_dir`` from the configuration:

    processed/    prepared data and data quality report
    simulations/  one CSV per bootstrap batch
    summary/      tables of statistics
    figures/      PNG figures
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import pandas as pd
import yaml

import analysis
import climate_model
import data_processing
import simulation

logger = logging.getLogger("heat_days")


def load_config(path: str | Path) -> dict:
    """Read the YAML configuration and resolve paths relative to its location."""
    path = Path(path)
    with path.open(encoding="utf-8") as f:
        config = yaml.safe_load(f)

    required = ["data_file", "output_dir", "locations", "models", "periods",
                "heat_threshold_c", "season_months", "missing_data", "simulation", "analysis"]
    missing = [key for key in required if key not in config]
    if missing:
        raise ValueError(f"{path}: missing configuration keys {missing}")

    unset = [key for key in ("data_file", "locations", "models") if not config[key]]
    unset += [
        f"periods.{name}.{bound}"
        for name, period in config["periods"].items()
        for bound in ("start", "end")
        if not (period or {}).get(bound)
    ]
    if not config["analysis"].get("reference_model"):
        unset.append("analysis.reference_model")
    if unset:
        raise ValueError(f"{path}: set these values before running: {unset}")

    for period in (config["analysis"]["baseline_period"], config["analysis"]["future_period"]):
        if period not in config["periods"]:
            raise ValueError(f"Period '{period}' is not defined under 'periods'")
    if config["analysis"]["reference_model"] not in config["models"]:
        raise ValueError("analysis.reference_model must be one of 'models'")

    base_dir = path.parent
    config["data_file"] = str(base_dir / config["data_file"])
    config["output_dir"] = str(base_dir / config["output_dir"] / config.get("experiment_name", "default"))
    return config


def prepared_data_path(config: dict) -> Path:
    return Path(config["output_dir"]) / "processed" / "prepared_data.csv"


def run_prepare(config: dict) -> pd.DataFrame:
    raw = data_processing.load_temperature_csv(config["data_file"])
    periods = {name: (p["start"], p["end"]) for name, p in config["periods"].items()}
    prepared, quality = data_processing.prepare_dataset(
        raw,
        locations=config["locations"],
        models=config["models"],
        periods=periods,
        season_months=config["season_months"],
        max_gap_days=config["missing_data"]["max_gap_days"],
        min_valid_fraction=config["missing_data"]["min_valid_fraction"],
    )
    out = prepared_data_path(config)
    out.parent.mkdir(parents=True, exist_ok=True)
    prepared.drop(columns="year").to_csv(out, index=False, float_format="%.2f")
    quality.to_csv(out.parent / "data_quality.csv", index=False, float_format="%.3f")
    logger.info("Prepared %d rows -> %s", len(prepared), out)
    return prepared


def run_simulate(config: dict, prepared: pd.DataFrame) -> None:
    sim = config["simulation"]
    tasks = simulation.build_tasks(prepared, sim["n_iterations"], sim["batch_size"])
    logger.info("Running %d bootstrap tasks", len(tasks))
    simulation.run_tasks(
        tasks,
        prepared,
        threshold_c=config["heat_threshold_c"],
        block_length=sim["block_length_days"],
        base_seed=sim["seed"],
        output_dir=Path(config["output_dir"]) / "simulations",
    )


def run_analyse(config: dict, prepared: pd.DataFrame) -> None:
    out_dir = Path(config["output_dir"])
    summary_dir = out_dir / "summary"
    figure_dir = out_dir / "figures"
    summary_dir.mkdir(parents=True, exist_ok=True)
    figure_dir.mkdir(parents=True, exist_ok=True)

    threshold = config["heat_threshold_c"]
    cfg = config["analysis"]
    baseline, future = cfg["baseline_period"], cfg["future_period"]

    # Deterministic statistics computed directly from the data.
    annual = climate_model.annual_heat_day_counts(prepared, threshold)
    annual.to_csv(summary_dir / "annual_heat_days.csv", index=False)
    climate_model.heat_day_frequency(annual).to_csv(
        summary_dir / "heat_day_frequency.csv", index=False, float_format="%.3f"
    )
    climate_model.compare_periods(prepared, threshold, baseline, future).to_csv(
        summary_dir / "period_comparison.csv", index=False, float_format="%.3f"
    )
    climate_model.model_biases(prepared, cfg["reference_model"], baseline).to_csv(
        summary_dir / "model_bias.csv", index=False, float_format="%.3f"
    )

    # Bootstrap-based uncertainty.
    results = analysis.load_batch_results(out_dir / "simulations")
    level = cfg["confidence_level"]
    summary = pd.concat(
        [analysis.summarise_bootstrap(results, m, level) for m in ("heat_days_per_year", "mean_tmax", "p95_tmax")],
        ignore_index=True,
    )
    summary.to_csv(summary_dir / "bootstrap_summary.csv", index=False, float_format="%.3f")

    deltas, change = analysis.change_signal(results, baseline, future, confidence_level=level)
    change.to_csv(summary_dir / "change_signal.csv", index=False, float_format="%.3f")
    ensemble = analysis.ensemble_summary(change)
    ensemble.to_csv(summary_dir / "ensemble_summary.csv", index=False, float_format="%.3f")

    for location in config["locations"]:
        analysis.plot_heat_day_frequency(summary, location, threshold, figure_dir / f"heat_days_{location}.png")
        analysis.plot_change_distributions(deltas, location, figure_dir / f"change_{location}.png")
        analysis.plot_tmax_distributions(prepared, location, threshold, figure_dir / f"tmax_{location}.png")

    logger.info("Ensemble change in heat days per year:\n%s", ensemble.to_string(index=False))
    logger.info("Results written to %s", out_dir)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extreme heat day frequency experiment.")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--stage", choices=["all", "prepare", "simulate", "analyse"], default="all")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    config = load_config(args.config)

    if args.stage in ("all", "prepare"):
        prepared = run_prepare(config)
    else:
        path = prepared_data_path(config)
        if not path.exists():
            raise SystemExit(f"{path} not found - run with --stage prepare first")
        prepared = pd.read_csv(path, parse_dates=["date"])

    if args.stage in ("all", "simulate"):
        run_simulate(config, prepared)
    if args.stage in ("all", "analyse"):
        run_analyse(config, prepared)


if __name__ == "__main__":
    main()
