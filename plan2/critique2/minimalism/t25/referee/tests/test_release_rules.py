"""The REL rules, each both ways, and what the review derives from them: states and a verdict."""

from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest
from release_helpers import CATALOGUE, DAY0, export, spec

from referee.loader import load_release_spec
from referee.release_data import daily_totals, load_release_export
from referee.release_methods import mix_components
from referee.release_review import review_release
from referee.rules.release import RELEASE_RULES

AS_OF = datetime(2026, 6, 30, tzinfo=UTC)
FIXTURE = Path(__file__).parent / "data" / "live_strategy_release_1000"
EXAMPLE = Path(__file__).parent.parent / "examples" / "season-11-update.yaml"


def run(tmp_path: Path, release_spec=None, as_of=AS_OF, **kwargs):
    folder = export(tmp_path / "export", **kwargs)
    return review_release(release_spec or spec(), load_release_export(folder), as_of)


def finding(review, rule_id):
    return next((f for f in review.findings if f.rule_id == rule_id), None)


def state(review, kpi):
    return next(s.state for s in review.states if s.id == kpi)


def test_a_quiet_release_is_clear_and_every_rule_ran(tmp_path: Path) -> None:
    review = run(tmp_path)

    assert review.verdict == "clear" and review.findings == ()
    assert review.rules_run == tuple(sorted(rule.id for rule in RELEASE_RULES))
    assert {s.state for s in review.states} == {"as_expected"}
    assert [s.id for s in review.states] == ["dau", "arpdau", "d7"]  # the catalogue's defaults


def test_the_rules_are_documented_with_text_and_a_unique_id() -> None:
    ids = [rule.id for rule in RELEASE_RULES]
    assert ids == sorted(set(ids))
    for rule in RELEASE_RULES:
        assert rule.why_it_matters and rule.remediation and rule.fires_when


# --- Data fit: a blocker names the KPIs it stops ------------------------------------------------


@pytest.mark.parametrize(
    ("release_id", "days", "problem"),
    [
        ("elsewhere", 120, "not_in_calendar"),
        ("rel_1", 40, "day0_outside_data"),  # the data ends before the release
        ("rel_1", 60, "no_post_day"),  # the data ends on day 0
    ],
)
def test_a_release_that_cannot_be_placed_stops_the_review(
    tmp_path: Path, release_id: str, days: int, problem: str
) -> None:
    review = run(tmp_path, spec(release={"release_id": release_id}), days=days)

    assert finding(review, "REL-001").evidence["problem"] == problem
    assert review.verdict == "invalid"
    assert {s.state for s in review.states} == {"not_readable"}
    assert [f.rule_id for f in review.findings] == ["REL-001"]


def test_a_day_the_data_lacks_blocks_that_kpi_and_only_that_kpi(tmp_path: Path) -> None:
    gone = DAY0 + timedelta(days=5)
    review = run(tmp_path, drop=lambda day, cell, kpi: day == gone and kpi == "dau")

    entry = finding(review, "REL-002").evidence["kpis"]
    assert [(e["kpi"], e["days_missing"], e["first_missing"]) for e in entry] == [
        ("dau", 1, [gone.isoformat()])
    ]
    assert (state(review, "dau"), state(review, "arpdau")) == ("not_readable", "as_expected")
    assert review.verdict == "invalid"


def test_a_segment_combination_missing_on_a_day_is_a_gap(tmp_path: Path) -> None:
    review = run(
        tmp_path,
        drop=lambda day, cell, kpi: (
            day == DAY0 - timedelta(days=3) and cell == ("b", "y") and kpi == "arpdau"
        ),
    )

    assert [e["kpi"] for e in finding(review, "REL-002").evidence["kpis"]] == ["arpdau"]


def test_a_baseline_the_data_does_not_reach_is_a_gap(tmp_path: Path) -> None:
    """The data starts 59 days before day 0; a 63-day baseline reaches four days before it."""
    review = run(tmp_path, spec(pre_period_days=63))

    gaps = finding(review, "REL-002").evidence["kpis"][0]
    assert gaps["days_missing"] == 4 and review.verdict == "invalid"


