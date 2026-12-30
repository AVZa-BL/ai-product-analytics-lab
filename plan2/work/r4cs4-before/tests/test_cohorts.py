"""Retention cells and intervals, the retention range, the event contrast and the installs timing.

The intervals are pinned by literals worked out apart from the code (high-precision decimals of the
two formulas). The case's own retention tables give the rest: set B holds two weeks of install days
and set C six weeks. A small table is written here when a rule needs one that the case lacks.
"""

import csv
import dataclasses
import functools
import io
from datetime import date, timedelta
from fractions import Fraction

import pytest

from analyst_iv_diagnose.cohorts import (
    cell_state,
    event_contrast,
    installs,
    newcombe,
    older_cells,
    retention_cells,
    retention_range,
    segment_level,
    wilson,
)
from analyst_iv_diagnose.header import Header, read_header
from analyst_iv_diagnose.periods import Windows, build_windows
from analyst_iv_diagnose.readers.changelog import Event, Scope, read_changelog
from analyst_iv_diagnose.readers.retention import Cell, RetentionTable, read_retention
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

HEAD = "cohort_start,cohort_end,age,age_unit,cohort_size,retained,platform\n"
AS_OF = date(2026, 12, 1)
NOT_DUE = date(2026, 11, 30)  # the 30th is not complete: the D1 cell of the 29th is not due
D16 = date(2026, 11, 16)


@functools.cache
def case_header() -> Header:
    path = file_set("B")["header"]
    read = read_header(path.read_text(), source=path.name, flags={}).header
    assert read is not None
    return read


def header_with(**changes) -> Header:
    """The case header with some of its `retention.*` keys changed."""
    spec = case_header().retention
    assert spec is not None
    return dataclasses.replace(case_header(), retention=dataclasses.replace(spec, **changes))


def windows_of(header: Header) -> Windows:
    found = build_windows(header.current, header.base, header.basis)
    assert found is not None
    return found


def read(text: str) -> RetentionTable:
    return read_retention(read_table("retention.csv", text.encode()), case_header())


def case_table(role_set: str, change=lambda row: row) -> RetentionTable:
    """The case's retention table of one set, with `change` applied to each row (a dict of text):
    it returns the row, a changed row, or None to leave the row out."""
    reader = csv.DictReader(io.StringIO(file_set(role_set)["retention"].read_text()))
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=reader.fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(row for row in map(change, reader) if row is not None)
    return read(out.getvalue())


def is_row(row: dict[str, str], day: str, seg: str, age: str = "1") -> bool:
    return row["cohort_start"] == day and row["age"] == age and row["platform"] == seg


def blank(day: str, seg: str, age: str = "1"):
    return lambda row: {**row, "retained": ""} if is_row(row, day, seg, age) else row


def grid(
    days: int = 28,
    *,
    first: date = date(2026, 11, 2),
    segs: tuple[str, ...] = ("all", "iOS"),
    size=lambda day, seg: 100,
    retained=lambda day, seg: 40,
) -> str:
    """Day cohorts at age 1, one row per segment, as CSV text."""
    lines = [HEAD]
    for n in range(days):
        day = first + timedelta(days=n)
        for seg in segs:
            lines.append(f"{day},{day},1,day,{size(day, seg)},{retained(day, seg)},{seg}\n")
    return "".join(lines)


def case_events(role_set: str = "C") -> dict[str, Event]:
    path = file_set(role_set)["changelog"]
    return {e.id: e for e in read_changelog(read_table(path.name, path.read_bytes()))}


def event(start: date, scope: tuple = ()) -> Event:
    return Event(
        id="ev1",
        start=start,
        end=start,
        end_given=False,
        kind="release",
        scope=Scope(pairs=scope),
        rollout_share=None,
        text="Release",
        name="Release",
    )


def bounds(interval) -> tuple[float, float]:
    return round(interval.low, 4), round(interval.high, 4)


# Intervals: literals from high-precision decimals, rounded to four places.


@pytest.mark.parametrize(
    ("x", "n", "level", "low", "high"),
    [
        pytest.param(8, 10, 0.95, 0.4902, 0.9433, id="eight-of-ten"),
        pytest.param(81, 263, 0.95, 0.2553, 0.3662, id="a-case-size"),
        pytest.param(81, 263, 0.975, 0.2483, 0.3749, id="a-segment-level-of-97.5-percent"),
        pytest.param(0, 20, 0.95, 0.0, 0.1611, id="none-retained-has-a-low-of-exactly-0"),
        pytest.param(20, 20, 0.95, 0.8389, 1.0, id="all-retained-has-a-high-of-exactly-1"),
        pytest.param(13, 13, 0.95, 0.7719, 1.0, id="13-of-13-where-the-sum-is-a-hair-under-1"),
    ],
)
def test_wilson_matches_the_reference_values(x, n, level, low, high):
    interval = wilson(x, n, level)
    assert bounds(interval) == (low, high)
    assert interval.level == level
    if x == 0:
        assert interval.low == 0.0
    if x == n:
        assert interval.high == 1.0


