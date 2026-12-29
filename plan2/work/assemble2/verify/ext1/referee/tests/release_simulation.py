"""The studies of design section 30, section 11: how the release review's band and rules behave on
synthetic daily series with known truth.

    python tests/release_simulation.py --workers 4 --out-dir docs/simulations

writes `release_null.json` (S1, the null: a true change of zero, and S3, the misfits: a trend in
the pre window, a mix shift, heavy tails) and `release_power.json` (S2: a true step of 5%, 10%
and 20% and a change that fades). A cell is a setting of the grid; each holds its settings and the
rates measured over `reps` series. The series are a weekday profile times one plus AR(1)
Gaussian noise (the lab's real series are far noisier, a few players a day, which is why the
grid reaches 40%: noise above 100% of the level cannot be simulated this way). All of it is
synthetic. A rate is a count of series, so a rate printed is `k / reps`.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
import scipy

from referee.release_methods import (
    DRAWS,
    PERSISTENCE,
    WEEK,
    level_change,
    mix_components,
    mix_flags,
    outside_band,
    pre_trend,
    tolerance_reading,
    trend_flags,
    weekday_baseline,
)

STUDY_SEED = 20261130
REPS = 5_000
TOLERANCES = (0.03, 0.05, 0.10)
RULES_MN = ((4, 7), (5, 7), (6, 7), (7, 10))
SEASONALITY = (0.0, 0.10, 0.25)
AR = (0.0, 0.3, 0.6)
NOISE = (0.05, 0.15, 0.40)
PRE_WEEKS = (4, 8, 12)
HORIZONS = (14, 28)
LOOKS = (7, 14, 21, 28)  # the days since release at which S2 reads the review
TREND_THRESHOLD = 0.025  # half of a 5% tolerance


def _profile(amplitude: float) -> np.ndarray:
    return 1 + amplitude * np.sin(2 * np.pi * np.arange(WEEK) / WEEK)


def series(
    rng: np.random.Generator,
    *,
    weeks: int,
    horizon: int,
    amplitude: float,
    rho: float,
    noise: float,
    reps: int,
    drift_per_week: float = 0.0,
    heavy: bool = False,
) -> np.ndarray:
    """`reps` series of the pre window, day 0 and the post window, as an array (reps, days).

    A level of 100, the weekday profile, AR(1) relative noise of the stated standard deviation
    (lognormal with that sigma and a mean of one when `heavy`), and a linear drift per week when
    given. Day 0 is the day after the pre window; the post window starts the day after it.
    """
    days = weeks * WEEK + 1 + horizon
    if heavy:
        sigma = noise
        shocks = np.exp(sigma * rng.standard_normal((reps, days)) - sigma**2 / 2) - 1
    else:
        shocks = np.empty((reps, days))
        shocks[:, 0] = rng.standard_normal(reps)
        for t in range(1, days):
            shocks[:, t] = rho * shocks[:, t - 1] + np.sqrt(1 - rho**2) * rng.standard_normal(reps)
        shocks *= noise
    t = np.arange(days)
    base = 100 * _profile(amplitude)[t % WEEK] * (1 + drift_per_week * t / WEEK)
    return np.maximum(base * (1 + shocks), 1e-6)


def _post(values: np.ndarray, weeks: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    start = weeks * WEEK + 1
    post = values[start:]
    return post, (start + np.arange(len(post))) % WEEK, np.arange(len(post))


def _one(values: np.ndarray, weeks: int, looks: tuple[int, ...]) -> dict:
    """What the review reads from one series: the readings at each look and the band's flags."""
    pre = values[: weeks * WEEK]
    baseline = weekday_baseline(pre, 0)
    post, weekdays, offsets = _post(values, weeks)
    inside = (post >= baseline.lower[weekdays]) & (post <= baseline.upper[weekdays])
    harmful = outside_band(baseline, post, weekdays, "increase")
    readings = {}
    for look in looks:
        change = level_change(baseline, post[:look], weekdays[:look])
        readings[look] = {
            str(tol): tolerance_reading(change, tol, "increase")[0] for tol in TOLERANCES
        }
        readings[look]["estimate"] = change.estimate
    windows = {f"{m}of{n}": _windows(harmful, m, n) for m, n in RULES_MN if len(harmful) >= n}
    trend = pre_trend(baseline, post, weekdays, offsets)
    return {
        "inside": int(inside.sum()),
        "days": len(post),
        "readings": readings,
        "persistence": windows,
        "trend": bool(trend_flags(trend, TREND_THRESHOLD)),
        "harmful": harmful,
    }


def _windows(harmful: np.ndarray, m: int, n: int) -> dict[str, bool]:
    sums = np.convolve(harmful.astype(int), np.ones(n, dtype=int), mode="valid")
    return {"end": bool(sums[-1] >= m), "any": bool((sums >= m).any())}


def _rate(flags: list[bool]) -> int:
    return int(sum(flags))


def cell_null(args: tuple) -> dict:
    """S1 and S3's series cells: the settings, and what the rules did over `reps` series."""
    index, weeks, horizon, amplitude, rho, noise, drift, heavy, reps = args
    rng = np.random.default_rng(np.random.SeedSequence([STUDY_SEED, index]))
    data = series(
        rng,
        weeks=weeks,
        horizon=horizon,
        amplitude=amplitude,
        rho=rho,
        noise=noise,
        reps=reps,
        drift_per_week=drift,
        heavy=heavy,
    )
    results = [_one(row, weeks, (horizon,)) for row in data]
    out = {
        "weeks": weeks,
        "horizon": horizon,
        "seasonality": amplitude,
        "ar": rho,
        "noise": noise,
        "drift_per_week": drift,
        "heavy_tail": heavy,
        "reps": reps,
        "inside_days": sum(r["inside"] for r in results),
        "days": sum(r["days"] for r in results),
        "trend_flagged": _rate([r["trend"] for r in results]),
    }
    for tol in TOLERANCES:
        for state in ("shown", "possible"):
            out[f"{state}_{tol:g}"] = _rate(
                [r["readings"][horizon][str(tol)] == state for r in results]
            )
    for m, n in RULES_MN:
        key = f"{m}of{n}"
        for when in ("end", "any"):
            out[f"persist_{key}_{when}"] = _rate(
                [r["persistence"].get(key, {}).get(when, False) for r in results]
            )
    return out


