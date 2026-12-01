"""The release export reader: what it reads, what it refuses, and what it leaves to the rules."""

import csv
import hashlib
import json
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from referee.release_data import (
    ReleaseDataError,
    daily_totals,
    load_release_export,
)

FIXTURE = Path(__file__).parent / "data" / "live_strategy_release_1000"

CATALOGUE = """\
segments: [platform, channel]
kpis:
  - {id: dau, title: DAU, kind: count, direction_of_good: increase, maturity_days: 0,
     signed: false, default: true, governed_reference: docs/dau.md}
  - {id: revenue, title: Revenue, kind: count, direction_of_good: increase, maturity_days: 0,
     signed: true, default: true, governed_reference: docs/revenue.md}
  - {id: d7, title: D7, kind: rate, direction_of_good: increase, maturity_days: 7,
     signed: false, default: false, governed_reference: docs/d7.md}
"""
DAILY = """\
metric_date,platform,channel,kpi_id,numerator,denominator
2026-04-01,ios,organic,dau,3,
2026-04-01,android,organic,dau,4,
2026-04-01,android,paid,dau,5,
2026-04-01,android,organic,d7,1,2
2026-04-01,android,paid,d7,0,0
2026-04-02,android,organic,dau,6,
2026-04-02,ios,organic,revenue,-2.5,
"""
CALENDAR = """\
release_id,title,released_at_utc,kind,ends_at_utc,holdout,scope
late,Later,2026-04-05T10:00:00Z,config,,false,all players
event,"An event, with a comma",2026-04-01T00:00:00Z,live_event,2026-04-09T00:00:00Z,true,"EU, US"
"""


def write(folder: Path, **files: str) -> Path:
    """An export in `folder`; a name given as None is left out, a text replaces the default."""
    texts = {
        "kpi_catalogue.yaml": CATALOGUE,
        "kpi_daily.csv": DAILY,
        "release_calendar.csv": CALENDAR,
    } | {k.replace("__", "."): v for k, v in files.items()}
    folder.mkdir(exist_ok=True)
    for name, text in texts.items():
        if text is not None:
            (folder / name).write_text(text, encoding="utf-8", newline="")
    return folder


def problems_of(folder: Path) -> tuple[str, ...]:
    with pytest.raises(ReleaseDataError) as caught:
        load_release_export(folder)
    return caught.value.problems


# --- The committed lab export ---------------------------------------------------------------


def test_the_lab_export_reads_whole_and_its_hashes_are_the_manifests() -> None:
    export = load_release_export(FIXTURE)
    manifest = json.loads((FIXTURE / "manifest.json").read_text())

    assert len(export.rows) == 10_800 and len(export.kpis) == 10 and not export.defects
    assert [r.release_id for r in export.calendar] == [
        "live_event_001",
        "config_002",
        "live_event_002",
        "config_003",
        "config_004",
    ]
    assert export.exported_at == datetime(2026, 6, 30, tzinfo=UTC)
    assert export.data_segments == export.segments == ("platform", "acquisition_channel")
    assert dict(export.hashes) == {n: e["sha256"] for n, e in manifest["files"].items()}
    assert (
        export.hashes["kpi_daily.csv"]
        == hashlib.sha256((FIXTURE / "kpi_daily.csv").read_bytes()).hexdigest()
    )


def test_a_total_is_the_sum_of_the_csv_whatever_the_segments() -> None:
    """Reference values taken from the file with the csv module, not from the reader."""
    with (FIXTURE / "kpi_daily.csv").open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    export = load_release_export(FIXTURE)

    def expected(kpi: str, day: str, **segment: str) -> tuple[float, float | None]:
        mine = [
            r
            for r in rows
            if r["kpi_id"] == kpi
            and r["metric_date"] == day
            and all(r[k] == v for k, v in segment.items())
        ]
        denominators = [r["denominator"] for r in mine]
        return (
            sum(float(r["numerator"]) for r in mine),
            sum(float(d) for d in denominators) if denominators[0] else None,
        )

    day = date(2026, 4, 3)
    assert daily_totals(export, "dau")[(day,)] == expected("dau", "2026-04-03")
    assert daily_totals(export, "d7_retention")[(day,)] == expected("d7_retention", "2026-04-03")
    assert daily_totals(export, "net_revenue_usd", by="platform")[(day, "ios")] == expected(
        "net_revenue_usd", "2026-04-03", platform="ios"
    )
    assert expected("d7_retention", "2026-04-03")[1] > 0  # the check is not vacuous


# --- What a small export is read as ----------------------------------------------------------