def test_wilson_of_a_cohort_of_nobody_is_refused():
    with pytest.raises(ValueError, match="no one"):
        wilson(0, 0)


@pytest.mark.parametrize(
    ("current", "base", "low", "high"),
    [
        pytest.param((56, 70), (48, 80), 0.0524, 0.3339, id="a-rise-of-0.2"),
        pytest.param((10, 10), (0, 20), 0.6791, 1.0, id="everyone-against-no-one-ends-at-1"),
        pytest.param(
            (0, 20), (10, 10), -1.0, -0.6791, id="no-one-against-everyone-ends-at-minus-1"
        ),
        pytest.param((0, 20), (0, 10), -0.2775, 0.1611, id="nothing-retained-in-either"),
    ],
)
def test_newcombe_is_the_hybrid_score_interval_of_current_minus_base(current, base, low, high):
    interval = newcombe(*current, *base)
    assert bounds(interval) == (low, high)
    assert interval.level == 0.95


@pytest.mark.parametrize(("m_seg", "level"), [(2, 0.975), (4, 0.9875)])
def test_a_segment_level_is_95_percent_shared_by_the_comparisons_made(m_seg, level):
    assert segment_level(m_seg) == pytest.approx(level, abs=1e-12)


# Cell states: the last complete day of the case is 2026-11-30.


def cell(end: str, age: int, retained: int | None, unit: str = "day") -> Cell:
    day = date.fromisoformat(end)
    return Cell(
        cohort_start=day,
        cohort_end=day,
        age=age,
        age_unit=unit,
        cohort_size=100,
        retained=retained,
        dim=None,
        seg="all",
        line=2,
    )


@pytest.mark.parametrize(
    ("end", "age", "retained", "unit", "changes", "state"),
    [
        pytest.param("2026-11-23", 7, 63, "day", {}, "observable", id="ends-on-the-last-day"),
        pytest.param("2026-11-24", 7, None, "day", {}, "not_yet_observable", id="blank-and-early"),
        pytest.param("2026-11-23", 7, None, "day", {}, "missing", id="blank-and-due"),
        pytest.param("2026-11-21", 7, 63, "day", {"lag_days": 2}, "observable", id="lag-met"),
        pytest.param("2026-11-22", 7, 63, "day", {"lag_days": 2}, "provisional", id="lag-short"),
        pytest.param(
            "2026-11-22", 7, None, "day", {"lag_days": 2}, "provisional", id="blank-in-lag"
        ),
        pytest.param("2026-11-28", 1, 40, "day", {"window_model": "24h"}, "observable", id="24h"),
        pytest.param(
            "2026-11-29", 1, 40, "day", {"window_model": "24h"}, "not_yet_observable", id="24h-late"
        ),
        pytest.param("2026-11-23", 1, 40, "week", {}, "observable", id="a-week-age-is-7-days"),
        pytest.param("2026-11-24", 1, 40, "week", {}, "not_yet_observable", id="a-week-age-late"),
        pytest.param("9999-12-31", 1, 40, "day", {}, "not_yet_observable", id="past-the-calendar"),
    ],
)
def test_the_state_of_a_cell_comes_from_its_last_day_the_lag_and_whether_it_is_there(
    end, age, retained, unit, changes, state
):
    assert cell_state(cell(end, age, retained, unit), header_with(**changes), AS_OF) == state


# Retention cells on the case's two-week table (set B).

# seg, base size, base retained, current size, current retained, level, two Wilson, Newcombe
COUNTS = [
    ("all", 6438, 2414, 4411, 1562, 0.95, (0.3632, 0.3869), (0.3401, 0.3683), (-0.0392, -0.0024)),
    ("iOS", 3974, 1762, 2011, 922, 0.975, (0.4258, 0.4611), (0.4337, 0.4835), (-0.0154, 0.0456)),
    ("Android", 2464, 652, 2400, 640, 0.975, (0.2452, 0.2850), (0.2469, 0.2874), (-0.0263, 0.0304)),
]


