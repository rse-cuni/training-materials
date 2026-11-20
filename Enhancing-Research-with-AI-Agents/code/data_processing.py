"""Loading, validation and preparation of daily temperature data.

The analysis works on a "long" table with one row per day, location and
climate model:

    date, location, model, scenario, temperature_2m_max, temperature_2m_min

Observations from the Open-Meteo Historical Weather API (ERA5 reanalysis)
are stored with ``model = "ERA5"`` and ``scenario = "historical"``.
Projections from the Open-Meteo Climate Change API keep the model
identifier used by the API (e.g. ``EC_Earth3P_HR``).

When several models are requested at once, Open-Meteo returns one column per
model (``temperature_2m_max_EC_Earth3P_HR``, ...). Such exports can be brought
into the long format with :func:`convert_open_meteo_daily`.

All temperatures are in degrees Celsius (the Open-Meteo default).
"""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

TEMPERATURE_COLUMNS = ["temperature_2m_max", "temperature_2m_min"]
SERIES_KEYS = ["location", "model", "scenario"]
REQUIRED_COLUMNS = ["date", *SERIES_KEYS, *TEMPERATURE_COLUMNS]

# Physically plausible bounds for 2 m air temperature (°C). Values outside
# this range are treated as data errors, not as extremes.
PLAUSIBLE_RANGE_C = (-60.0, 60.0)

# Tolerance for tmin > tmax caused by rounding in exported data (°C).
TMIN_TMAX_TOLERANCE_C = 0.1


def load_temperature_csv(path: str | Path) -> pd.DataFrame:
    """Load a long-format daily temperature CSV and validate it.

    Empty cells are read as missing values. Any other non-numeric value in a
    temperature column raises an error instead of being silently converted.
    """
    df = pd.read_csv(path, dtype={"location": str, "model": str, "scenario": str})
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"{path}: missing required columns {missing}")

    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")
    for col in TEMPERATURE_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="raise").astype(float)

    validate_temperature_data(df)
    logger.info("Loaded %d rows from %s", len(df), path)
    return df


def convert_open_meteo_daily(
    raw: pd.DataFrame,
    location: str,
    scenario: str,
    model: str | None = None,
) -> pd.DataFrame:
    """Convert an Open-Meteo daily table into the long project format.

    Handles both layouts returned by Open-Meteo:

    * single source: ``time, temperature_2m_max, temperature_2m_min``
      (Historical Weather API, or Climate API with one model) - ``model``
      must then be given explicitly, e.g. ``"ERA5"``;
    * multiple models: ``time, temperature_2m_max_<MODEL>, ...``.

    Unit suffixes from CSV exports (``temperature_2m_max (°C)``) are removed.
    """
    raw = raw.rename(columns=lambda c: str(c).split(" (")[0].strip())
    if "time" not in raw.columns:
        raise ValueError("Open-Meteo data must contain a 'time' column")

    columns_by_model: dict[str, dict[str, str]] = {}
    for col in raw.columns:
        for var in TEMPERATURE_COLUMNS:
            if col == var:
                if model is None:
                    raise ValueError(
                        f"Column '{col}' has no model suffix; pass model= explicitly"
                    )
                columns_by_model.setdefault(model, {})[var] = col
            elif col.startswith(var + "_"):
                columns_by_model.setdefault(col[len(var) + 1 :], {})[var] = col

    if not columns_by_model:
        raise ValueError("No temperature_2m_max/min columns found")

    frames = []
    for model_name, cols in columns_by_model.items():
        absent = [v for v in TEMPERATURE_COLUMNS if v not in cols]
        if absent:
            raise ValueError(f"Model {model_name}: missing variables {absent}")
        frames.append(
            pd.DataFrame(
                {
                    "date": pd.to_datetime(raw["time"]),
                    "location": location,
                    "model": model_name,
                    "scenario": scenario,
                    "temperature_2m_max": raw[cols["temperature_2m_max"]].astype(float),
                    "temperature_2m_min": raw[cols["temperature_2m_min"]].astype(float),
                }
            )
        )
    df = pd.concat(frames, ignore_index=True)
    validate_temperature_data(df)
    return df


