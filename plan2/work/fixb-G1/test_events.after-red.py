"""Relations, candidates, the chance count and coverage of a change log.

The case's own files give the relations of its six events: the shares of the scope were summed from
the rows of the breakdown by a script apart from the code, the lags and the overlaps were counted
by hand from the six dates, and the contract gives those of ev5 and the counts of the candidates.
Small tables and logs written here hold what the case cannot reach: a release in the week of the
onset, events that overlap in scope and out of it, the edges of the two windows, the floors of the
share and the days of the chance count, each with its answer worked out by hand. Nothing needs a
network, a key or a model.
"""

import functools
from datetime import date
from fractions import Fraction
from typing import NamedTuple

import pytest

from analyst_iv_diagnose.decompose import AdditiveSplit, additive_splits, analyse
from analyst_iv_diagnose.events import (
    CAVEAT,
    Candidates,
    Relation,
    candidates,
    coverage,
    evidence_level,
    relations,
)
from analyst_iv_diagnose.gates import TABLE_NOT_SHOWN
from analyst_iv_diagnose.header import Header, read_header
from analyst_iv_diagnose.periods import DateRange, Windows, build_windows
from analyst_iv_diagnose.rank import OnsetResult, find_onset
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.changelog import Event, Scope, read_changelog
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

F = Fraction
LAST = date(2026, 11, 29)
WINDOWS = build_windows(
    DateRange(first=date(2026, 11, 23), last=LAST),
    DateRange(first=date(2026, 11, 16), last=date(2026, 11, 22)),
    "week_over_week",
)
DAY_PAIR = build_windows(
    DateRange(first=LAST, last=LAST),
    DateRange(first=date(2026, 11, 22), last=date(2026, 11, 22)),
    "day_vs_week_earlier",
)
NO_ONSET = OnsetResult(onset="none", onset_days=None, days_checked=14)
NOT_LOCATED = OnsetResult(onset="not_located", onset_days=None, days_checked=14)
IOS = (("platform", "iOS"),)
ANDROID = (("platform", "Android"),)
# The words of `onset_series` for a scope that names two dimensions: the total is read instead.
FLAGGED = "all (the scope names more than one dimension, so the total is read)"
# One value a day, base week then current week, for the cells of platform and country: the weekly
# changes are 7 times -20, -10, 0 and 0, so iOS holds all of the net change of -210 and the US 2/3.
CELLS = {
    ("iOS", "US"): (100, 80),
    ("iOS", "ROW"): (50, 40),
    ("Android", "US"): (40, 40),
    ("Android", "ROW"): (10, 10),
}


def onset(day: str) -> OnsetResult:
    first = date.fromisoformat(day)
    return OnsetResult(onset=first, onset_days=(LAST - first).days + 1, days_checked=14)


def event(n: int, start: str, end: str | None = None, scope: tuple = ()) -> Event:
    first = date.fromisoformat(start)
    return Event(
        id=f"ev{n}",
        start=first,
        end=date.fromisoformat(end) if end else first,
        end_given=end is not None,
        kind="release",
        scope=Scope(pairs=scope),
        rollout_share=None,
        text=f"Event {n}",
        name=f"Event {n}",
    )


@functools.cache
def case_header() -> Header:
    header = read_header(file_set("A")["header"].read_text(), source="header.md", flags={}).header
    assert header is not None
    return header


def splits_of(
    cells: dict[tuple[str, ...], tuple[int, int]], dims: tuple[str, ...] = ("platform", "country")
) -> tuple[AdditiveSplit, ...]:
    """The additive splits of a table that holds, for each cell, one value a day: the first in the
    base week and the second in the current week."""
    assert WINDOWS is not None
    lines = ["period," + ",".join(dims) + ",value"]
    for cell, (base, current) in cells.items():
        for window, value in ((WINDOWS.base, base), (WINDOWS.current, current)):
            lines += [f"{day},{','.join(cell)},{value}" for day in window.dates()]
    table = read_table("breakdown.csv", ("\n".join(lines) + "\n").encode())
    data = read_breakdown(table, case_header())
    return additive_splits(data, WINDOWS, aggregation="sum", top=10)


