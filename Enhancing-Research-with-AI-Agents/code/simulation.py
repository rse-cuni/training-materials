"""Block bootstrap estimation of uncertainty in heat day frequency.

For each location, model and period the seasonal series of daily maximum
temperature is resampled with a moving-block bootstrap. Blocks of consecutive
days are drawn instead of single days, so that the persistence of heat waves
(several hot days in a row) is preserved in the resampled series. Each
bootstrap replicate yields a heat day frequency (days per year), the mean
seasonal Tmax and its 95th percentile.

Work is split into independent *tasks*: one task = one (location, model,
scenario, period) series and one batch of iterations. Each task derives its
own random stream from the base seed and the task identity, so tasks can run
in any order, in separate processes or on separate machines, and the
combined result is still reproducible.

Known simplification: the seasonal series of all years are concatenated
before resampling, so a block can span the end of one season and the start
of the next.

Run a single task from the command line (useful for parallel execution):

    python simulation.py --config config.yaml --list-tasks
    python simulation.py --config config.yaml --task-index 3
"""

from __future__ import annotations

import argparse
import logging
import math
import zlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from climate_model import count_heat_days

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SimulationTask:
    """One independent unit of bootstrap work."""

    location: str
    model: str
    scenario: str
    period: str
    batch_index: int
    n_iterations: int
    first_iteration: int

    @property
    def task_id(self) -> str:
        return f"{self.location}__{self.model}__{self.period}__batch{self.batch_index:04d}"


def _stable_int(text: str) -> int:
    """Platform- and session-independent integer for a string (unlike hash())."""
    return zlib.crc32(text.encode("utf-8"))


def task_rng(base_seed: int, task: SimulationTask) -> np.random.Generator:
    """Independent random generator for a task.

    The stream depends only on the base seed and the task identity (location,
    model, period, batch), not on execution order. Changing ``batch_size``
    changes the batch layout and therefore the individual draws.
    """
    seed_sequence = np.random.SeedSequence(
        entropy=base_seed,
        spawn_key=(
            _stable_int(task.location),
            _stable_int(task.model),
            _stable_int(task.period),
            task.batch_index,
        ),
    )
    return np.random.default_rng(seed_sequence)


def moving_block_indices(n_days: int, block_length: int, rng: np.random.Generator) -> np.ndarray:
    """Indices of one moving-block bootstrap sample of length ``n_days``.

    Block starts are drawn uniformly from all positions where a full block
    fits; blocks are concatenated and the result truncated to ``n_days``.
    """
    if block_length < 1:
        raise ValueError("block_length must be at least 1")
    if block_length > n_days:
        raise ValueError(f"block_length {block_length} longer than series ({n_days} days)")
    n_blocks = math.ceil(n_days / block_length)
    starts = rng.integers(0, n_days - block_length + 1, size=n_blocks)
    indices = (starts[:, None] + np.arange(block_length)[None, :]).ravel()
    return indices[:n_days]


def bootstrap_heat_day_frequency(
    tmax: np.ndarray,
    n_years: int,
    threshold_c: float,
    n_iterations: int,
    block_length: int,
    rng: np.random.Generator,
) -> pd.DataFrame:
    """Bootstrap distribution of heat day frequency for one seasonal series.

    ``tmax`` is the concatenated seasonal series (may contain NaN for
    unfilled gaps; these are never counted as heat days). Returns one row per
    iteration with ``heat_days_per_year``, ``mean_tmax`` and ``p95_tmax``.
    """
    tmax = np.asarray(tmax, dtype=float)
    if n_years < 1:
        raise ValueError("n_years must be at least 1")

    heat_days = np.empty(n_iterations)
    mean_tmax = np.empty(n_iterations)
    p95_tmax = np.empty(n_iterations)
    for i in range(n_iterations):
        sample = tmax[moving_block_indices(tmax.size, block_length, rng)]
        heat_days[i] = count_heat_days(sample, threshold_c) / n_years
        mean_tmax[i] = np.nanmean(sample)
        p95_tmax[i] = np.nanquantile(sample, 0.95)

    return pd.DataFrame(
        {
            "iteration": np.arange(n_iterations),
            "heat_days_per_year": heat_days,
            "mean_tmax": mean_tmax,
            "p95_tmax": p95_tmax,
        }
    )