def validate_temperature_data(df: pd.DataFrame) -> None:
    """Check structure and physical plausibility of a long-format table.

    Raises ``ValueError`` on the first violated rule. Missing values are
    allowed here; they are handled in :func:`fill_short_gaps`.
    """
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    if not pd.api.types.is_datetime64_any_dtype(df["date"]):
        raise ValueError("Column 'date' must be of datetime type")
    for col in TEMPERATURE_COLUMNS:
        if not pd.api.types.is_float_dtype(df[col]):
            raise ValueError(f"Column '{col}' must be float, got {df[col].dtype}")
    for col in SERIES_KEYS:
        if df[col].isna().any():
            raise ValueError(f"Column '{col}' contains empty values")

    duplicated = df.duplicated(subset=["date", *SERIES_KEYS])
    if duplicated.any():
        example = df.loc[duplicated, ["date", *SERIES_KEYS]].iloc[0].to_dict()
        raise ValueError(f"{duplicated.sum()} duplicated days, e.g. {example}")

    low, high = PLAUSIBLE_RANGE_C
    for col in TEMPERATURE_COLUMNS:
        values = df[col].dropna()
        bad = (values < low) | (values > high)
        if bad.any():
            raise ValueError(
                f"{bad.sum()} values of '{col}' outside plausible range {low}..{high} °C"
            )

    inverted = df["temperature_2m_min"] > df["temperature_2m_max"] + TMIN_TMAX_TOLERANCE_C
    if inverted.any():
        raise ValueError(f"{inverted.sum()} rows with temperature_2m_min > temperature_2m_max")


def _fill_nan_runs(values: pd.Series, max_gap_days: int) -> pd.Series:
    """Linearly interpolate runs of NaN no longer than ``max_gap_days``.

    Unlike ``Series.interpolate(limit=...)``, longer gaps are left entirely
    missing instead of being partially filled from their start.
    """
    is_nan = values.isna()
    run_id = (is_nan != is_nan.shift()).cumsum()
    run_length = is_nan.groupby(run_id).transform("sum")
    interpolated = values.interpolate(method="linear", limit_area="inside")
    fill_mask = is_nan & (run_length <= max_gap_days)
    return values.where(~fill_mask, interpolated)


def fill_short_gaps(df: pd.DataFrame, max_gap_days: int) -> pd.DataFrame:
    """Complete the daily calendar of each series and fill short gaps.

    Days absent from the file are inserted as missing values first, so that
    "row missing" and "value missing" are treated the same way. Gaps of up to
    ``max_gap_days`` consecutive days are linearly interpolated; longer gaps
    remain NaN and are dealt with in :func:`drop_incomplete_years`.
    """
    filled = []
    for keys, series in df.groupby(SERIES_KEYS, sort=False):
        series = series.set_index("date").sort_index()
        full_range = pd.date_range(series.index.min(), series.index.max(), freq="D")
        n_inserted = len(full_range) - len(series)
        series = series.reindex(full_range)
        series.index.name = "date"
        for key, value in zip(SERIES_KEYS, keys):
            series[key] = value

        n_missing_before = int(series["temperature_2m_max"].isna().sum())
        for col in TEMPERATURE_COLUMNS:
            series[col] = _fill_nan_runs(series[col], max_gap_days)
        n_missing_after = int(series["temperature_2m_max"].isna().sum())

        if n_missing_before:
            logger.info(
                "%s: %d missing days (%d absent rows), %d filled, %d left missing",
                "/".join(keys), n_missing_before, n_inserted,
                n_missing_before - n_missing_after, n_missing_after,
            )
        filled.append(series.reset_index())
    return pd.concat(filled, ignore_index=True)