def test_a_rate_day_with_nobody_eligible_has_no_value(tmp_path: Path) -> None:
    folder = export(tmp_path / "export")
    lines = (folder / "kpi_daily.csv").read_text().splitlines()
    day = (DAY0 - timedelta(days=10)).isoformat()
    lines = [
        (
            ",".join([*line.split(",")[:4], "0", "0"])
            if line.startswith(day) and ",d7," in line
            else line
        )
        for line in lines
    ]
    (folder / "kpi_daily.csv").write_text("\n".join(lines) + "\n")

    review = review_release(spec(), load_release_export(folder), AS_OF)

    assert [e["kpi"] for e in finding(review, "REL-002").evidence["kpis"]] == ["d7"]


@pytest.mark.parametrize(
    ("changes", "kpi", "fragment"),
    [
        ({"kpis": {"defaults": True, "include": ["nope"], "exclude": []}}, "nope", "catalogue"),
        ({}, "arpdau", "finite"),  # given a defect below
        ({}, "dau", "not signed"),
    ],
)
def test_a_kpi_the_export_cannot_give_is_blocked(
    tmp_path: Path, changes: dict, kpi: str, fragment: str
) -> None:
    defects = {("arpdau", DAY0 - timedelta(days=4)): "nan", ("dau", DAY0 + timedelta(days=2)): "-3"}
    review = run(tmp_path, spec(**changes), defects=defects)

    blocked = {e["kpi"]: e["problem"] for e in finding(review, "REL-003").evidence["kpis"]}
    assert fragment in blocked[kpi] and state(review, kpi) == "not_readable"
    assert review.verdict == "invalid"


def test_a_catalogue_kpi_with_no_rows_is_blocked_when_selected(tmp_path: Path) -> None:
    review = run(
        tmp_path,
        spec(kpis={"defaults": True, "include": ["latency"], "exclude": []}),
        drop=lambda day, cell, kpi: kpi == "latency",
    )

    assert "no row" in finding(review, "REL-003").evidence["kpis"][0]["problem"]
    review = run(tmp_path / "again", drop=lambda day, cell, kpi: kpi == "latency")
    assert finding(review, "REL-003") is None  # not selected, not asked


def test_a_segment_the_spec_names_must_be_in_the_data_and_the_catalogue(tmp_path: Path) -> None:
    review = run(tmp_path, spec(segments=["platform", "region"]))

    assert finding(review, "REL-004").evidence["segments_named"] == ["'region'"]
    assert review.verdict == "invalid"
    assert finding(run(tmp_path / "ok", spec(segments=["platform"])), "REL-004") is None


@pytest.mark.parametrize(
    ("kwargs", "as_of", "kpi", "fragment"),
    [
        ({"zero": ("arpdau",)}, AS_OF, "arpdau", "not positive"),
        ({}, None, "d7", "not known"),  # a cohort KPI needs the time of the export
    ],
)
def test_a_kpi_that_cannot_be_read_as_a_relative_change_is_left_out_without_invalidating(
    tmp_path: Path, kwargs: dict, as_of, kpi: str, fragment: str
) -> None:
    review = run(tmp_path, as_of=as_of, exported_at=None, **kwargs)

    entry = next(e for e in finding(review, "REL-005").evidence["kpis"] if e["kpi"] == kpi)
    assert fragment in entry["problem"] and state(review, kpi) == "not_readable"
    assert review.verdict == "clear" and finding(review, "REL-005").severity == "warning"


# --- The calendar -------------------------------------------------------------------------------


def calendar_row(release_id: str, at: str, ends: str = "", kind: str = "config") -> list[str]:
    return [release_id, release_id, at, kind, ends, "false", "all"]