def cell_power(args: tuple) -> dict:
    """S2: a true change at day 1, read at each look."""
    index, noise, truth, size, reps = args
    weeks, horizon = 8, 28
    rng = np.random.default_rng(np.random.SeedSequence([STUDY_SEED, 10_000 + index]))
    data = series(
        rng, weeks=weeks, horizon=horizon, amplitude=0.10, rho=0.3, noise=noise, reps=reps
    )
    start = weeks * WEEK + 1
    days = np.arange(horizon)
    effect = size * (np.maximum(0, 1 - days / 14) if truth == "fade" else 1.0)
    data[:, start:] *= 1 - effect  # a fall, the harmful side of an increase-good KPI
    results = [_one(row, weeks, LOOKS) for row in data]
    out = {"noise": noise, "truth": truth, "size": size, "reps": reps}
    for look in LOOKS:
        for tol in TOLERANCES:
            for state in ("shown", "possible"):
                out[f"{state}_{tol:g}_day{look}"] = _rate(
                    [r["readings"][look][str(tol)] == state for r in results]
                )
        m, n = PERSISTENCE
        out[f"persist_by_day{look}"] = _rate(
            [
                bool(
                    (
                        np.convolve(
                            r["harmful"][:look].astype(int), np.ones(n, dtype=int), mode="valid"
                        )
                        >= m
                    ).any()
                )
                if look >= n
                else False
                for r in results
            ]
        )
    return out


def cell_mix(args: tuple) -> dict:
    """S3: a rate over two segments, one of whose weights moves, with each segment's rate fixed."""
    index, shift, reps = args
    rng = np.random.default_rng(np.random.SeedSequence([STUDY_SEED, 20_000 + index]))
    pre_weight, post_weight = 0.25, 0.45 if shift else 0.25
    per_day, rates = 200, np.array([0.30, 0.10])
    flagged = 0
    for _ in range(reps):

        def window(weight: float, days: int) -> tuple[np.ndarray, np.ndarray]:
            n_first = rng.binomial(per_day, weight, size=days)
            n_second = per_day - n_first
            hits = np.stack([rng.binomial(n_first, rates[0]), rng.binomial(n_second, rates[1])])
            return hits.sum(axis=1), np.stack([n_first, n_second]).sum(axis=1)

        pre_n, pre_d = window(pre_weight, 56)
        post_n, post_d = window(post_weight, 28)
        reading = mix_components(pre_n, pre_d, post_n, post_d)
        flagged += bool(reading and mix_flags(reading))
    return {
        "shift": shift,
        "pre_weight": pre_weight,
        "post_weight": post_weight,
        "reps": reps,
        "flagged": flagged,
    }


def null_cells(reps: int) -> list[tuple]:
    grid = product(PRE_WEEKS, HORIZONS, SEASONALITY, AR, NOISE)
    cells = [(i, *g, 0.0, False, reps) for i, g in enumerate(grid)]
    base = len(cells)
    misfit = [(0.005, False), (0.01, False)]
    cells += [(base + i, 8, 28, 0.10, 0.3, 0.15, d, h, reps) for i, (d, h) in enumerate(misfit)]
    cells.append((base + 2, 8, 28, 0.10, 0.3, 0.60, 0.0, True, reps))  # lognormal, sigma 0.6
    cells.append((base + 3, 8, 28, 0.10, 0.3, 1.00, 0.0, True, reps))  # lognormal, sigma 1
    return cells


def power_cells(reps: int) -> list[tuple]:
    truths = [("step", 0.05), ("step", 0.10), ("step", 0.20), ("fade", 0.20)]
    return [
        (i, noise, truth, size, reps)
        for i, (noise, (truth, size)) in enumerate(product(NOISE, truths))
    ]


def study(reps: int = REPS, workers: int = 1) -> tuple[dict, dict]:
    def run(function, cells):
        if workers == 1:
            return [function(c) for c in cells]
        with ProcessPoolExecutor(workers) as pool:
            return list(pool.map(function, cells, chunksize=1))

    head = {
        "seed": STUDY_SEED,
        "reps": reps,
        "draws": DRAWS,
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "tolerances": list(TOLERANCES),
        "persistence": [list(mn) for mn in RULES_MN],
    }
    null = {
        "what": "S1 and S3 of the release review's studies: a true change of zero (design "
        "design section 30, 11), synthetic series.",
        **head,
        "cells": run(cell_null, null_cells(reps)),
        "mix": run(cell_mix, [(i, shift, reps // 5) for i, shift in enumerate((False, True))]),
    }
    power = {
        "what": "S2 of the release review's studies: a true fall at day 1, read at each look.",
        **head,
        "cells": run(cell_power, power_cells(reps)),
    }
    return null, power


def render(document: dict) -> str:
    return json.dumps(document, indent=1) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--reps", type=int, default=REPS)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    null, power = study(args.reps, args.workers)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "release_null.json").write_text(render(null), encoding="utf-8")
    (args.out_dir / "release_power.json").write_text(render(power), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
