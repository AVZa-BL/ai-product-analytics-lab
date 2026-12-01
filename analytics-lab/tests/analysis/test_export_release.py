import csv
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import duckdb
import pytest
import yaml

from analytics_lab import export_release
from analytics_lab.export_release import KPIS, METRICS_DOC, anchor, export

LAB = Path(__file__).parents[2]
FIXTURE = LAB.parent / "referee" / "tests" / "data" / "live_strategy_release_1000"

MART_COLUMNS = (
    "platform varchar, country_code varchar, acquisition_channel varchar,"
    " new_installs bigint, dau bigint, eligible_d1_players bigint, retained_d1_players bigint,"
    " eligible_d7_players bigint, retained_d7_players bigint, session_frequency double,"
    " payers bigint, net_revenue_usd decimal(38,4), event_participation_rate double,"
    " alliance_adoption_rate double"
)


def build_db(tmp_path: Path) -> Path:
    """A mart of five rows over three days: two countries on the first, a gap on the second.

    As in the lab's build, the dates and instants are views that cast timestamps with time zone,
    so the session's time zone changes them."""
    db = tmp_path / "game_analytics" / "dev.duckdb"
    db.parent.mkdir()
    connection = duckdb.connect(str(db))
    connection.sql("create schema main_live_strategy")
    connection.sql(f"create table raw_mart (day timestamptz, {MART_COLUMNS})")
    connection.sql(
        """
        insert into raw_mart values
        ('2026-01-01 00:00:00+00','android','us','organic',2,3,2,1,2,0,1.5,0,9.99,0.0,0.3333333),
        ('2026-01-01 00:00:00+00','android','de','organic',1,1,1,0,1,1,2.0,1,10.01,1.0,0.0),
        ('2026-01-01 00:00:00+00','ios','us','paid_search',1,2,1,1,1,0,1.0,0,0.0,0.0,0.0),
        ('2026-01-03 00:00:00+00','android','us','organic',0,1,0,0,0,0,1.0,0,0.0,0.0,0.0),
        ('2026-01-04 00:00:00+00','ios','us','paid_search',0,0,0,0,0,0,null,0,0.0,null,null)
        """
    )
    connection.sql(
        "create view main_live_strategy.mart_live_strategy__daily_kpis as"
        " select cast(day as date) as activity_date_utc, * exclude (day) from raw_mart"
    )
    connection.sql(
        """
        create view main_live_strategy.dim_live_strategy__config_versions as
        select config_version_id, cast(effective_from_utc as timestamp) as effective_from_utc,
               season_id, upgrade_cost_multiplier, event_reward_multiplier
        from (values
          ('config_001', timestamptz '2026-01-01 00:00:00+00', 'season_10', 1.0, 1.0),
          ('config_002', timestamptz '2026-01-03 12:00:00+00', 'season_11', 1.28, 0.8))
          t(config_version_id, effective_from_utc, season_id, upgrade_cost_multiplier,
            event_reward_multiplier)
        """
    )
    connection.sql(
        """
        create view main_live_strategy.stg_live_strategy__live_events as
        select live_event_id, event_name, cast(starts_at_utc as timestamp) as starts_at_utc,
               cast(ends_at_utc as timestamp) as ends_at_utc, season_id
        from (values
          ('live_event_001', 'winter_campaign', timestamptz '2026-01-02 00:00:00+00',
           timestamptz '2026-01-04 00:00:00+00', 'season_10'))
          t(live_event_id, event_name, starts_at_utc, ends_at_utc, season_id)
        """
    )
    connection.close()
    return db