@pytest.mark.parametrize(
    ("row", "where"),
    [
        (calendar_row("early", "2026-01-20T10:00:00Z"), "pre"),
        (calendar_row("same_day", "2026-03-01T12:00:00Z"), "day0"),
        (calendar_row("later", "2026-03-20T00:00:00Z"), "post"),
        (calendar_row("last_second", "2026-03-29T23:59:59Z"), "post"),  # the horizon's last second
        (calendar_row("first_instant", "2026-01-04T00:00:00Z"), "pre"),  # the baseline's first
        (
            calendar_row("touches", "2025-12-01T00:00:00Z", "2026-01-04T00:00:00Z", "live_event"),
            "pre, reaching the release",
        ),  # ends exactly when the baseline starts
        (
            calendar_row("long", "2025-12-01T00:00:00Z", "2026-02-01T00:00:00Z", "live_event"),
            "pre, reaching the release",
        ),
    ],
)
def test_another_release_inside_a_window_is_listed_where_it_falls(
    tmp_path: Path, row: list, where: str
) -> None:
    review = run(tmp_path, calendar=[row])

    found = finding(review, "REL-010").evidence
    assert [(r["release_id"], r["where"]) for r in found["others"]] == [(row[0], where)]
    assert state(review, "dau") == "as_expected"  # a warning about the window, not about a KPI


@pytest.mark.parametrize(
    "row",
    [
        calendar_row("before", "2025-12-31T23:59:59Z"),  # before the baseline starts
        calendar_row("after", "2026-03-30T00:00:00Z"),  # after the last day of the horizon
        calendar_row("twin", "2026-03-01T00:00:00Z"),  # the same instant: the same change
        calendar_row("horizon_edge", "2026-03-30T00:00:00Z"),  # the first instant after the horizon
        calendar_row("ended", "2025-11-01T00:00:00Z", "2025-12-31T00:00:00Z", "live_event"),
    ],
)
def test_a_release_outside_the_windows_or_at_the_same_instant_is_not_a_confounder(
    tmp_path: Path, row: list
) -> None:
    assert finding(run(tmp_path, calendar=[row]), "REL-010") is None


# --- What moved ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("change", "rule_state", "kpi_state", "severity"),
    [
        (-0.20, "shown", "breach", "blocker"),
        (-0.052, "possible", "watch", "warning"),
        (-0.03, None, "watch", None),  # within the tolerance; REL-012 still sees it
        (0.20, None, "as_expected", None),  # a rise is not harmful
    ],
)
def test_a_guardrail_beyond_its_tolerance_is_shown_or_possible(
    tmp_path: Path, change: float, rule_state, kpi_state: str, severity
) -> None:
    review = run(tmp_path, change={"dau": change})

    found = finding(review, "REL-011")
    if rule_state is None:
        assert found is None
    else:
        assert (found.evidence["kpis"][0]["state"], found.severity) == (rule_state, severity)
        assert [e["kpi"] for e in found.evidence["kpis"]] == ["dau"]  # d7 and arpdau have none
    assert state(review, "dau") == kpi_state
    assert (
        review.verdict == {"breach": "breach", "watch": "watch", "as_expected": "clear"}[kpi_state]
    )


def test_a_kpi_without_a_registered_tolerance_can_never_be_a_breach(tmp_path: Path) -> None:
    review = run(tmp_path, change={"arpdau": -0.5})

    assert finding(review, "REL-011") is None
    assert state(review, "arpdau") == "watch"  # the band still sees it, as a warning
    assert review.verdict == "watch" and finding(review, "REL-012").severity == "warning"


def test_a_point_within_the_tolerance_whose_interval_reaches_beyond_it_is_recorded_not_flagged(
    tmp_path: Path,
) -> None:
    review = run(
        tmp_path,
        spec(guardrails=[{"kpi": "dau", "tolerance_relative": 0.03}]),
        change={"dau": -0.02},
        noise=0.05,
    )

    assert finding(review, "REL-011") is None and state(review, "dau") == "as_expected"


def test_days_outside_the_band_for_most_of_the_last_week_are_a_signal(tmp_path: Path) -> None:
    late = DAY0 + timedelta(days=22)
    review = run(
        tmp_path,
        spec(guardrails=[{"kpi": "dau", "tolerance_relative": 0.5}]),
        change={"dau": -0.25},
        change_from=late,
    )

    found = finding(review, "REL-012")
    assert found.severity == "warning" and found.evidence["kpis"][0]["kpi"] == "dau"
    assert found.evidence["kpis"][0]["outside_days"] >= 5
    assert state(review, "dau") == "watch" and review.verdict == "watch"
    assert finding(run(tmp_path / "up", change={"dau": 0.3}, change_from=late), "REL-012") is None