def percent(share: Fraction | None) -> str | None:
    return None if share is None else f"{float(share) * 100:.1f}"


def view(r: Relation):
    return (
        r.series,
        r.onset.onset,
        r.in_window,
        r.lag_start,
        r.lag_end,
        percent(r.scope_share),
        percent(r.scope_share_base),
        r.scope_moved,
        r.overlaps,
        r.overlaps_in_scope,
    )


class Case(NamedTuple):
    events: tuple[Event, ...]
    windows: Windows
    relations: tuple[Relation, ...]
    onsets: dict[str, OnsetResult]


@pytest.fixture(scope="module")
def case() -> Case:
    files = file_set("A")
    header = case_header()
    windows = build_windows(header.current, header.base, header.basis)
    assert windows is not None
    data = read_breakdown(read_table("breakdown.csv", files["breakdown"].read_bytes()), header)
    analysis = analyse(data, windows, header)
    onsets = {
        seg: find_onset(analysis.daily[seg], windows, direction="fall")
        for seg in ("all", "platform=iOS", "platform=Android")
    }
    events = read_changelog(read_table("changelog.csv", files["changelog"].read_bytes()))
    return Case(events, windows, relations(events, windows, analysis.additive, onsets), onsets)


def test_the_relations_of_the_six_events_of_the_case(case):
    nov23, nov25 = date(2026, 11, 23), date(2026, 11, 25)
    # series, onset, in the window, lag from the start and from the end, the scope's share of the
    # net change and of the base in percent, scope moved, overlaps, overlaps in scope. Android has
    # no fall (it rose), so the two Android events hold the scope's figures and no timing.
    assert {r.ev: view(r) for r in case.relations} == {
        "ev1": ("platform=Android", "none", "no", None, None, None, "28.8", "no", None, None),
        "ev2": ("platform=iOS", nov23, "no", 46, 46, "107.5", "71.2", "yes", 3, 2),
        "ev3": ("all", nov25, "no", 34, 23, "100.0", "100.0", "yes", 3, 3),
        "ev4": ("platform=Android", "none", "no", None, None, None, "28.8", "no", None, None),
        "ev5": ("platform=iOS", nov23, "yes", 4, 4, "107.5", "71.2", "yes", 2, 1),
        "ev6": ("all", nov25, "no", -1, -1, "100.0", "100.0", "yes", 2, 2),
    }
    assert [r.ev for r in case.relations] == [f"ev{n}" for n in range(1, 7)]
    assert {r.ev: evidence_level(r) for r in case.relations} == {
        "ev1": 0,
        "ev2": 0,
        "ev3": 0,
        "ev4": 0,
        "ev5": 1,
        "ev6": 0,
    }


def test_the_candidates_of_the_case_are_two_of_six_listed_and_one_that_moved(case):
    found = candidates(case.events, case.windows, case.onsets, case.relations)
    # The total's onset is 2026-11-25 and iOS's 2026-11-23; both windows hold ev4 and ev5, and ev4's
    # scope moved the other way. The filter names 2 events on 11 of the 14 days: 1 on 3 days, 2 on
    # 7 and 3 on 4. Android has no onset, so it has no entry.
    assert [(c.seg, c.n_in_L, c.n_window_scope, c.n_on_onset_day) for c in found] == [
        ("all", 2, 1, 0),
        ("platform=iOS", 2, 1, 0),
    ]
    assert [(c.n_days_at_least, c.n_days_checked) for c in found] == [(11, 14), (11, 14)]


def test_the_coverage_of_the_case_and_its_caveat(case):
    found = coverage(case.events)
    assert (found.events_listed, found.first_date, found.last_date) == (
        6,
        date(2026, 9, 17),
        date(2026, 11, 26),
    )
    assert found.caveat == (
        "The change log lists 6 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause"
        " that is not logged cannot be found, and an event that precedes the movement is a filter"
        " result, not a finding."
    )


def test_the_coverage_caveat_is_the_text_of_the_standing_blocker():
    assert CAVEAT == TABLE_NOT_SHOWN["log_coverage"][0]


def test_the_log_spans_from_the_earliest_start_to_the_latest_end():
    found = coverage(
        (event(1, "2026-11-01", "2026-12-31"), event(2, "2026-11-10"), event(3, "2026-11-20"))
    )
    assert (found.events_listed, found.first_date, found.last_date) == (
        3,
        date(2026, 11, 1),
        date(2026, 12, 31),
    )