def test_segments_are_summed_a_rate_by_numerator_and_denominator(tmp_path: Path) -> None:
    export = load_release_export(write(tmp_path / "e"))

    assert daily_totals(export, "dau") == {
        (date(2026, 4, 1),): (12.0, None),
        (date(2026, 4, 2),): (6.0, None),
    }
    assert daily_totals(export, "d7") == {(date(2026, 4, 1),): (1.0, 2.0)}
    assert daily_totals(export, "dau", by="channel")[(date(2026, 4, 1), "paid")] == (5.0, None)
    assert [(r.release_id, r.holdout, r.scope, r.ends_at is None) for r in export.calendar] == [
        ("event", True, "EU, US", False),
        ("late", False, "all players", True),
    ]
    assert export.exported_at is None and export.defects == {}


# --- What it refuses -------------------------------------------------------------------------


def bad_daily(old: str, new: str) -> dict[str, str]:
    assert old in DAILY
    return {"kpi_daily__csv": DAILY.replace(old, new, 1)}


def bad_catalogue(old: str, new: str) -> dict[str, str]:
    assert old in CATALOGUE
    return {"kpi_catalogue__yaml": CATALOGUE.replace(old, new, 1)}


def bad_calendar(old: str, new: str) -> dict[str, str]:
    assert old in CALENDAR
    return {"release_calendar__csv": CALENDAR.replace(old, new, 1)}


@pytest.mark.parametrize(
    ("files", "fragment"),
    [
        ({"kpi_daily__csv": None}, "kpi_daily.csv: the file is missing"),
        ({"release_calendar__csv": None}, "release_calendar.csv: the file is missing"),
        ({"kpi_catalogue__yaml": None}, "kpi_catalogue.yaml: the file is missing"),
        ({"kpi_daily__csv": ""}, "kpi_daily.csv: the file is empty"),
        ({"kpi_daily__csv": DAILY.replace("kpi_id,", "")}, "missing required columns ['kpi_id']"),
        ({"kpi_daily__csv": DAILY.replace("platform", "channel", 1)}, "repeated column names"),
        (
            bad_daily("2026-04-02,android", "04/02/2026,android"),
            "kpi_daily.csv:7: column 'metric_date'",
        ),
        (bad_daily("2026-04-01,ios", "2026-02-30,ios"), "kpi_daily.csv:2: column 'metric_date'"),
        (
            bad_daily("android,paid,dau", "android,paid,mau"),
            "kpi_daily.csv:4: column 'kpi_id': 'mau'",
        ),
        (
            bad_daily("ios,organic,dau", ",organic,dau"),
            "kpi_daily.csv:2: column 'platform': must not",
        ),
        (
            bad_daily("2026-04-01,android,paid,dau,5,", "2026-04-01,android,paid,dau,5,,9"),
            "kpi_daily.csv:4: the row has more fields",
        ),
        (
            bad_daily("2026-04-01,android,paid,dau,5,\n", "2026-04-01,android,paid,dau\n"),
            "kpi_daily.csv:4: the row has fewer fields",
        ),
        (
            bad_daily("2026-04-01,android,organic,dau,4,", "2026-04-01,ios,organic,dau,4,"),
            "kpi_daily.csv:3: the row repeats line 2",
        ),
        ({"kpi_daily__csv": DAILY[:-9]}, "the file ends in the middle of a row"),
        ({"kpi_daily__csv": DAILY.replace("\n", '\n"', 1)}, "kpi_daily.csv:8: not readable as CSV"),
        (
            bad_catalogue("kind: rate", "kind: ratio"),
            "kpi_catalogue.yaml: kpis[2].kind: must be one of",
        ),
        (
            bad_catalogue("id: d7,", "id: dau,"),
            "kpi_catalogue.yaml: kpis: id 'dau' is used 2 times",
        ),
        (bad_catalogue("id: d7,", "id: D7,"), "kpis[2].id: must match"),
        (
            bad_catalogue("maturity_days: 7", "maturity_days: -1"),
            "kpis[2].maturity_days: must be >= 0",
        ),
        (bad_catalogue("segments: [platform, channel]", "segments: []"), "segments: must name"),
        (bad_catalogue("signed: false, default: false", "signed: false, default: 1"), "default"),
        (bad_catalogue("  - {id: dau", "  - {id: dau, extra: 1"), "unknown key 'extra'"),
        ({"kpi_catalogue__yaml": "kpis: []\nsegments: [a]\nkpis: []\n"}, "duplicate key 'kpis'"),
        ({"kpi_catalogue__yaml": "- not\n- a mapping\n"}, "kpi_catalogue.yaml: must be a mapping"),
        (
            {"kpi_catalogue__yaml": CATALOGUE + "extra: 1\n"},
            "kpi_catalogue.yaml: spec: unknown key 'extra'",
        ),
        (
            bad_calendar("2026-04-05T10:00:00Z", "2026-04-05T10:00:00"),
            "release_calendar.csv:2: column 'released_at_utc'",
        ),
        (bad_calendar("2026-04-05T10:00:00Z", "2026-04-05T10:00:00+02:00"), "must be in UTC"),
        (
            bad_calendar("2026-04-09T00:00:00Z", "2026-03-09T00:00:00Z"),
            "'ends_at_utc': must be after",
        ),
        (
            bad_calendar("2026-04-09T00:00:00Z", "2026-04-01T00:00:00Z"),  # ends when it starts
            "'ends_at_utc': must be after",
        ),
        (bad_calendar(",true,", ",yes,"), "release_calendar.csv:3: column 'holdout'"),
        (bad_calendar(",config,", ",deploy,"), "release_calendar.csv:2: column 'kind'"),
        (bad_calendar("late,Later", "event,Later"), "'release_id': 'event' is also on line 2"),
        (bad_calendar("all players", " "), "column 'scope': must not be empty"),
        ({"manifest__json": "{"}, "manifest.json: not valid JSON"),
        ({"manifest__json": '{"a": 1, "a": 2}'}, "is given more than once"),
        (
            {"manifest__json": '{"exported_at_utc": "2026-04-30"}'},
            "'exported_at_utc': must carry a UTC offset",
        ),
        ({"manifest__json": '{"exported_at_utc": 7}'}, "'exported_at_utc': must be an ISO 8601"),
        (
            {"manifest__json": '{"files": {"kpi_daily.csv": {"sha256": "00"}}}'},
            "does not match the manifest's sha256",
        ),
        (
            {"manifest__json": '{"files": {"kpi_daily.csv": {"rows": 3}}}'},
            "the manifest says 3 rows, the file holds 7",
        ),
    ],
)
def test_a_file_the_reader_cannot_interpret_is_refused_with_where(
    tmp_path: Path, files: dict[str, str | None], fragment: str
) -> None:
    found = problems_of(write(tmp_path / "e", **files))

    assert any(fragment in problem for problem in found), found