def test_a_mix_shift_is_found_and_no_shift_is_not(tmp_path: Path) -> None:
    shifted = run(tmp_path, spec(segments=["platform", "channel"]), mix_shift=True)

    kpis = {e["kpi"]: e for e in finding(shifted, "REL-013").evidence["kpis"]}
    assert set(kpis) == {"arpdau", "d7"} and kpis["d7"]["mix"] != 0
    assert abs(kpis["d7"]["mix"]) >= abs(kpis["d7"]["within"])
    assert (
        finding(run(tmp_path / "flat", spec(segments=["platform", "channel"])), "REL-013") is None
    )
    assert finding(run(tmp_path / "unasked", mix_shift=True), "REL-013") is None  # no segments


@pytest.mark.parametrize(
    ("expectation", "change", "fires", "also"),
    [
        ({"kpi": "arpdau", "direction": "increase", "size_relative": 0.05}, -0.20, "REL-014", None),
        ({"kpi": "arpdau", "direction": "decrease", "size_relative": 0.05}, 0.20, "REL-014", None),
        ({"kpi": "arpdau", "direction": "increase", "size_relative": 0.05}, 0.20, None, None),
        ({"kpi": "arpdau", "direction": "increase", "size_relative": 0.10}, 0.07, "REL-015", None),
        ({"kpi": "arpdau", "direction": "increase", "size_relative": 0.05}, 0.004, "REL-015", None),
        ({"kpi": "arpdau", "direction": "increase"}, 0.004, "REL-015", None),
        ({"kpi": "arpdau", "direction": "decrease", "size_relative": 0.05}, -0.20, None, None),
    ],
)
def test_the_registered_expectation_is_read_against_the_interval(
    tmp_path: Path, expectation: dict, change: float, fires, also
) -> None:
    review = run(tmp_path, spec(expectation=expectation), change={"arpdau": change}, noise=0.02)

    got = {r for r in ("REL-014", "REL-015") if finding(review, r)}
    assert got == ({fires} if fires else set())
    assert (finding(review, "REL-014") is None) or state(review, "arpdau") == "watch"


def test_days_not_yet_final_are_left_out_and_dated(tmp_path: Path) -> None:
    as_of = datetime.combine(DAY0 + timedelta(days=20), datetime.min.time(), UTC)
    review = run(tmp_path, as_of=as_of)

    d7 = finding(review, "REL-016").evidence["kpis"]
    assert [e["kpi"] for e in d7] == ["d7"] and d7[0]["days_left_out"] == 7
    assert d7[0]["first_left_out"] == (DAY0 + timedelta(days=13)).isoformat()
    assert d7[0]["readable_from"] == (DAY0 + timedelta(days=21)).isoformat()
    assert d7[0]["all_readable_by"] == (DAY0 + timedelta(days=27)).isoformat()
    assert {e["kpi"] for e in finding(review, "REL-017").evidence["kpis"]} == {
        "dau",
        "arpdau",
        "d7",
    }
    assert finding(run(tmp_path / "full"), "REL-016") is None
    assert finding(run(tmp_path / "full"), "REL-017") is None


def test_a_review_taken_before_any_post_day_is_final_is_too_early(tmp_path: Path) -> None:
    as_of = datetime.combine(DAY0 + timedelta(days=4), datetime.min.time(), UTC)
    review = run(tmp_path, as_of=as_of)

    assert state(review, "d7") == "too_early" and state(review, "dau") == "as_expected"
    only_cohorts = run(
        tmp_path / "c",
        spec(kpis={"defaults": False, "include": ["d7"], "exclude": []}, guardrails=[]),
        as_of=as_of,
    )
    assert only_cohorts.verdict == "too_early"