def test_a_release_in_the_week_of_the_onset_is_in_the_window_and_its_scope_moved():
    release = event(1, "2026-11-21", scope=IOS)
    decoy = event(2, "2026-11-22", scope=ANDROID)
    events = (release, decoy)
    onsets = {"platform=iOS": onset("2026-11-23"), "all": onset("2026-11-25")}
    found = relations(events, WINDOWS, splits_of(CELLS), onsets)
    # The release holds all of the net change and 3/4 of the base; its onset is two days after it.
    assert [(r.ev, r.series, r.in_window, r.lag_start, r.scope_moved) for r in found] == [
        ("ev1", "platform=iOS", "yes", 2, "yes"),
        ("ev2", "platform=Android", "no", None, "no"),
    ]
    assert (found[0].scope_share, found[0].scope_share_base) == (F(1), F(3, 4))
    # Android lost nothing: its share is under the floor, so withheld, and it moved against nothing.
    assert (found[1].scope_share, found[1].scope_share_base) == (None, F(1, 4))
    assert (found[0].overlaps, found[0].overlaps_in_scope) == (1, 0)  # the decoy, not in iOS


def test_events_that_overlap_are_counted_in_scope_when_their_scopes_intersect():
    scopes = {
        "a": IOS,
        "b": ANDROID,
        "c": (("country", "US"),),
        "d": (("platform", "iOS"), ("country", "ROW")),
        "e": (),
    }
    events = tuple(event(n, "2026-11-25", scope=s) for n, s in enumerate(scopes.values(), 1))
    onsets = {
        "platform=iOS": onset("2026-11-23"),
        "platform=Android": onset("2026-11-27"),
        "all": onset("2026-11-25"),
    }
    found = relations(events, WINDOWS, splits_of(CELLS), onsets)
    # ev1 (iOS) meets 3 of the 4 others: not ev2, the other value of platform. ev2 (Android) meets
    # ev3 and ev5 only. ev3 has no onset in its series (country=US is not given), so it counts no
    # overlap. ev4 names two dimensions, so the total is read; its scope meets ev1 and ev5, not ev2
    # (Android) and not ev3 (US against ROW).
    assert [(r.ev, r.series, r.onset_series, r.overlaps, r.overlaps_in_scope) for r in found] == [
        ("ev1", "platform=iOS", "platform=iOS", 4, 3),
        ("ev2", "platform=Android", "platform=Android", 4, 2),
        ("ev3", "country=US", "country=US", None, None),
        ("ev4", "all", FLAGGED, 4, 2),
        ("ev5", "all", "all", 4, 4),
    ]
    assert [r.onset.onset for r in found] == [
        date(2026, 11, 23),
        date(2026, 11, 27),
        "none",
        date(2026, 11, 25),
        date(2026, 11, 25),
    ]


def test_the_edges_of_the_candidate_window_and_of_the_overlap_window():
    # The onset is 2026-11-25: the candidate window is 11-11 to 11-25 and the overlap window 11-11
    # to 12-09, each day included, and an event is in a window when its interval meets it.
    log = (
        event(1, "2026-11-10"),  # one day before the candidate window
        event(2, "2026-11-11"),  # its first day
        event(3, "2026-11-25"),  # the onset day
        event(4, "2026-11-26"),  # after the onset: negative lag, overlapping
        event(5, "2026-12-09"),  # the last day of the overlap window
        event(6, "2026-12-10"),  # one day after it
        event(7, "2026-11-01", "2026-11-11"),  # ends on the first day of the window
        event(8, "2026-11-01", "2026-11-10"),  # ends the day before
        event(9, "2026-11-20", "2026-12-05"),  # active through the onset
    )
    found = relations(log, WINDOWS, splits_of(CELLS), {"all": onset("2026-11-25")})
    meeting = {"ev2", "ev3", "ev4", "ev5", "ev7", "ev9"}  # the events in the overlap window
    assert {r.ev: (r.in_window, r.lag_start, r.lag_end, r.overlaps) for r in found} == {
        "ev1": ("no", 15, 15, 6),
        "ev2": ("yes", 14, 14, 5),
        "ev3": ("yes", 0, 0, 5),
        "ev4": ("no", -1, -1, 5),
        "ev5": ("no", -14, -14, 5),
        "ev6": ("no", -15, -15, 6),
        "ev7": ("yes", 24, 14, 5),
        "ev8": ("no", 24, 15, 6),
        "ev9": ("yes", 5, -10, 5),
    }
    assert {r.ev for r in found if r.overlaps == 5} == meeting
    assert all(r.overlaps_in_scope == r.overlaps for r in found)  # every scope is `all`