def test_the_case_gives_a_cell_for_the_total_and_each_segment_with_its_intervals():
    header = case_header()
    cells = retention_cells(case_table("B"), header, windows_of(header))
    assert [(c.seg, c.dim, c.age, c.win, c.state) for c in cells] == [
        ("all", None, 1, "W1", "observable"),
        ("Android", "platform", 1, "W1", "observable"),
        ("iOS", "platform", 1, "W1", "observable"),
    ]
    by_seg = {c.seg: c for c in cells}
    for seg, size_base, kept_base, size_now, kept_now, level, w_base, w_now, change in COUNTS:
        found = by_seg[seg]
        assert (
            found.cohort_size_base,
            found.retained_base,
            found.cohort_size_current,
            found.retained_current,
        ) == (size_base, kept_base, size_now, kept_now)
        assert found.wilson_base and found.wilson_current and found.newcombe
        assert bounds(found.wilson_base) == w_base
        assert bounds(found.wilson_current) == w_now
        assert bounds(found.newcombe) == change
        for interval in (found.wilson_base, found.wilson_current, found.newcombe):
            assert interval.level == pytest.approx(level)
    assert [by_seg[seg].segment_sum for seg in ("all", "iOS", "Android")] == [None, True, True]


@pytest.mark.parametrize(
    ("change", "total"),
    [
        pytest.param(lambda row: row, (6438, 4411), id="the-table-is-whole"),
        pytest.param(
            lambda row: (
                None if row["cohort_start"] == "2026-11-29" and row["platform"] == "all" else row
            ),
            (6438, None),
            id="a-cohort-with-no-row-has-no-size",
        ),
        pytest.param(
            lambda row: None if is_row(row, "2026-11-29", "all") else row,
            (6438, 4411),
            id="a-cohort-has-its-size-from-a-row-of-another-age",
        ),
    ],
)
def test_the_size_of_a_window_is_said_only_when_every_cohort_of_it_has_a_row(change, total):
    header = case_header()
    cells = retention_cells(case_table("B", change), header, windows_of(header))

    found = next(c for c in cells if c.seg == "all")

    assert (found.cohort_size_base, found.cohort_size_current) == total


def test_the_segment_level_counts_the_declared_ages_as_well_as_the_segment_values():
    header = header_with(ages=(1, 7))
    cells = retention_cells(case_table("B"), header, windows_of(header))
    assert [(c.age, c.seg) for c in cells] == [
        (1, "all"),
        (1, "Android"),
        (1, "iOS"),
        (7, "all"),
        (7, "Android"),
        (7, "iOS"),
    ]
    # two segment values at two ages are four comparisons
    levels = {(c.age, c.seg): c.newcombe.level for c in cells if c.newcombe}
    assert levels == {(1, "all"): 0.95, (1, "Android"): 0.9875, (1, "iOS"): 0.9875}


def test_an_age_that_is_not_yet_observable_is_listed_and_not_compared():
    header = header_with(ages=(1, 7))
    cells = retention_cells(case_table("B"), header, windows_of(header))
    age_7 = {c.seg: c for c in cells if c.age == 7}
    assert {c.state for c in age_7.values()} == {"not_yet_observable"}
    assert not any(c.wilson_base or c.wilson_current or c.newcombe for c in age_7.values())
    # of the 7 current cohorts only 11-23 has its age-7 cell; the 6 blank ones are no one's zero
    total = age_7["all"]
    assert (total.cohort_size_base, total.retained_base) == (6438, 724)
    assert (total.cohort_size_current, total.retained_current) == (4411, 63)


@pytest.mark.parametrize(
    ("change", "changes", "state", "compared"),
    [
        pytest.param(blank("2026-11-25", "all"), {}, "missing", False, id="a-blank-cell"),
        pytest.param(
            lambda row: None if is_row(row, "2026-11-25", "all") else row,
            {},
            "missing",
            False,
            id="an-absent-cell-is-as-a-blank-one",
        ),
        pytest.param(
            lambda row: row, {"lag_days": 1}, "provisional", True, id="a-provisional-cell-compares"
        ),
        pytest.param(
            blank("2026-11-29", "all"), {"lag_days": 1}, "provisional", False, id="a-blank-in-lag"
        ),
        pytest.param(
            blank("2026-11-22", "all"),
            {"lag_days": 8},
            "provisional",
            False,
            id="a-blank-in-the-lag-of-the-base-week",
        ),
    ],
)
def test_a_hole_decides_the_state_of_its_row_and_the_other_rows_are_unaffected(
    change, changes, state, compared
):
    header = header_with(**changes)
    cells = retention_cells(case_table("B", change), header, windows_of(header))
    found = {c.seg: c for c in cells}
    assert found["all"].state == state
    assert bool(found["all"].newcombe) is compared
    assert found["iOS"].newcombe and found["Android"].newcombe