def test_a_trend_in_the_baseline_is_shown_beside_the_flat_level(tmp_path: Path) -> None:
    review = run(tmp_path, trend_per_week=0.01, noise=0.005)

    entry = {e["kpi"]: e for e in finding(review, "REL-018").evidence["kpis"]}["dau"]
    assert entry["flat_estimate"] > 0.03 > abs(entry["trend_adjusted_estimate"])
    assert finding(run(tmp_path / "flat"), "REL-018") is None


# --- The release's own export -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("as_of", "verdict", "d7_state", "rules"),
    [
        (None, "breach", "breach", ["REL-005", "REL-010", "REL-011", "REL-013", "REL-015"]),
        (
            datetime(2026, 4, 30, tzinfo=UTC),
            "watch",
            "watch",
            ["REL-005", "REL-010", "REL-011", "REL-013", "REL-015", "REL-016", "REL-017"],
        ),
    ],
)
def test_the_labs_season_update_is_reviewed(
    as_of, verdict: str, d7_state: str, rules: list
) -> None:
    review = review_release(load_release_spec(EXAMPLE), load_release_export(FIXTURE), as_of)

    assert review.verdict == verdict and state(review, "d7_retention") == d7_state
    assert sorted(f.rule_id for f in review.findings) == rules
    assert {s.id for s in review.states if s.state == "not_readable"} == {
        "d1_retention",
        "payer_conversion",
        "event_participation_rate",
    }  # a baseline of zero, as the export's PROVENANCE says


def test_the_catalogue_of_the_helpers_is_the_one_the_tests_assume() -> None:
    assert [k["id"] for k in CATALOGUE["kpis"] if k["default"]] == ["dau", "arpdau", "d7"]
    assert isinstance(DAY0, date)


def test_the_mix_of_the_labs_d7_retention_is_the_labs_own_decomposition() -> None:
    """The lab's memo splits the D7 retention of the install cohorts of the season update by
    acquisition channel (analytics_lab.analysis.live_strategy_retention, on this build: pre
    0.211813, post 0.179916, observed -0.031896, mix -0.017049, within -0.014848, and the post
    rate at the pre mix 0.196965). The exported daily rows, pooled by channel, give the same."""
    export = load_release_export(FIXTURE)
    cut = date(2026, 4, 1)
    totals = daily_totals(export, "d7_retention", by="acquisition_channel")
    channels = sorted({channel for _, channel in totals})

    def window(before: bool) -> list[np.ndarray]:
        picked = [
            [
                sum(v[i] for (d, c), v in totals.items() if c == channel and (d < cut) == before)
                for channel in channels
            ]
            for i in (0, 1)
        ]
        return [np.array(p) for p in picked]

    reading = mix_components(*window(True), *window(False))

    assert reading.pre_rate == pytest.approx(0.211813, abs=5e-7)
    assert reading.post_rate == pytest.approx(0.179916, abs=5e-7)
    assert reading.post_rate - reading.pre_rate == pytest.approx(-0.031896, abs=5e-7)
    assert reading.mix == pytest.approx(-0.017049, abs=5e-7)
    assert reading.within == pytest.approx(-0.014848, abs=5e-7)
    assert reading.standardised == pytest.approx(0.196965, abs=5e-7)


def test_a_look_taken_at_midday_reads_only_the_days_that_have_ended(tmp_path: Path) -> None:
    as_of = datetime.combine(DAY0 + timedelta(days=20), datetime.min.time(), UTC).replace(hour=12)
    review = run(tmp_path, as_of=as_of)
    through = {r.id: r.post_dates[-1] for r in review.context.reads}

    # a day is final one day after it ends plus its maturity; the as-of date itself is not read
    assert through["dau"] == DAY0 + timedelta(days=19)
    assert through["d7"] == DAY0 + timedelta(days=12)


def test_a_kpi_with_no_readable_day_says_when_its_first_post_day_will_be(tmp_path: Path) -> None:
    as_of = datetime.combine(DAY0 + timedelta(days=4), datetime.min.time(), UTC)
    review = run(tmp_path, as_of=as_of)
    d7 = next(r for r in review.context.reads if r.id == "d7")

    assert d7.first_readable_on == DAY0 + timedelta(days=9)  # day 1, its maturity of 7, a day