@pytest.mark.parametrize(
    ("ios", "android", "share", "moved"),
    [
        (-90, -10, F(1, 10), "yes"),  # exactly the share floor is kept, and moved with the change
        (-91, -9, None, "no"),  # just under it: withheld
        (-110, 10, F(-1, 10), "no"),  # kept at the floor, against the net change
        (-45, 55, F(11, 2), "yes"),  # the net change is exactly the gross floor of the movements
        (-45, 54, None, "cannot_say"),  # just under it: a share of 600% reads nothing, so none
        (54, -45, None, "cannot_say"),  # the same against the net change: no share of -500%
        (-50, 50, None, "cannot_say"),  # a net change of 0 has no share
        (0, 0, None, "cannot_say"),  # nothing moved at all
    ],
)
def test_the_floors_of_the_share_of_a_scope(ios, android, share, moved):
    splits = splits_of(
        {("iOS",): (200, 200 + ios), ("Android",): (200, 200 + android)}, ("platform",)
    )
    (found,) = relations((event(1, "2026-11-19", scope=ANDROID),), WINDOWS, splits, {})
    assert (found.scope_share, found.scope_moved) == (share, moved)
    assert found.scope_share_base == F(1, 2)


@pytest.mark.parametrize(
    ("log", "windows", "cells", "dims", "kept"),
    [
        pytest.param(
            (event(1, "2026-11-19", scope=(("tier", "gold"),)), event(2, "2026-11-19", scope=IOS)),
            WINDOWS,
            CELLS,
            ("platform", "country"),
            ["ev2"],
            id="a-scope-dimension-that-is-not-a-column",
        ),
        pytest.param(
            (event(1, "2026-11-19", scope=(("platform", "Windows"),)), event(2, "2026-11-19")),
            WINDOWS,
            CELLS,
            ("platform", "country"),
            ["ev2"],
            id="a-scope-value-that-no-cell-holds",
        ),
        pytest.param(
            (event(1, "2026-11-19", scope=(("platform", "ios"),)), event(2, "2026-11-19")),
            WINDOWS,
            CELLS,
            ("platform", "country"),
            ["ev2"],
            id="a-scope-value-in-another-case",
        ),
        pytest.param(
            (event(1, "2026-11-19", scope=IOS + (("country", "ROW"),)), event(2, "2026-11-19")),
            WINDOWS,
            {("iOS", "US"): (100, 80), ("Android", "ROW"): (40, 40)},
            ("platform", "country"),
            ["ev2"],
            id="two-values-that-no-cell-holds-together",
        ),
        pytest.param(
            (event(1, "2026-11-19", scope=IOS + (("country", "US"),)), event(2, "2026-11-19")),
            WINDOWS,
            {("iOS",): (100, 80), ("Android",): (40, 40)},
            ("platform",),
            ["ev2"],
            id="two-dimensions-on-a-table-of-one",
        ),
        pytest.param(
            (event(1, "2026-11-19", scope=IOS),),
            DAY_PAIR,
            CELLS,
            ("platform", "country"),
            [],
            id="a-day-pair-has-no-relation",
        ),
    ],
)
def test_an_event_that_the_table_cannot_check_has_no_relation(log, windows, cells, dims, kept):
    found = relations(log, windows, splits_of(cells, dims), {})
    assert [r.ev for r in found] == kept


def test_a_table_with_no_dimension_has_no_relation():
    assert relations((event(1, "2026-11-19"),), WINDOWS, (), {}) == ()