def assign_periods(df: pd.DataFrame, periods: dict[str, tuple[str, str]]) -> pd.DataFrame:
    """Label rows with the analysis period they fall in and drop the rest.

    ``periods`` maps a period name to an inclusive ``(start, end)`` date pair.
    Overlapping periods are rejected because a day must belong to one period.
    """
    bounds = {name: (pd.Timestamp(s), pd.Timestamp(e)) for name, (s, e) in periods.items()}
    ordered = sorted(bounds.items(), key=lambda item: item[1][0])
    for (name_a, (_, end_a)), (name_b, (start_b, _)) in zip(ordered, ordered[1:]):
        if start_b <= end_a:
            raise ValueError(f"Periods '{name_a}' and '{name_b}' overlap")

    period = pd.Series(pd.NA, index=df.index, dtype="string")
    for name, (start, end) in bounds.items():
        period[(df["date"] >= start) & (df["date"] <= end)] = name

    out = df.assign(period=period)
    return out[out["period"].notna()].copy()


def select_season(df: pd.DataFrame, months: list[int]) -> pd.DataFrame:
    """Keep only days in the given calendar months (e.g. May-September)."""
    return df[df["date"].dt.month.isin(months)].copy()


def drop_incomplete_years(
    df: pd.DataFrame, months: list[int], min_valid_fraction: float
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Remove series-years with too few valid daily maxima in the season.

    The expected number of days is taken from the calendar, so years that are
    only partially present in the file are also detected.

    Returns the filtered table and a quality report with one row per
    series-year, including the ones that were removed.
    """
    df = df.assign(year=df["date"].dt.year)
    report = (
        df.groupby([*SERIES_KEYS, "period", "year"], observed=True)["temperature_2m_max"]
        .count()
        .rename("valid_days")
        .reset_index()
    )

    def season_length(year: int) -> int:
        days = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="D")
        return int(np.isin(days.month, months).sum())

    report["expected_days"] = report["year"].map(season_length)
    report["valid_fraction"] = report["valid_days"] / report["expected_days"]
    report["kept"] = report["valid_fraction"] >= min_valid_fraction

    for row in report[~report["kept"]].itertuples():
        logger.warning(
            "Dropping %s/%s/%s %d: only %.0f%% valid days",
            row.location, row.model, row.scenario, row.year, 100 * row.valid_fraction,
        )

    kept_keys = report.loc[report["kept"], [*SERIES_KEYS, "period", "year"]]
    filtered = df.merge(kept_keys, on=[*SERIES_KEYS, "period", "year"], how="inner")
    return filtered, report


def prepare_dataset(
    df: pd.DataFrame,
    locations: list[str],
    models: list[str],
    periods: dict[str, tuple[str, str]],
    season_months: list[int],
    max_gap_days: int,
    min_valid_fraction: float,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run all preparation steps and return analysis-ready data.

    Steps: select locations and models, complete the calendar and fill short
    gaps, label periods, restrict to the season, drop incomplete years.
    Remaining missing days (inside long gaps of otherwise complete years) are
    kept as NaN; downstream code ignores them explicitly.
    """
    unknown_locations = set(locations) - set(df["location"])
    unknown_models = set(models) - set(df["model"])
    if unknown_locations or unknown_models:
        raise ValueError(
            f"Not in data - locations: {sorted(unknown_locations)}, "
            f"models: {sorted(unknown_models)}"
        )

    selected = df[df["location"].isin(locations) & df["model"].isin(models)]
    selected = fill_short_gaps(selected, max_gap_days)
    selected = assign_periods(selected, periods)
    selected = select_season(selected, season_months)
    prepared, report = drop_incomplete_years(selected, season_months, min_valid_fraction)

    prepared = prepared.sort_values([*SERIES_KEYS, "date"]).reset_index(drop=True)
    return prepared, report