@pytest.mark.parametrize(
    ("change", "sums", "absent", "as_of"),
    [
        pytest.param(
            lambda row: (
                {**row, "retained": str(int(row["retained"]) + 1)}
                if is_row(row, "2026-11-25", "iOS")
                else row
            ),
            [False, False],
            None,
            AS_OF,
            id="a-segment-row-one-high",
        ),
        pytest.param(
            lambda row: None if is_row(row, "2026-11-25", "Android") else row,
            [False, False],
            "2026-11-25 D1 platform=Android",
            AS_OF,
            id="a-segment-row-absent",
        ),
        pytest.param(
            lambda row: None if is_row(row, "2026-11-29", "all") else row,
            [False, False],
            "2026-11-29 D1 all",
            AS_OF,
            id="the-all-row-absent",
        ),
        pytest.param(
            lambda row: (
                {**row, "cohort_size": str(int(row["cohort_size"]) + 1)}
                if is_row(row, "2026-11-25", "iOS")
                else row
            ),
            [False, False],
            None,
            AS_OF,
            id="a-segment-size-one-high",
        ),
        pytest.param(
            blank("2026-11-25", "iOS"),
            [True, True],
            None,
            AS_OF,
            id="a-blank-is-not-compared-sizes-decide",
        ),
        pytest.param(
            lambda row: None if row["cohort_start"] == "2026-11-29" else row,
            [None, None],
            None,
            NOT_DUE,
            id="a-cohort-not-yet-due-with-no-row-is-not-an-absent-row",
        ),
        pytest.param(
            lambda row: None if is_row(row, "2026-11-29", "Android") else row,
            [None, None],
            None,
            NOT_DUE,
            id="a-segment-row-of-a-cohort-not-yet-due-is-not-an-absent-row",
        ),
        pytest.param(
            lambda row: None if row["cohort_start"] in ("2026-11-28", "2026-11-29") else row,
            [False, False],
            "2026-11-28 D1 all",
            NOT_DUE,
            id="a-due-cohort-with-no-row-beside-one-not-yet-due-is-named",
        ),
    ],
)
def test_segment_sum_asks_whether_a_dimensions_rows_add_to_the_all_row(change, sums, absent, as_of):
    header = dataclasses.replace(case_header(), as_of=as_of)
    cells = retention_cells(case_table("B", change), header, windows_of(header))
    assert [c.segment_sum for c in cells if c.seg != "all"] == sums
    assert {c.absent_row for c in cells if c.seg != "all"} == {absent}  # a row that is not there


def from_day(first: str):
    """A change that leaves out the cohorts before `first`."""
    return lambda row: row if row["cohort_start"] >= first else None


def without(day: str, seg: str):
    return lambda row: None if is_row(row, day, seg) else row


def bumped(day: str, seg: str):
    return lambda row: (
        {**row, "retained": str(int(row["retained"]) + 1)} if is_row(row, day, seg) else row
    )


def then(*changes):
    """The changes one after the other; a row that one of them leaves out stays out."""

    def change(row):
        for each in changes:
            row = row and each(row)
        return row

    return change


# (seg, state, whether the cohort size of the window before is said, segment_sum) per cell
HELD = [("all", "observable", True, None), ("Android", "observable", True, True),
        ("iOS", "observable", True, True)]  # fmt: skip
UNREAD = [("all", "missing", False, None), ("Android", "missing", False, None),
          ("iOS", "missing", False, None)]  # fmt: skip


@pytest.mark.parametrize(
    ("change", "found"),
    [
        pytest.param(lambda row: row, HELD, id="the-table-holds-the-window-before"),
        pytest.param(from_day("2026-11-16"), [], id="the-table-starts-at-the-base-week"),
        pytest.param(
            from_day("2026-11-12"), UNREAD, id="the-table-starts-inside-the-window-before"
        ),
        pytest.param(
            without("2026-11-10", "all"),
            [("all", "missing", False, None), ("Android", "observable", True, None),
             ("iOS", "observable", True, None)],
            id="a-total-row-of-the-window-before-is-absent",
        ),
        pytest.param(
            without("2026-11-10", "Android"),
            [("all", "observable", True, None), ("Android", "missing", False, None),
             ("iOS", "observable", True, None)],
            id="a-segment-row-of-the-window-before-is-absent",
        ),
        pytest.param(
            bumped("2026-11-10", "iOS"),
            [("all", "observable", True, None), ("Android", "observable", True, False),
             ("iOS", "observable", True, False)],
            id="a-row-that-is-there-and-does-not-add-up-still-fails",
        ),
        pytest.param(
            then(from_day("2026-11-12"), bumped("2026-11-13", "iOS")),
            [("all", "missing", False, None), ("Android", "missing", False, False),
             ("iOS", "missing", False, False)],
            id="a-hole-does-not-hide-a-row-that-does-not-add-up",
        ),
        pytest.param(
            without("2026-11-18", "Android"),
            [("all", "observable", True, None), ("Android", "missing", True, False),
             ("iOS", "observable", True, False)],
            id="a-row-of-the-base-week-is-not-let-off",
        ),
    ],
)  # fmt: skip
def test_the_older_pair_says_nothing_of_a_cohort_the_table_lacks_and_still_adds_what_it_holds(
    change, found
):
    header = case_header()
    cells = older_cells(case_table("C", change), header, windows_of(header))
    assert {c.win for c in cells} <= {"W0"}
    assert [(c.seg, c.state, c.cohort_size_base is not None, c.segment_sum) for c in cells] == found


