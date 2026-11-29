"""The statistics of a release review (design section 30, section 5): a weekday baseline, a daily
band, the level change with a moving-block bootstrap interval, persistence, a trend check and
the mix decomposition.

Pure functions of arrays: no I/O and no clock. Every constant of the method is a module
constant, printed by the report. A value is a KPI's number for a day (a count's numerator, or a
rate's pooled numerator over denominator); days are consecutive, and `weekday` is Monday = 0 for
the date of each value.

It is an interrupted time series without a control group. None of this says what a release
caused: the baseline is the weeks before it, and anything else that changed in the window
(time, seasonality, the mix of players, other releases) moves the numbers the same way.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil

import numpy as np
from scipy import stats
from scipy.stats import norm

COVERAGE = 0.95  # of the daily band and of the level change's interval
BLOCK_DAYS = 7  # the moving block of the bootstrap
DRAWS = 2_000
SEED = 42
WEEK = 7
# Judgement constants fixed by the studies of design section 11 (`docs/simulations/`).
PERSISTENCE = (5, 7)  # REL-012: m of the last n readable post days outside the band
MIX_RELATIVE = 0.02  # REL-013: the mix component is at least this share of the pre rate
TREND_P = 0.05  # REL-018: the pre window's weekly means must trend at this level
TREND_FLOOR = 0.02  # REL-018: the extrapolated trend this large when no guardrail is registered


class BaselineError(ValueError):
    """The pre window cannot give a baseline; the message says why."""


@dataclass(frozen=True, kw_only=True)
class Baseline:
    profile: np.ndarray  # the mean of each weekday's values over the pre window, Monday = 0
    residuals: np.ndarray  # relative leave-one-week-out residuals, in the order of the window
    spread: float  # their standard deviation
    z: float
    weeks: int
    level: float  # the mean of the pre window's values
    weekly_means: np.ndarray  # the mean of each of its weeks, in order
    first_weekday: int

    @property
    def lower(self) -> np.ndarray:
        return self.profile * (1 - self.z * self.spread)

    @property
    def upper(self) -> np.ndarray:
        return self.profile * (1 + self.z * self.spread)


def weekday_baseline(values: np.ndarray, first_weekday: int) -> Baseline:
    """The baseline of a pre window of whole weeks (design 5.2).

    Each weekday's baseline is its mean over the weeks. A relative residual is a day's value over
    the mean of the other weeks' same weekday, minus one, so a day does not predict itself; the
    band's spread is their standard deviation. Raises `BaselineError` when the window is not whole
    weeks of at least four, or a weekday's mean is not positive (a relative change from zero or
    from a negative level is not defined).
    """
    values = np.asarray(values, dtype=float)
    if len(values) % WEEK or len(values) < 4 * WEEK:
        raise BaselineError(f"a baseline needs at least four whole weeks, got {len(values)} days")
    weeks = len(values) // WEEK
    by_week = values.reshape(weeks, WEEK)  # column c is the weekday (first_weekday + c) % 7
    weekdays = (first_weekday + np.arange(WEEK)) % WEEK
    sums = by_week.sum(axis=0)
    others = (sums - by_week) / (weeks - 1)
    if np.any(sums <= 0) or np.any(others <= 0):
        raise BaselineError("a weekday's baseline is not positive")
    residuals = (by_week / others - 1).ravel()
    profile = np.empty(WEEK)
    profile[weekdays] = sums / weeks
    return Baseline(
        profile=profile,
        residuals=residuals,
        spread=float(residuals.std(ddof=1)),
        z=float(norm.ppf(0.5 + COVERAGE / 2)),
        weeks=weeks,
        level=float(values.mean()),
        weekly_means=by_week.mean(axis=1),
        first_weekday=first_weekday,
    )


@dataclass(frozen=True, kw_only=True)
class LevelChange:
    estimate: float  # the post days' total over their baselines' total, minus one
    low: float
    high: float
    days: int


def level_change(
    baseline: Baseline,
    values: np.ndarray,
    weekdays: np.ndarray,
    *,
    draws: int = DRAWS,
    seed: int = SEED,
) -> LevelChange:
    """The level change of the post days and its 95% interval (design 5.3).

    The estimate is the post days' total over the total of their baselines, minus one: the design
    said the mean of each day's ratio, which a weekday whose baseline is small (a KPI that is
    often zero) lets dominate (on the lab's net revenue it read +101% where the totals fell 11%).
    The interval is a seeded moving-block bootstrap of the pre window's relative residuals: each
    draw lays blocks of seven consecutive days end to end until it is as long as the post window,
    and the baseline-weighted mean of its residuals (the weights of the post days, in order) is one
    value of what the change would be if nothing changed.
    The interval is the estimate minus that distribution's 97.5% and 2.5% points.
    """
    values = np.asarray(values, dtype=float)
    if len(values) == 0:
        raise ValueError("a level change needs at least one post day")
    weights = baseline.profile[np.asarray(weekdays)]
    estimate = float(values.sum() / weights.sum() - 1)
    rng = np.random.default_rng(seed)
    blocks = ceil(len(values) / BLOCK_DAYS)
    windows = np.lib.stride_tricks.sliding_window_view(baseline.residuals, BLOCK_DAYS)
    starts = rng.integers(0, len(windows), size=(draws, blocks))
    null = windows[starts].reshape(draws, -1)[:, : len(values)] @ weights / weights.sum()
    tail = (1 - COVERAGE) / 2
    low_null, high_null = np.quantile(null, [tail, 1 - tail])
    return LevelChange(
        estimate=estimate,
        low=estimate - float(high_null),
        high=estimate - float(low_null),
        days=len(values),
    )


def tolerance_reading(
    change: LevelChange, tolerance: float, direction_of_good: str
) -> tuple[str | None, bool]:
    """A guardrail's reading against its registered tolerance (design 5.3), as RES-004 reads one.

    Returns (`"shown"`, `"possible"` or None, whether the interval reaches beyond the tolerance
    although the point estimate does not). Beyond means strictly beyond, on the harmful side: a
    fall for a KPI whose good direction is an increase, a rise for a decrease, either way for
    `none`. Shown: the whole interval is beyond. Possible: only the point estimate is. A point
    estimate within the tolerance is no finding, and the second value says the data cannot rule
    one out.
    """
    sign = {"increase": -1.0, "decrease": 1.0}.get(direction_of_good)
    if sign is None:  # either side: beyond is a distance from zero
        point = abs(change.estimate) > tolerance
        shown = change.low > tolerance or change.high < -tolerance
        reaches = change.high > tolerance or change.low < -tolerance
    else:
        harm_low, harm_high = sorted((sign * change.low, sign * change.high))
        point, shown = sign * change.estimate > tolerance, harm_low > tolerance
        reaches = harm_high > tolerance
    if shown:
        return "shown", False
    if point:
        return "possible", False
    return None, reaches


def outside_band(
    baseline: Baseline, values: np.ndarray, weekdays: np.ndarray, direction_of_good: str
) -> np.ndarray:
    """Which post days lie outside the daily band on the harmful side (either, for `none`)."""
    values = np.asarray(values, dtype=float)
    weekdays = np.asarray(weekdays)
    below = values < baseline.lower[weekdays]
    above = values > baseline.upper[weekdays]
    return {"increase": below, "decrease": above}.get(direction_of_good, below | above)


def persistent(outside: np.ndarray, m: int = PERSISTENCE[0], n: int = PERSISTENCE[1]) -> bool:
    """REL-012: at least `m` of the last `n` readable days outside the band."""
    return len(outside) >= n and int(np.sum(outside[-n:])) >= m


@dataclass(frozen=True, kw_only=True)
class Trend:
    per_week: float  # the pre window's linear trend of weekly means, as a share of their mean
    p_value: float
    extrapolated: float  # that trend carried to the middle of the post days, as a relative change
    adjusted_estimate: float | None  # the level change against a baseline that follows it


def pre_trend(
    baseline: Baseline, values: np.ndarray, weekdays: np.ndarray, offsets: np.ndarray
) -> Trend:
    """The trend of the pre window and what it does to the level change (design 5.2, REL-018).

    The weekly means of the pre window are fitted with a line. A post day's baseline is its
    weekday's baseline times one plus the trend per week times the weeks from the middle of the
    pre window to that day. `offsets` are the post days' distances in days from day 1, the day
    after day 0, which comes right after the pre window.
    """
    fit = stats.linregress(np.arange(baseline.weeks), baseline.weekly_means)
    per_week = float(fit.slope / baseline.weekly_means.mean())
    pre_days = baseline.weeks * WEEK
    weeks_from_middle = (pre_days + 1 + np.asarray(offsets) - (pre_days - 1) / 2) / WEEK
    drift = per_week * weeks_from_middle
    expected = baseline.profile[np.asarray(weekdays)] * (1 + drift)
    adjusted = float(np.sum(values) / expected.sum() - 1) if np.all(drift > -1) else None
    return Trend(
        per_week=per_week,
        p_value=float(fit.pvalue) if np.isfinite(fit.pvalue) else 1.0,
        extrapolated=float(drift.mean()),
        adjusted_estimate=adjusted,
    )


def trend_threshold(tolerances: list[float]) -> float:
    """Half the smallest registered tolerance, or `TREND_FLOOR` when there is none."""
    return min(tolerances) / 2 if tolerances else TREND_FLOOR


def trend_flags(trend: Trend, threshold: float) -> bool:
    """REL-018: the weekly means trend, and the trend carried over the post days is large."""
    return trend.p_value < TREND_P and abs(trend.extrapolated) >= threshold


@dataclass(frozen=True, kw_only=True)
class MixReading:
    pre_rate: float
    post_rate: float
    standardised: float  # the post rate at the pre window's segment weights
    mix: float  # the raw post rate minus the standardised one
    within: float  # the standardised post rate minus the pre rate
    covered: float  # the share of the pre weights that had post players


def mix_components(
    pre_numerator: np.ndarray,
    pre_denominator: np.ndarray,
    post_numerator: np.ndarray,
    post_denominator: np.ndarray,
) -> MixReading | None:
    """Direct standardisation of a rate to the pre window's segment weights (design 5.5).

    The four arrays hold one entry for each segment cell. A segment with pre weight and no post
    denominator is left out and the weights of the rest are renormalised (`covered` says how much
    of the weight remained); None when nothing remains or a window has no denominator.
    """
    pre_n, pre_d = np.asarray(pre_numerator, float), np.asarray(pre_denominator, float)
    post_n, post_d = np.asarray(post_numerator, float), np.asarray(post_denominator, float)
    if pre_d.sum() <= 0 or post_d.sum() <= 0:
        return None
    weights = pre_d / pre_d.sum()
    usable = (post_d > 0) & (weights > 0)
    covered = float(weights[usable].sum())
    if covered <= 0:
        return None
    rates = post_n[usable] / post_d[usable]
    standardised = float((weights[usable] * rates).sum() / covered)
    pre_rate, post_rate = float(pre_n.sum() / pre_d.sum()), float(post_n.sum() / post_d.sum())
    return MixReading(
        pre_rate=pre_rate,
        post_rate=post_rate,
        standardised=standardised,
        mix=post_rate - standardised,
        within=standardised - pre_rate,
        covered=covered,
    )


def mix_flags(reading: MixReading) -> bool:
    """REL-013: the mix component is at least `MIX_RELATIVE` of the pre rate, in size.

    The design asked for "at least as large as the within component, or at least 2% of the pre
    rate". Study S3 measured the first clause on series with no shift at all: the two components
    are then both noise, and the clause fires in 17.6% of them (the second in 3.3%), so it is
    left out.
    """
    return abs(reading.mix) > 0 and abs(reading.mix) >= MIX_RELATIVE * abs(reading.pre_rate)


def describe(baseline: Baseline) -> tuple[float, float, float]:
    """The baseline as the studies' grid describes a series: the weekday amplitude (a sine of
    that amplitude has this profile's standard deviation times the square root of two), the
    lag-1 autocorrelation of the residuals and their standard deviation."""
    residuals = baseline.residuals
    ar = float(np.corrcoef(residuals[:-1], residuals[1:])[0, 1]) if residuals.std() > 0 else 0.0
    amplitude = float(baseline.profile.std() / baseline.profile.mean() * np.sqrt(2))
    return amplitude, ar, baseline.spread


def nearest_cell(
    weeks: int, horizon: int, seasonality: float, ar: float, noise: float
) -> dict[str, float | int]:
    """The null cell of the release studies nearest to a series (design section 30, 5.2 and 11):
    the closest pre window in weeks, then the closest horizon, then the closest weekday amplitude,
    autocorrelation and (on a log scale) noise. Rates are shares of the cell's series or days."""
    from referee.release_rates_table import COLUMNS, REPS, ROWS

    def distance(row: tuple[int, ...]) -> tuple[float, ...]:
        cell = dict(zip(COLUMNS, row, strict=True))
        return (
            abs(cell["weeks"] - weeks),
            abs(cell["horizon"] - horizon),
            abs(cell["seasonality_pct"] / 100 - seasonality) / 0.25
            + abs(cell["ar_tenths"] / 10 - ar) / 0.3
            + abs(np.log(cell["noise_pct"] / 100 / max(noise, 1e-9))),
        )

    cell = dict(zip(COLUMNS, min(ROWS, key=distance), strict=True))
    return {
        **{k: cell[k] for k in ("weeks", "horizon", "seasonality_pct", "ar_tenths", "noise_pct")},
        "band_coverage": cell["inside_days"] / cell["days"],
        **{
            f"{state}_{tol}": cell[f"{state}_{tol}"] / REPS
            for state in ("shown", "possible")
            for tol in (3, 5, 10)
        },
        "persistence_false_alarm": cell["persistence_5of7_any"] / REPS,
        "trend_false_alarm": cell["trend_flagged"] / REPS,
    }
