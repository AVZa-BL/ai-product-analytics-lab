"""Export a scenario's daily KPIs, release calendar and KPI catalogue for a release review.

Four files, the input of Referee's `review-release`: `kpi_daily.csv` (long format, one row per
date, segment combination and KPI), `release_calendar.csv`, `kpi_catalogue.yaml` and
`manifest.json`. Only the live-strategy scenario has a daily KPI mart.

Each KPI is a count (an additive total: numerator only) or a rate (numerator over denominator),
so any set of segments can be summed before the rate is formed. The grid is complete: every date
from the first of the mart to the day before the as-of date, for every segment combination of
the data, a segment with nothing to report holding zeros. A rate row's denominator is then zero
where nobody was eligible. `median_session_duration_seconds` and `progression_velocity` are not
additive and are not exported.

The mart's dbt views read Parquet by a path relative to the folder that holds the database, so
the query runs from there. The mart's rows for immature cohorts (a D7 retention for a player
installed 3 days before the as-of date) hold the final values of the whole build, not what the
as-of date would have shown; the reader leaves them out by `maturity_days`.

    python -m analytics_lab.export_release --db game_analytics/dev.duckdb \\
        --scenario live_strategy --segments platform,acquisition_channel \\
        --as-of 2026-06-30T00:00:00Z --out DIR
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import duckdb
import pandas as pd

from analytics_lab.generation.io import sha256_file

MART = "main_live_strategy.mart_live_strategy__daily_kpis"
CONFIG_VERSIONS = "main_live_strategy.dim_live_strategy__config_versions"
LIVE_EVENTS = "main_live_strategy.stg_live_strategy__live_events"
SEGMENTS_AVAILABLE = ("platform", "country_code", "acquisition_channel")
METRICS_DOC = "analytics-lab/docs/metrics/live_strategy.md"


@dataclass(frozen=True)
class Kpi:
    id: str
    title: str
    kind: str  # "count" or "rate"
    maturity_days: int
    numerator: str  # a mart column, or an expression of mart columns
    denominator: str | None  # None for a count
    heading: str  # the heading of METRICS_DOC that governs it
    signed: bool = False
    default: bool = False


# The order is the order of the rows of one date and segment, and of the catalogue.
KPIS = (
    Kpi("new_installs", "New installs", "count", 0, "new_installs", None, "New installs",
        default=True),
    Kpi("dau", "Daily active users", "count", 0, "dau", None, "DAU", default=True),
    Kpi("d1_retention", "D1 retention", "rate", 1, "retained_d1_players", "eligible_d1_players",
        "D1 retention", default=True),
    Kpi("d7_retention", "D7 retention", "rate", 7, "retained_d7_players", "eligible_d7_players",
        "D7 retention", default=True),
    Kpi("session_frequency", "Sessions per active player", "rate", 0,
        "round(session_frequency * dau)", "dau", "Session frequency", default=True),
    Kpi("payer_conversion", "Payer conversion", "rate", 0, "payers", "dau", "Payer conversion",
        default=True),
    # Net revenue has no heading of its own: ARPDAU defines it ("reconciled net_revenue_usd").
    Kpi("net_revenue_usd", "Net revenue (USD)", "count", 0, "net_revenue_usd", None, "ARPDAU",
        signed=True, default=True),
    Kpi("arpdau", "ARPDAU (USD)", "rate", 0, "net_revenue_usd", "dau", "ARPDAU", default=True),
    Kpi("event_participation_rate", "Event participation", "rate", 0,
        "round(event_participation_rate * dau)", "dau", "Event participation"),
    Kpi("alliance_adoption_rate", "Alliance adoption", "rate", 0,
        "round(alliance_adoption_rate * dau)", "dau", "Alliance adoption"),
)


def anchor(heading: str) -> str:
    """The GitHub anchor of a markdown heading, which is what a `governed_reference` points to."""
    return heading.lower().replace(" ", "-")


# The dbt views cast timestamps with time zone to dates and timestamps in the session's zone, so a
# machine in another zone would shift every date and instant; the session is set to UTC.
@contextmanager
def _working_directory(path: Path) -> Iterator[None]:
    original = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(original)


def parse_instant(text: str) -> datetime:
    if not text.endswith("Z"):
        raise ValueError(f"{text!r} is not an UTC instant such as 2026-06-30T00:00:00Z")
    return datetime.fromisoformat(text[:-1]).replace(tzinfo=UTC)


def format_instant(value: datetime | pd.Timestamp) -> str:
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def _number(value: object) -> str:
    if isinstance(value, Decimal):
        return format(value.normalize(), "f")
    return str(int(value))  # type: ignore[call-overload]


def read_mart(db: Path, segments: Sequence[str]) -> pd.DataFrame:
    """Numerators and denominators of every KPI by date and segment, summed over the rest."""
    parts = []
    for kpi in KPIS:
        denominator = kpi.denominator if kpi.denominator else "null"
        parts.append(
            f"select activity_date_utc as metric_date, {', '.join(segments)}, '{kpi.id}' as kpi_id,"
            f" sum({kpi.numerator}) as numerator, sum({denominator}) as denominator"
            f" from {MART} group by all"
        )
    with _working_directory(db.parent):
        connection = duckdb.connect(str(db.name), read_only=True)
        try:
            connection.sql("set TimeZone = 'UTC'")
            return connection.sql(" union all ".join(parts)).df()
        finally:
            connection.close()


def read_calendar(db: Path, first_date: datetime) -> list[dict[str, str]]:
    with _working_directory(db.parent):
        connection = duckdb.connect(str(db.name), read_only=True)
        try:
            connection.sql("set TimeZone = 'UTC'")
            configs = connection.sql(
                f"select config_version_id, effective_from_utc, season_id, upgrade_cost_multiplier,"
                f" event_reward_multiplier from {CONFIG_VERSIONS}"
            ).fetchall()
            events = connection.sql(
                f"select live_event_id, event_name, starts_at_utc, ends_at_utc, season_id"
                f" from {LIVE_EVENTS}"
            ).fetchall()
        finally:
            connection.close()
    rows = []
    for release_id, effective_from, season, cost, reward in configs:
        if effective_from <= first_date.replace(tzinfo=None):
            continue  # the configuration the data starts with is not a release inside it
        rows.append(
            {
                "release_id": release_id,
                "title": f"Configuration {release_id} ({season}): upgrade costs x{cost:.2f},"
                f" event rewards x{reward:.2f}",
                "released_at_utc": format_instant(effective_from),
                "kind": "config",
                "ends_at_utc": "",
                "holdout": "false",
                "scope": "all players",
            }
        )
    for release_id, name, starts, ends, season in events:
        rows.append(
            {
                "release_id": release_id,
                "title": f"Live event {name} ({season})",
                "released_at_utc": format_instant(starts),
                "kind": "live_event",
                "ends_at_utc": format_instant(ends),
                "holdout": "false",
                "scope": "all players",
            }
        )
    return sorted(rows, key=lambda row: (row["released_at_utc"], row["release_id"]))


def daily_rows(
    mart: pd.DataFrame, segments: Sequence[str], as_of: datetime
) -> tuple[list[list[str]], datetime]:
    """The complete grid of rows, as strings, and the first date of the data."""
    frame = mart.assign(metric_date=pd.to_datetime(mart["metric_date"]))
    first = frame["metric_date"].min()
    day_before = pd.Timestamp(as_of.date() - timedelta(days=1))
    dates = pd.date_range(first, min(frame["metric_date"].max(), day_before), freq="D")
    keys = ["metric_date", *segments, "kpi_id"]
    levels = [dates, *(sorted(frame[s].unique()) for s in segments), [k.id for k in KPIS]]
    grid = pd.MultiIndex.from_product(levels, names=keys)
    values = frame.set_index(keys)[["numerator", "denominator"]].reindex(grid)
    rate = values.index.get_level_values("kpi_id").isin([k.id for k in KPIS if k.denominator])
    values["numerator"] = values["numerator"].fillna(0)
    values.loc[rate, "denominator"] = values.loc[rate, "denominator"].fillna(0)
    rows = []
    for key, (numerator, denominator) in values.iterrows():
        date, *rest = key
        rows.append(
            [date.strftime("%Y-%m-%d"), *rest, _number(numerator),
             "" if pd.isna(denominator) else _number(denominator)]
        )
    return rows, first.to_pydatetime().replace(tzinfo=UTC)


def catalogue_yaml(segments: Sequence[str]) -> str:
    """The catalogue as YAML, written by hand: PyYAML is not a dependency of the lab."""
    lines = [f"segments: [{', '.join(segments)}]", "kpis:"]
    for kpi in KPIS:
        reference = f"{METRICS_DOC}#{anchor(kpi.heading)}"
        lines += [
            f"  - id: {kpi.id}",
            f"    title: {json.dumps(kpi.title)}",
            f"    kind: {kpi.kind}",
            "    direction_of_good: increase",
            f"    maturity_days: {kpi.maturity_days}",
            f"    signed: {str(kpi.signed).lower()}",
            f"    default: {str(kpi.default).lower()}",
            f"    governed_reference: {json.dumps(reference)}",
        ]
    return "\n".join(lines) + "\n"


def write_csv(path: Path, header: Sequence[str], rows: Sequence[Sequence[str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def export(db: Path, segments: Sequence[str], as_of: datetime, out: Path) -> dict[str, object]:
    for segment in segments:
        if segment not in SEGMENTS_AVAILABLE:
            raise ValueError(f"segment {segment!r} is not one of {SEGMENTS_AVAILABLE}")
    if len(set(segments)) != len(segments) or not segments:
        raise ValueError("segments must be a non-empty list without repeats")
    if not db.is_file():
        raise FileNotFoundError(f"DuckDB database does not exist: {db}")
    db = db.resolve()
    rows, first = daily_rows(read_mart(db, segments), segments, as_of)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(
        out / "kpi_daily.csv",
        ["metric_date", *segments, "kpi_id", "numerator", "denominator"],
        rows,
    )
    calendar = read_calendar(db, first)
    columns = ["release_id", "title", "released_at_utc", "kind", "ends_at_utc", "holdout", "scope"]
    write_csv(
        out / "release_calendar.csv", columns, [[row[c] for c in columns] for row in calendar]
    )
    (out / "kpi_catalogue.yaml").write_text(catalogue_yaml(segments), encoding="utf-8")
    counts = {
        "kpi_catalogue.yaml": len(KPIS),
        "kpi_daily.csv": len(rows),
        "release_calendar.csv": len(calendar),
    }
    manifest = {
        "exported_at_utc": format_instant(as_of),
        "files": {
            name: {"rows": count, "sha256": sha256_file(out / name)}
            for name, count in counts.items()
        },
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export daily KPIs for a release review")
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--scenario", required=True, choices=["live_strategy"])
    parser.add_argument("--segments", required=True)
    parser.add_argument("--as-of", required=True, help="UTC instant, such as 2026-06-30T00:00:00Z")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    export(args.db, args.segments.split(","), parse_instant(args.as_of), args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