def test_a_row_given_twice_counts_once_by_its_first_occurrence():
    header = case_header()
    plain = retention_cells(case_table("B"), header, windows_of(header))
    again = file_set("B")["retention"].read_text() + "2026-11-16,2026-11-16,1,day,584,0,iOS\n"
    assert retention_cells(read(again), header, windows_of(header)) == plain


def test_a_missing_cell_outranks_one_that_is_not_yet_observable_in_the_state_of_a_window():
    header = header_with(ages=(1, 7))
    cells = retention_cells(
        case_table("B", blank("2026-11-23", "all", "7")), header, windows_of(header)
    )
    states = {(c.age, c.seg): c.state for c in cells}
    assert states[(7, "all")] == "missing"
    assert states[(7, "iOS")] == "not_yet_observable"


@pytest.mark.parametrize(
    ("seg", "window"),
    [
        pytest.param("iOS", "base", id="the-base-week"),
        pytest.param("Android", "current", id="the-current-week"),
    ],
)
def test_a_window_of_nobody_has_no_interval(seg, window):
    def nobody(row):
        week = (row["cohort_start"] < "2026-11-23") == (window == "base")
        if row["platform"] == seg and row["age"] == "1" and week:
            return {**row, "cohort_size": "0", "retained": "0"}
        return row

    header = case_header()
    found = {c.seg: c for c in retention_cells(case_table("B", nobody), header, windows_of(header))}
    assert found[seg].state == "observable"
    assert found[seg].newcombe is None
    assert found[seg].wilson_base is None and found[seg].wilson_current is None


def test_a_header_without_retention_keys_reads_the_defaults():
    header = dataclasses.replace(case_header(), retention=None)
    cells = retention_cells(case_table("B"), header, windows_of(header))
    assert [c.age for c in cells] == [1, 1, 1, 7, 7, 7, 30, 30, 30]
    assert cell_state(cell("2026-11-23", 7, 63), header, AS_OF) == "observable"
    assert cell_state(cell("2026-11-24", 7, 63), header, AS_OF) == "not_yet_observable"


WEEK_HEAD = "cohort_start,cohort_end,age,age_unit,cohort_size,retained\n"
LAST_WEEK = "2026-11-16,2026-11-22,1,week,1000,300\n"
THIS_WEEK = "2026-11-23,2026-11-29,1,week,800,200\n"


def test_seven_day_cohorts_make_one_cell_per_window_and_a_week_of_age_is_7_days():
    header = dataclasses.replace(case_header(), as_of=date(2026, 12, 10))
    (found,) = retention_cells(read(WEEK_HEAD + LAST_WEEK + THIS_WEEK), header, windows_of(header))
    assert (found.state, found.dim, found.seg, found.segment_sum) == (
        "observable",
        None,
        "all",
        None,
    )
    assert (found.cohort_size_base, found.retained_base) == (1000, 300)
    assert (found.cohort_size_current, found.retained_current) == (800, 200)
    assert found.newcombe is not None and found.newcombe.level == 0.95


def test_a_cell_the_file_lacks_is_read_in_the_unit_of_the_ages_other_rows():
    header = case_header()
    (found,) = retention_cells(read(WEEK_HEAD + LAST_WEEK), header, windows_of(header))
    # the current cohort ends 11-29, so its week-1 cell ends 12-06: after the last complete day
    assert found.state == "not_yet_observable"


# The retention range.


