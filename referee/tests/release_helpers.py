"""Small release exports built in code, for the tests of the release rules and the report.

`export(tmp_path, ...)` writes the four files of a release export for four KPIs over four
segment cells and returns the folder. A value is the KPI's level times a weekday factor times
one plus a seeded noise, so every test sees the same numbers; `change` multiplies a KPI's value
on and after a date, and `cells` moves a rate's players between segments.
"""

from __future__ import annotations

import csv
import json
from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import yaml

from referee.loader import parse_release_spec
from referee.release_spec import ReleaseSpec

DAY0 = date(2026, 3, 1)
START = date(2026, 1, 1)  # 59 days before day 0: eight weeks and three days
CELLS = [("a", "x"), ("a", "y"), ("b", "x"), ("b", "y")]
CATALOGUE = {
    "segments": ["platform", "channel"],
    "kpis": [
        {
            "id": "dau",
            "title": "DAU",
            "kind": "count",
            "direction_of_good": "increase",
            "maturity_days": 0,
            "signed": False,
            "default": True,
            "governed_reference": "d/dau",
        },
        {
            "id": "arpdau",
            "title": "ARPDAU",
            "kind": "rate",
            "direction_of_good": "increase",
            "maturity_days": 0,
            "signed": False,
            "default": True,
            "governed_reference": "d/arpdau",
        },
        {
            "id": "d7",
            "title": "D7",
            "kind": "rate",
            "direction_of_good": "increase",
            "maturity_days": 7,
            "signed": False,
            "default": True,
            "governed_reference": "d/d7",
        },
        {
            "id": "latency",
            "title": "Latency",
            "kind": "count",
            "direction_of_good": "decrease",
            "maturity_days": 0,
            "signed": False,
            "default": False,
            "governed_reference": "d/lat",
        },
        {
            "id": "mood",
            "title": "Mood",
            "kind": "count",
            "direction_of_good": "none",
            "maturity_days": 0,
            "signed": True,
            "default": False,
            "governed_reference": "d/mood",
        },
    ],
}
LEVELS = {"dau": 1000.0, "arpdau": 2.0, "d7": 0.25, "latency": 300.0, "mood": 50.0}
WEEKDAY = np.array([0.9, 0.95, 1.0, 1.0, 1.05, 1.15, 1.1])
SPEC = {
    "referee_release_spec_version": 1,
    "id": "test_release",
    "title": "A test release",
    "owner": "analytics",
    "release": {"release_id": "rel_1"},
    "pre_period_days": 56,
    "post_period_days": 28,
    "kpis": {"defaults": True, "include": [], "exclude": []},
    "guardrails": [{"kpi": "dau", "tolerance_relative": 0.05}],
}


def spec(**changes: object) -> ReleaseSpec:
    """The test spec with top-level keys replaced; a value of None removes the key."""
    data = {**SPEC, **changes}
    return parse_release_spec(yaml.safe_dump({k: v for k, v in data.items() if v is not None}))


def export(
    folder: Path,
    *,
    days: int = 120,
    change: dict[str, float] | None = None,
    change_from: date | None = None,
    noise: float = 0.02,
    trend_per_week: float = 0.0,
    mix_shift: bool = False,
    drop: Callable[[date, tuple[str, str], str], bool] | None = None,
    calendar: list[list[str]] | None = None,
    catalogue: dict | None = None,
    exported_at: str | None = "2026-06-30T00:00:00Z",
    zero: tuple[str, ...] = (),
    defects: dict[tuple[str, date], str] | None = None,
) -> Path:
    rng = np.random.default_rng(11)
    folder.mkdir(parents=True, exist_ok=True)
    change, change_from = change or {}, change_from or DAY0
    rows = []
    for offset in range(days):
        day = START + timedelta(days=offset)
        for cell in CELLS:
            share = 0.25
            if mix_shift:  # cell ("a", "x") goes from a quarter of the players to nearly half
                share = {"a,x": 0.25 if day < DAY0 else 0.45}.get(",".join(cell), 0.25)
                share = share if cell == ("a", "x") else (1 - share) / 3
            for kpi in CATALOGUE["kpis"]:
                level = (
                    LEVELS[kpi["id"]] * WEEKDAY[day.weekday()] * (1 + noise * rng.standard_normal())
                )
                level *= 1 + trend_per_week * offset / 7
                if day >= change_from:
                    level *= 1 + change.get(kpi["id"], 0.0)
                rate = kpi["kind"] == "rate"
                if kpi["id"] in zero:
                    level = 0.0
                if mix_shift and rate:  # a rate that is higher in cell ("a", "x")
                    level *= 1.6 if cell == ("a", "x") else 0.8
                players = 500.0 * share * 4
                numerator = level * players if rate else level * share
                rows.append(
                    [day.isoformat(), *cell, kpi["id"], numerator, players if rate else ""]
                    if not (drop and drop(day, cell, kpi["id"]))
                    else None
                )
    rows = [r for r in rows if r is not None]
    for (kpi_id, when), text in (defects or {}).items():
        at = next(i for i, r in enumerate(rows) if r[0] == when.isoformat() and r[3] == kpi_id)
        rows[at][4] = text
    with (folder / "kpi_daily.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(
            ["metric_date", "platform", "channel", "kpi_id", "numerator", "denominator"]
        )
        writer.writerows(rows)
    base = [["rel_1", "The release", f"{DAY0}T00:00:00Z", "feature", "", "false", "all"]]
    with (folder / "release_calendar.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(
            ["release_id", "title", "released_at_utc", "kind", "ends_at_utc", "holdout", "scope"]
        )
        writer.writerows(base + (calendar or []))
    (folder / "kpi_catalogue.yaml").write_text(yaml.safe_dump(catalogue or CATALOGUE))
    if exported_at:
        manifest = {"exported_at_utc": exported_at, "files": {}}
        (folder / "manifest.json").write_text(json.dumps(manifest))
    return folder