def rows_of(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


AS_OF = datetime(2026, 1, 5, tzinfo=UTC)


def test_segments_are_summed_and_the_grid_is_complete(tmp_path: Path) -> None:
    out = tmp_path / "out"
    export(build_db(tmp_path), ["platform", "acquisition_channel"], AS_OF, out)
    rows = rows_of(out / "kpi_daily.csv")
    got = {
        (r["metric_date"], r["platform"], r["acquisition_channel"], r["kpi_id"]): r for r in rows
    }

    # 4 dates (as-of is the 5th, so the grid ends on the 4th) x 2 platforms x 2 channels x 10 KPIs
    assert len(rows) == 4 * 2 * 2 * len(KPIS)
    assert list(rows[0]) == [
        "metric_date", "platform", "acquisition_channel", "kpi_id", "numerator", "denominator"
    ]
    cell = {k: (v["numerator"], v["denominator"]) for k, v in got.items()}
    day, key = "2026-01-01", ("android", "organic")
    # two countries summed: counts, rates as sums of numerators and denominators
    assert cell[(day, *key, "dau")] == ("4", "")
    assert cell[(day, *key, "d7_retention")] == ("1", "3")
    assert cell[(day, *key, "net_revenue_usd")] == ("20", "")  # 9.99 + 10.01, no trailing zeros
    assert cell[(day, *key, "arpdau")] == ("20", "4")
    # a rate numerator derived from a ratio: round(1.5*3) + round(2.0*1)
    assert cell[(day, *key, "session_frequency")] == ("7", "4")
    assert cell[(day, *key, "event_participation_rate")] == ("1", "4")
    assert cell[(day, *key, "alliance_adoption_rate")] == ("1", "4")
    # a segment with nothing that day holds zeros, and a rate's denominator is zero
    assert cell[(day, "ios", "organic", "dau")] == ("0", "")
    assert cell[(day, "ios", "organic", "d1_retention")] == ("0", "0")
    # a null ratio (no active player) is zero players, not a missing row
    assert cell[("2026-01-04", "ios", "paid_search", "session_frequency")] == ("0", "0")
    # the second day has no row in the mart at all and is still there
    assert cell[("2026-01-02", "android", "organic", "dau")] == ("0", "")


def test_the_as_of_date_is_not_exported_and_the_files_are_hashed(tmp_path: Path) -> None:
    out = tmp_path / "made" / "on" / "demand" / "out"  # the folder and its parents are made
    before = Path.cwd()
    manifest = export(build_db(tmp_path), ["platform"], AS_OF, out)
    assert Path.cwd() == before  # the export runs from the database's folder and comes back
    dates = {r["metric_date"] for r in rows_of(out / "kpi_daily.csv")}
    assert max(dates) == "2026-01-04"  # a day is complete only when the as-of date has begun

    # a second export into the same folder changes no byte
    written = (out / "kpi_daily.csv").read_bytes()
    export(tmp_path / "game_analytics" / "dev.duckdb", ["platform"], AS_OF, out)
    assert (out / "kpi_daily.csv").read_bytes() == written
    assert json.loads((out / "manifest.json").read_text()) == manifest
    assert manifest["exported_at_utc"] == "2026-01-05T00:00:00Z"
    for name, entry in manifest["files"].items():
        assert entry["sha256"] == hashlib.sha256((out / name).read_bytes()).hexdigest()
    assert manifest["files"]["kpi_daily.csv"]["rows"] == len(rows_of(out / "kpi_daily.csv"))


@pytest.mark.parametrize("zone", ["Asia/Kolkata", "America/Los_Angeles"])
def test_the_machines_time_zone_changes_no_byte(tmp_path: Path, zone: str) -> None:
    db = build_db(tmp_path)
    here = tmp_path / "here"
    export(db, ["platform"], AS_OF, here)
    there = tmp_path / "there"
    completed = subprocess.run(
        [sys.executable, "-m", "analytics_lab.export_release", "--db", str(db),
         "--scenario", "live_strategy", "--segments", "platform",
         "--as-of", "2026-01-05T00:00:00Z", "--out", str(there)],
        capture_output=True, text=True, check=False, cwd=LAB, env={**os.environ, "TZ": zone},
    )
    assert completed.returncode == 0, completed.stderr
    for name in sorted(p.name for p in here.iterdir()):
        assert (there / name).read_bytes() == (here / name).read_bytes(), name


def test_the_calendar_holds_releases_inside_the_data_and_not_the_starting_configuration(
    tmp_path: Path,
) -> None:
    out = tmp_path / "out"
    export(build_db(tmp_path), ["platform"], AS_OF, out)
    calendar = rows_of(out / "release_calendar.csv")
    found = [(r["release_id"], r["released_at_utc"], r["kind"], r["ends_at_utc"]) for r in calendar]
    assert found == [
        ("live_event_001", "2026-01-02T00:00:00Z", "live_event", "2026-01-04T00:00:00Z"),
        ("config_002", "2026-01-03T12:00:00Z", "config", ""),
    ]
    assert {r["holdout"] for r in calendar} == {"false"}


def test_the_catalogue_names_the_exported_kpis_and_points_to_a_heading(tmp_path: Path) -> None:
    out = tmp_path / "out"
    export(build_db(tmp_path), ["platform", "acquisition_channel"], AS_OF, out)
    catalogue = yaml.safe_load((out / "kpi_catalogue.yaml").read_text())
    assert catalogue["segments"] == ["platform", "acquisition_channel"]
    assert [k["id"] for k in catalogue["kpis"]] == [k.id for k in KPIS]
    exported = {r["kpi_id"] for r in rows_of(out / "kpi_daily.csv")}
    assert exported == {k["id"] for k in catalogue["kpis"]}

    document = (LAB.parent / METRICS_DOC).read_text()
    headings = {anchor(h) for h in re.findall(r"^## (.+)$", document, flags=re.M)}
    for kpi in catalogue["kpis"]:
        path, _, fragment = kpi["governed_reference"].partition("#")
        assert path == METRICS_DOC and fragment in headings, kpi["id"]
    # the defaults are the eight of the design, and rates carry a denominator in the data
    assert sorted(k["id"] for k in catalogue["kpis"] if k["default"]) == sorted(
        ["dau", "new_installs", "d1_retention", "d7_retention", "session_frequency",
         "payer_conversion", "arpdau", "net_revenue_usd"]
    )


@pytest.mark.parametrize(
    "argv",
    [
        ["--segments", "country_code,platform,nope"],
        ["--segments", "platform,platform"],
        ["--as-of", "2026-01-05T00:00:00+01:00"],
    ],
)
def test_arguments_that_would_write_a_wrong_export_are_refused(
    tmp_path: Path, argv: list[str]
) -> None:
    base = ["--db", str(build_db(tmp_path)), "--scenario", "live_strategy",
            "--segments", "platform", "--as-of", "2026-01-05T00:00:00Z",
            "--out", str(tmp_path / "out")]
    for flag, value in zip(argv[::2], argv[1::2], strict=True):
        base[base.index(flag) + 1] = value
    with pytest.raises(ValueError):
        export_release.main(base)
    assert not (tmp_path / "out").exists()


DEV_DB = LAB / "game_analytics" / "dev.duckdb"


def _has_live_strategy_mart() -> bool:
    if not DEV_DB.exists():
        return False
    connection = duckdb.connect(str(DEV_DB), read_only=True)
    try:
        return bool(
            connection.sql(
                "select 1 from information_schema.tables"
                " where table_name = 'mart_live_strategy__daily_kpis'"
            ).fetchall()
        )
    finally:
        connection.close()


@pytest.mark.skipif(
    not _has_live_strategy_mart(),
    reason="needs the live-strategy build (scripts/validation/run_live_strategy_checks.sh)",
)
def test_the_committed_fixture_is_what_the_exporter_writes(tmp_path: Path) -> None:
    """Byte for byte, on the build of seed 42, scale 1000 and 180 days. It runs in the
    live-strategy job, after dbt has built the mart; in the shared job there is no build."""
    out = tmp_path / "out"
    completed = subprocess.run(
        [sys.executable, "-m", "analytics_lab.export_release", "--db", str(DEV_DB),
         "--scenario", "live_strategy", "--segments", "platform,acquisition_channel",
         "--as-of", "2026-06-30T00:00:00Z", "--out", str(out)],
        capture_output=True, text=True, check=False, cwd=LAB,
    )
    assert completed.returncode == 0, completed.stderr
    for name in ("kpi_catalogue.yaml", "kpi_daily.csv", "manifest.json", "release_calendar.csv"):
        assert (out / name).read_bytes() == (FIXTURE / name).read_bytes(), name