def test_the_range_ranks_the_current_week_among_the_earlier_ones_on_the_six_week_table():
    header = case_header()
    found = retention_range(case_table("C"), header, windows_of(header), 1)
    assert (found.metric, found.win, found.seg, found.age) == (
        "D1 retention of installs",
        "W1",
        "all",
        1,
    )
    assert found.onset is None
    rank = found.rank
    assert (rank.n, round(float(rank.p_min), 4), rank.position) == (4, 0.2, "beyond_all")
    assert rank.current == Fraction(1562, 4411) - Fraction(2414, 6438)
    assert round(float(rank.current), 4) == -0.0208
    assert rank.low is not None and rank.high is not None
    assert (round(float(rank.low), 4), round(float(rank.high), 4)) == (-0.0058, 0.0105)
    assert round(float(rank.median), 4) == 0.0047


def test_the_two_week_table_has_no_earlier_change_to_judge_by():
    header = case_header()
    found = retention_range(case_table("B"), header, windows_of(header), 1)
    assert (found.rank.n, found.rank.position) == (0, "cannot_be_judged")


def test_the_tiles_stop_at_the_first_one_that_is_not_all_observable():
    # the hole is in the week of 11-02, the fourth tile back: the tiles of 11-23, 11-16 and 11-09
    # stand, which is two changes, the current one and one earlier
    header = case_header()
    table = case_table("C", lambda row: None if is_row(row, "2026-11-05", "all") else row)
    found = retention_range(table, header, windows_of(header), 1)
    assert (found.rank.n, found.rank.position) == (1, "cannot_be_judged")


def nobody_this_week(row):
    this_week = row["platform"] == "all" and row["cohort_start"] >= "2026-11-23"
    return {**row, "cohort_size": "0", "retained": "0"} if this_week else row


@pytest.mark.parametrize(
    ("role_set", "age", "changes", "change"),
    [
        pytest.param(
            "B", 1, {}, lambda row: None if is_row(row, "2026-11-16", "all") else row, id="one-tile"
        ),
        pytest.param("B", 7, {}, lambda row: row, id="no-tile-observable-at-the-age"),
        pytest.param("C", 1, {"lag_days": 1}, lambda row: row, id="a-provisional-cell-in-a-tile"),
        pytest.param("C", 1, {}, nobody_this_week, id="a-tile-of-nobody"),
    ],
)
def test_fewer_than_two_usable_tiles_give_no_range(role_set, age, changes, change):
    header = header_with(ages=(1, 7), **changes)
    with pytest.raises(ValueError, match="two"):
        retention_range(case_table(role_set, change), header, windows_of(header), age)


# The event contrast.


def test_the_contrast_of_an_event_is_the_rate_before_against_the_rate_from_it():
    header = case_header()
    table = case_table("C")
    events = case_events()
    ev5 = event_contrast(table, header, events["ev5"], 1)
    assert ev5 is not None
    assert (ev5.ev, ev5.age, ev5.seg, ev5.days_each_side, ev5.level) == (
        "ev5",
        1,
        "platform=iOS",
        7,
        95.0,
    )
    assert (ev5.rate_before, ev5.rate_from) == (Fraction(1738, 4075), Fraction(1413, 3101))
    assert ev5.change_pp == ev5.rate_from - ev5.rate_before
    assert (round(float(ev5.change_pp), 4), round(ev5.low, 4), round(ev5.high, 4)) == (
        0.0292,
        0.006,
        0.0523,
    )
    ev4 = event_contrast(table, header, events["ev4"], 1)
    assert ev4 is not None
    assert (ev4.seg, ev4.rate_before, ev4.rate_from) == (
        "platform=Android",
        Fraction(657, 2338),
        Fraction(653, 2475),
    )
    assert (round(float(ev4.change_pp), 4), round(ev4.low, 4), round(ev4.high, 4)) == (
        -0.0172,
        -0.0423,
        0.008,
    )


def test_an_event_without_a_whole_week_on_each_side_has_no_contrast():
    # the two weeks of the case hold no event with 7 days before it and 7 from it
    header = case_header()
    table = case_table("B")
    events = case_events("B")
    assert [event_contrast(table, header, event, 1) for event in events.values()] == [None] * 6


def two_rates(day: date, seg: str) -> int:
    return (40 if day < D16 else 50) if seg == "all" else (30 if day < D16 else 60)


@pytest.mark.parametrize(
    ("start", "hole", "days"),
    [
        pytest.param(D16, None, 14, id="two-weeks-each-side"),
        pytest.param(date(2026, 11, 18), None, 7, id="two-weeks-before-and-only-one-from"),
        pytest.param(date(2026, 11, 9), None, 7, id="exactly-one-week-before"),
        pytest.param(date(2026, 11, 23), None, 7, id="exactly-one-week-from"),
        pytest.param(D16, date(2026, 11, 7), 7, id="a-hole-in-the-second-week-before"),
        pytest.param(D16, date(2026, 11, 25), 7, id="a-hole-in-the-second-week-from"),
    ],
)
def test_the_weeks_each_side_are_the_most_that_both_sides_hold(start, hole, days):
    lines = grid(retained=two_rates).splitlines(keepends=True)
    text = "".join(line for line in lines if not line.startswith(f"{hole},"))
    found = event_contrast(read(text), case_header(), event(start), 1)
    assert (found.days_each_side if found else None) == days