def test_every_problem_of_every_file_is_listed_and_counted(tmp_path: Path) -> None:
    folder = write(
        tmp_path / "e",
        kpi_daily__csv=DAILY.replace("2026-04-02,android", "x,android").replace("dau,5", "mau,5"),
        release_calendar__csv=CALENDAR.replace("false", "no"),
        manifest__json="[]",
    )
    with pytest.raises(ReleaseDataError) as caught:
        load_release_export(folder)

    assert caught.value.total == len(caught.value.problems) == 4
    assert str(caught.value).startswith("the release export has 4 problems; first: ")


def test_a_folder_that_is_not_one_is_refused(tmp_path: Path) -> None:
    (tmp_path / "file").write_text("x")
    assert problems_of(tmp_path / "missing")[0].endswith("is not a directory")
    assert problems_of(tmp_path / "file")[0].endswith("is not a directory")


# --- What it keeps for the rules -------------------------------------------------------------


@pytest.mark.parametrize(
    ("daily", "fragment"),
    [
        ("2026-04-03,ios,organic,dau,-3,", "'numerator': dau is not signed"),
        ("2026-04-03,ios,organic,dau,nan,", "'numerator': must be a finite number, got 'nan'"),
        ("2026-04-03,ios,organic,dau,inf,", "must be a finite number, got 'inf'"),
        ("2026-04-03,ios,organic,dau,three,", "must be a finite number, got 'three'"),
        ("2026-04-03,ios,organic,dau,,", "must be a finite number, got ''"),
        ("2026-04-03,ios,organic,dau,3,7", "dau is a count and has no denominator"),
        ("2026-04-03,ios,organic,d7,1,", "d7 is a rate and needs a finite denominator, got ''"),
        ("2026-04-03,ios,organic,d7,1,inf", "needs a finite denominator, got 'inf'"),
        ("2026-04-03,ios,organic,d7,1,-2", "'denominator': must not be negative"),
    ],
)
def test_a_value_the_catalogue_does_not_allow_is_a_defect_of_its_kpi_not_a_refusal(
    tmp_path: Path, daily: str, fragment: str
) -> None:
    folder = write(tmp_path / "e", kpi_daily__csv=DAILY + daily + "\n")
    export = load_release_export(folder)

    kpi = daily.split(",")[3]
    assert [d for d in export.defects[kpi] if fragment in d and d.startswith("kpi_daily.csv:9:")]
    assert set(export.defects) == {kpi}  # the other KPIs are not blamed


def test_values_the_catalogue_allows_are_not_defects(tmp_path: Path) -> None:
    """A negative value of a signed KPI, a zero denominator and a zero numerator."""
    export = load_release_export(write(tmp_path / "e"))

    assert export.defects == {}
    assert any(r.kpi_id == "revenue" and r.numerator == -2.5 for r in export.rows)
    assert any(r.kpi_id == "d7" and r.denominator == 0 for r in export.rows)


def test_the_same_files_read_twice_are_the_same_export(tmp_path: Path) -> None:
    folder = write(tmp_path / "e")
    assert load_release_export(folder) == load_release_export(folder)