@pytest.mark.parametrize(
    ("installs", "series_onsets", "lag"),
    [
        ({"platform=iOS": onset("2026-11-23")}, {"platform=iOS": onset("2026-11-23")}, 0),
        ({"platform=iOS": onset("2026-11-20")}, {"platform=iOS": onset("2026-11-23")}, 3),
        ({"platform=iOS": onset("2026-11-25")}, {"platform=iOS": onset("2026-11-23")}, -2),
        ({"platform=iOS": NO_ONSET}, {"platform=iOS": onset("2026-11-23")}, None),
        ({"platform=iOS": NOT_LOCATED}, {"platform=iOS": onset("2026-11-23")}, None),
        ({"all": onset("2026-11-20")}, {"platform=iOS": onset("2026-11-23")}, None),
        (None, {"platform=iOS": onset("2026-11-23")}, None),
        ({"platform=iOS": onset("2026-11-20")}, {"platform=iOS": NO_ONSET}, None),
    ],
)
def test_the_installs_lag_is_the_onset_less_the_installs_onset_when_both_are_dates(
    installs, series_onsets, lag
):
    (found,) = relations(
        (event(1, "2026-11-19", scope=IOS),),
        WINDOWS,
        splits_of(CELLS),
        series_onsets,
        installs=installs,
    )
    assert found.installs_lag == lag


@pytest.mark.parametrize(
    ("onset_day", "n_in_L", "on_the_day", "at_least"),
    [
        ("2026-11-17", 1, 0, 14),
        ("2026-11-22", 2, 0, 10),
        ("2026-11-24", 3, 1, 1),  # A is on the first day of the window
        ("2026-11-25", 2, 1, 10),  # and one day later it is out
        ("2026-11-26", 2, 1, 10),  # the interval C holds its last day
        ("2026-11-27", 2, 0, 10),
    ],
)
def test_the_chance_count_slides_the_window_over_the_fourteen_days(
    onset_day, n_in_L, on_the_day, at_least
):
    # A is the 10th, B the 20th, C the 24th to the 26th. Over the 14 days of the pair a window of
    # 14 days holds 1 event on 4 days (16th to 19th), 2 on 4 days (20th to 23rd), 3 on the 24th and
    # 2 on 5 days (25th to 29th); so at least 1 on 14 days, at least 2 on 10 and at least 3 on 1.
    log = (event(1, "2026-11-10"), event(2, "2026-11-20"), event(3, "2026-11-24", "2026-11-26"))
    (found,) = candidates(log, WINDOWS, {"all": onset(onset_day)}, ())
    assert found == Candidates(
        seg="all",
        n_in_L=n_in_L,
        n_window_scope=0,
        n_on_onset_day=on_the_day,
        n_days_at_least=at_least,
        n_days_checked=14,
    )


def test_with_no_event_in_the_window_every_day_counts():
    (found,) = candidates((event(1, "2026-09-01"),), WINDOWS, {"all": onset("2026-11-25")}, ())
    assert (found.n_in_L, found.n_days_at_least, found.n_days_checked) == (0, 14, 14)


def test_only_a_series_with_an_onset_that_is_a_date_has_candidates_and_in_the_order_given():
    onsets = {
        "all": NO_ONSET,
        "platform=iOS": onset("2026-11-23"),
        "platform=Android": NOT_LOCATED,
        "country=US": onset("2026-11-25"),
    }
    found = candidates((event(1, "2026-11-19"),), WINDOWS, onsets, ())
    assert [c.seg for c in found] == ["platform=iOS", "country=US"]


@pytest.mark.parametrize(
    ("in_window", "moved", "level"),
    [("yes", "yes", 1), ("yes", "no", 0), ("yes", "cannot_say", 0), ("no", "yes", 0)],
)
def test_the_evidence_level_is_1_only_when_the_event_is_in_the_window_and_its_scope_moved(
    in_window, moved, level
):
    found = Relation(
        ev="ev1",
        series="all",
        onset_series="all",
        onset=onset("2026-11-25"),
        in_window=in_window,
        lag_start=0,
        lag_end=0,
        scope_share=F(1),
        scope_share_base=F(1),
        scope_moved=moved,
        overlaps=0,
        overlaps_in_scope=0,
        installs_lag=None,
    )
    assert evidence_level(found) == level