def week_grid() -> str:
    """Six 7-day cohorts from 2026-10-19 of 1,000 installs each, of whom 100 retained in the
    first, 200 in the second and so on."""
    first = date(2026, 10, 19)
    days = [first + timedelta(days=7 * n) for n in range(6)]
    return WEEK_HEAD + "".join(
        f"{day},{day + timedelta(days=6)},1,week,1000,{100 * (n + 1)}\n"
        for n, day in enumerate(days)
    )


@pytest.mark.parametrize(
    ("start", "found"),
    [
        pytest.param(date(2026, 11, 9), (21, Fraction(1, 5), Fraction(1, 2)), id="three-cohorts"),
        pytest.param(date(2026, 11, 2), (14, Fraction(3, 20), Fraction(7, 20)), id="two-cohorts"),
        pytest.param(date(2026, 11, 11), None, id="a-start-that-no-cohort-starts-on"),
    ],
)
def test_seven_day_cohorts_are_contrasted_over_the_whole_cohorts_each_side(start, found):
    header = dataclasses.replace(case_header(), as_of=date(2026, 12, 31))
    got = event_contrast(read(week_grid()), header, event(start), 1)
    assert (got and (got.days_each_side, got.rate_before, got.rate_from)) == found


def test_the_rates_and_interval_of_a_contrast_over_two_weeks_each_side():
    found = event_contrast(read(grid(retained=two_rates)), case_header(), event(D16), 1)
    assert found is not None
    assert found.seg == "all"
    assert (found.rate_before, found.rate_from, found.change_pp) == (
        Fraction(2, 5),
        Fraction(1, 2),
        Fraction(1, 10),
    )
    assert (round(found.low, 4), round(found.high, 4)) == (0.0632, 0.1364)


@pytest.mark.parametrize(
    ("scope", "seg", "change"),
    [
        pytest.param((("platform", "iOS"),), "platform=iOS", Fraction(3, 10), id="a-segment"),
        pytest.param((), "all", Fraction(1, 10), id="all"),
    ],
)
def test_the_scope_of_the_event_picks_the_row_that_is_contrasted(scope, seg, change):
    found = event_contrast(read(grid(retained=two_rates)), case_header(), event(D16, scope), 1)
    assert found is not None
    assert (found.seg, found.change_pp) == (seg, change)


@pytest.mark.parametrize(
    "scope",
    [
        pytest.param((("platform", "Android"),), id="a-value-that-is-not-in-the-table"),
        pytest.param((("platform", "iOS"), ("country", "US")), id="two-pairs"),
    ],
)
def test_a_scope_that_is_not_all_or_one_segment_of_the_table_has_no_contrast(scope):
    table = read(grid(retained=two_rates))
    assert event_contrast(table, case_header(), event(D16, scope), 1) is None


def before_empty(day: date, seg: str) -> int:
    return 0 if day < D16 else 100


def blank_on_the_10th(day: date, seg: str) -> int | str:
    return "" if (day, seg) == (date(2026, 11, 10), "all") else 40


@pytest.mark.parametrize(
    ("changes", "text"),
    [
        pytest.param({"lag_days": 1}, grid(), id="a-provisional-cell-on-the-later-side"),
        pytest.param({}, grid(retained=blank_on_the_10th), id="a-blank-cell-before"),
        pytest.param(
            {},
            grid().replace("2026-11-10,2026-11-10,1,day,100,40,all\n", ""),
            id="a-cohort-absent-before",
        ),
        pytest.param(
            {},
            grid(size=before_empty, retained=lambda day, seg: 0 if day < D16 else 40),
            id="no-installs-before",
        ),
    ],
)
def test_the_contrast_needs_every_cell_of_both_sides_observable_and_someone_in_each(changes, text):
    assert event_contrast(read(text), header_with(**changes), event(D16), 1) is None


# The installs.

# dim, seg, base, current, change in percent, first day below the base week, days below
INSTALLS = [
    (None, "all", 6438, 4411, -31.48, date(2026, 11, 23), 7),
    ("platform", "Android", 2464, 2400, -2.6, date(2026, 11, 24), 3),
    ("platform", "iOS", 3974, 2011, -49.4, date(2026, 11, 23), 7),
]