def build_tasks(prepared: pd.DataFrame, n_iterations: int, batch_size: int) -> list[SimulationTask]:
    """Split the bootstrap of every series into batches of ``batch_size``."""
    if n_iterations < 1 or batch_size < 1:
        raise ValueError("n_iterations and batch_size must be positive")
    series = (
        prepared[["location", "model", "scenario", "period"]]
        .drop_duplicates()
        .sort_values(["location", "model", "period"])
    )
    n_batches = math.ceil(n_iterations / batch_size)
    tasks = []
    for row in series.itertuples(index=False):
        for batch in range(n_batches):
            first = batch * batch_size
            tasks.append(
                SimulationTask(
                    location=row.location,
                    model=row.model,
                    scenario=row.scenario,
                    period=row.period,
                    batch_index=batch,
                    n_iterations=min(batch_size, n_iterations - first),
                    first_iteration=first,
                )
            )
    return tasks


def run_task(
    task: SimulationTask,
    prepared: pd.DataFrame,
    threshold_c: float,
    block_length: int,
    base_seed: int,
) -> pd.DataFrame:
    """Run one bootstrap batch and return its results with task metadata."""
    series = prepared[
        (prepared["location"] == task.location)
        & (prepared["model"] == task.model)
        & (prepared["scenario"] == task.scenario)
        & (prepared["period"] == task.period)
    ].sort_values("date")
    if series.empty:
        raise ValueError(f"No data for task {task.task_id}")

    n_years = series["date"].dt.year.nunique()
    result = bootstrap_heat_day_frequency(
        series["temperature_2m_max"].to_numpy(),
        n_years=n_years,
        threshold_c=threshold_c,
        n_iterations=task.n_iterations,
        block_length=block_length,
        rng=task_rng(base_seed, task),
    )
    result["iteration"] += task.first_iteration
    result.insert(0, "location", task.location)
    result.insert(1, "model", task.model)
    result.insert(2, "scenario", task.scenario)
    result.insert(3, "period", task.period)
    result["batch_index"] = task.batch_index
    result["threshold_c"] = threshold_c
    result["block_length"] = block_length
    result["base_seed"] = base_seed
    return result


def batch_output_path(output_dir: Path, task: SimulationTask) -> Path:
    return Path(output_dir) / f"{task.task_id}.csv"


def run_tasks(
    tasks: list[SimulationTask],
    prepared: pd.DataFrame,
    threshold_c: float,
    block_length: int,
    base_seed: int,
    output_dir: Path,
    overwrite: bool = False,
) -> list[Path]:
    """Run tasks sequentially, saving each batch to its own CSV file.

    Existing batch files are skipped unless ``overwrite`` is set, so an
    interrupted run can be resumed.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, task in enumerate(tasks, start=1):
        path = batch_output_path(output_dir, task)
        if path.exists() and not overwrite:
            logger.info("[%d/%d] %s exists, skipping", i, len(tasks), path.name)
        else:
            result = run_task(task, prepared, threshold_c, block_length, base_seed)
            result.to_csv(path, index=False, float_format="%.4f")
            logger.info("[%d/%d] %s done", i, len(tasks), task.task_id)
        paths.append(path)
    return paths


def _cli() -> None:
    from main import load_config, prepared_data_path

    parser = argparse.ArgumentParser(description="Run bootstrap simulation tasks.")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--list-tasks", action="store_true", help="print task indices and exit")
    parser.add_argument("--task-index", type=int, help="run only this task")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    config = load_config(args.config)
    prepared_path = prepared_data_path(config)
    if not prepared_path.exists():
        raise SystemExit(f"{prepared_path} not found - run 'python main.py --stage prepare' first")
    prepared = pd.read_csv(prepared_path, parse_dates=["date"])

    sim = config["simulation"]
    tasks = build_tasks(prepared, sim["n_iterations"], sim["batch_size"])
    if args.list_tasks:
        for i, task in enumerate(tasks):
            print(f"{i}\t{task.task_id}\t{task.n_iterations}")
        return
    if args.task_index is not None:
        if not 0 <= args.task_index < len(tasks):
            raise SystemExit(f"--task-index must be in 0..{len(tasks) - 1}")
        tasks = [tasks[args.task_index]]

    run_tasks(
        tasks,
        prepared,
        threshold_c=config["heat_threshold_c"],
        block_length=sim["block_length_days"],
        base_seed=sim["seed"],
        output_dir=Path(config["output_dir"]) / "simulations",
        overwrite=args.overwrite,
    )


if __name__ == "__main__":
    _cli()