def test_installs_say_how_much_and_when_the_cohort_sizes_fell():
    header = case_header()
    found = installs(case_table("B"), header, windows_of(header), "fall")
    assert [
        (
            r.dim,
            r.seg,
            r.base,
            r.current,
            round(float(r.change_pct) * 100, 2),
            r.first_day_below_base,
            r.days_below_base,
        )
        for r in found
    ] == INSTALLS
    assert {r.win for r in found} == {"W1"}
    # two weeks are 14 of the 42 days that an onset needs
    assert [r.installs_onset for r in found] == [None, None, None]
    assert [r.rise for r in found] == [False, False, False]


def test_with_six_weeks_the_installs_have_an_onset_too():
    header = case_header()
    found = installs(case_table("C"), header, windows_of(header), "fall")
    assert [(r.seg, r.base, r.current) for r in found] == [(s[1], s[2], s[3]) for s in INSTALLS]
    onsets = {
        r.seg: (r.installs_onset.onset, r.installs_onset.onset_days)
        for r in found
        if r.installs_onset
    }
    assert onsets == {
        "all": (date(2026, 11, 23), 7),
        "Android": (date(2026, 11, 29), 1),
        "iOS": (date(2026, 11, 23), 7),
    }


def test_for_a_rise_the_days_counted_are_those_above_the_base_week():
    header = case_header()
    found = installs(case_table("B"), header, windows_of(header), "rise")
    assert [(r.seg, r.first_day_below_base, r.days_below_base, r.rise) for r in found] == [
        ("all", "none", 0, True),
        ("Android", date(2026, 11, 23), 4, True),
        ("iOS", "none", 0, True),
    ]


def test_seven_day_cohorts_give_the_change_and_no_timing():
    text = HEAD + (
        "2026-11-16,2026-11-22,1,week,1000,300,all\n2026-11-23,2026-11-29,1,week,800,200,all\n"
    )
    header = case_header()
    (found,) = installs(read(text), header, windows_of(header), "fall")
    assert (found.dim, found.seg, found.base, found.current) == (None, "all", 1000, 800)
    assert found.change_pct == Fraction(-1, 5)
    assert (found.first_day_below_base, found.days_below_base, found.installs_onset) == (
        None,
        None,
        None,
    )


def test_the_cohort_size_is_read_from_the_first_row_of_the_cohort():
    header = case_header()
    table = case_table(
        "B",
        lambda row: {**row, "cohort_size": "585"} if is_row(row, "2026-11-16", "iOS", "7") else row,
    )
    found = {r.seg: r for r in installs(table, header, windows_of(header), "fall")}
    assert found["iOS"].base == 3974


def gone(day: str, seg: str):
    """A change that leaves out every row of a cohort of one segment, at every age."""
    return lambda row: None if row["cohort_start"] == day and row["platform"] == seg else row


@pytest.mark.parametrize(
    ("change", "said"),
    [
        pytest.param(lambda row: row, ["all", "Android", "iOS"], id="the-table-is-whole"),
        pytest.param(gone("2026-11-18", "all"), ["Android", "iOS"], id="a-day-of-the-base-week"),
        pytest.param(gone("2026-11-29", "all"), ["Android", "iOS"], id="the-last-day-not-yet-due"),
        pytest.param(gone("2026-11-29", "iOS"), ["all", "Android"], id="a-day-of-one-segment"),
        pytest.param(blank("2026-11-29", "all"), ["all", "Android", "iOS"], id="a-blank-is-a-size"),
        pytest.param(
            lambda row: None if is_row(row, "2026-11-29", "all") else row,
            ["all", "Android", "iOS"],
            id="the-size-is-read-from-another-age",
        ),
    ],
)
def test_a_cohort_the_table_lacks_is_not_0_installs_and_leaves_its_row_unsaid(change, said):
    header = header_with()

    found = installs(case_table("B", change), header, windows_of(header), "fall")

    assert [r.seg for r in found] == said
    whole = {r.seg: r for r in installs(case_table("B"), header, windows_of(header), "fall")}
    assert {r.seg: (r.base, r.current) for r in found} == {
        seg: (whole[seg].base, whole[seg].current) for seg in said
    }  # a row that is said is the whole table's: no day of it is read as nobody


def test_a_segment_with_no_installs_in_the_base_week_has_no_change_to_report():
    header = case_header()
    table = case_table(
        "B",
        lambda row: (
            None if row["platform"] == "Android" and row["cohort_start"] < "2026-11-23" else row
        ),
    )
    found = installs(table, header, windows_of(header), "fall")
    assert [r.seg for r in found] == ["all", "iOS"]
