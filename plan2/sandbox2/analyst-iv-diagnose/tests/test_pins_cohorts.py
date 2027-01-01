"""Behaviour of `cohorts.py` that the rest of the suite left unpinned: a cohort of one install, the
edges of the older pair, a table split by two columns, the size of a base window, a base week of
nobody, 7-day cohorts under a one-day window, and the weakest state of a window.
"""

from __future__ import annotations

import dataclasses
from datetime import date, timedelta

import pytest

from analyst_iv_diagnose.cohorts import installs, older_cells, retention_cells
from analyst_iv_diagnose.periods import DateRange
from tests.test_cohorts import (
    LAST_WEEK,
    THIS_WEEK,
    UNREAD,
    WEEK_HEAD,
    case_header,
    case_table,
    from_day,
    gone,
    header_with,
    is_row,
    read,
    windows_of,
    without,
)


def two_dimensions() -> str:
    """Four weeks of install days at D1 whose rows split by platform and, apart, by country; each
    dimension's rows add to the `all` row."""
    lines = ["cohort_start,cohort_end,age,age_unit,cohort_size,retained,platform,country\n"]
    for n in range(28):
        day = date(2026, 11, 2) + timedelta(days=n)
        for size, kept, platform, country in (
            (100, 40, "all", "all"),
            (60, 25, "iOS", "all"),
            (40, 15, "Android", "all"),
            (70, 30, "all", "DE"),
            (30, 10, "all", "US"),
        ):
            lines.append(f"{day},{day},1,day,{size},{kept},{platform},{country}\n")
    return "".join(lines)


def android_base_week(first_day: int):
    """A change that gives the Android cohorts of the base week `first_day` installs on the first
    day and none on the others, at every age."""

    def change(row):
        if row["platform"] == "Android" and row["cohort_start"] < "2026-11-23":
            size = first_day if row["cohort_start"] == "2026-11-16" else 0
            return {**row, "cohort_size": str(size), "retained": "0"}
        return row

    return change


def test_a_window_with_a_missing_cell_after_one_not_yet_observable_is_missing():
    """A window is as weak as its weakest cell and missing is weaker, whichever cell comes first.

    The 24th is counted in weeks at age 1 (its last day is 12-01, after the last complete day), the
    25th is blank and due: the not-yet-observable cell comes before the missing one in the window.
    """

    def in_weeks_then_blank(row):
        if row["cohort_start"] == "2026-11-24" and row["age"] == "1":
            row = {**row, "age_unit": "week"}
        return {**row, "retained": ""} if is_row(row, "2026-11-25", "all") else row

    header = case_header()
    cells = retention_cells(case_table("B", in_weeks_then_blank), header, windows_of(header))
    assert {c.seg: c.state for c in cells} == {
        "all": "missing",
        "Android": "not_yet_observable",
        "iOS": "not_yet_observable",
    }


def test_the_older_pair_is_made_when_the_table_starts_on_the_last_day_of_the_window_before():
    header = case_header()
    assert windows_of(header).before.last.isoformat() == "2026-11-15"
    cells = older_cells(case_table("C", from_day("2026-11-15")), header, windows_of(header))
    held = [(c.seg, c.state, c.cohort_size_base is not None, c.segment_sum) for c in cells]
    assert held == UNREAD


def test_the_rows_of_a_table_split_two_ways_follow_its_columns_and_add_up_per_dimension():
    header = case_header()
    cells = retention_cells(read(two_dimensions()), header, windows_of(header))
    assert [(c.dim, c.seg, c.segment_sum) for c in cells] == [
        (None, "all", None),
        ("platform", "Android", True),
        ("platform", "iOS", True),
        ("country", "DE", True),
        ("country", "US", True),
    ]


def test_a_row_the_base_window_lacks_fails_the_sum_and_is_named():
    header = case_header()
    table = case_table("B", without("2026-11-18", "Android"))  # 11-18 is in the base week
    cells = [c for c in retention_cells(table, header, windows_of(header)) if c.seg != "all"]
    assert [c.segment_sum for c in cells] == [False, False]
    assert {c.absent_row for c in cells} == {"2026-11-18 D1 platform=Android"}


@pytest.mark.parametrize(
    ("base", "current"),
    [
        pytest.param((1, 1), (800, 200), id="one-install-in-the-base-week"),
        pytest.param((1000, 300), (1, 0), id="one-install-in-the-current-week"),
    ],
)
def test_a_window_of_one_install_has_its_intervals(base, current):
    """A cohort of one is a valid size: its Wilson intervals are made, not refused."""
    header = dataclasses.replace(case_header(), as_of=date(2026, 12, 10))
    text = (
        WEEK_HEAD
        + f"2026-11-16,2026-11-22,1,week,{base[0]},{base[1]}\n"
        + f"2026-11-23,2026-11-29,1,week,{current[0]},{current[1]}\n"
    )
    (found,) = retention_cells(read(text), header, windows_of(header))
    assert found.wilson_base and found.wilson_current and found.newcombe


@pytest.mark.parametrize(
    ("cells_of", "role_set", "change", "said"),
    [
        pytest.param(
            retention_cells,
            "B",
            gone("2026-11-18", "all"),
            [(1, False), (7, False)],
            id="a-cohort-of-the-base-week-has-no-row",
        ),
        pytest.param(
            older_cells,
            "C",
            lambda row: row,
            [(1, True), (7, False)],
            id="the-window-before-has-no-row-at-an-age",
        ),
    ],
)
def test_the_size_of_the_base_window_is_not_said_when_a_cohort_of_it_lacks_its_row(
    cells_of, role_set, change, said
):
    header = header_with(ages=(1, 7))
    cells = cells_of(case_table(role_set, change), header, windows_of(header))
    assert [(c.age, c.cohort_size_base is not None) for c in cells if c.seg == "all"] == said


@pytest.mark.parametrize(
    ("first_day", "found"),
    [
        pytest.param(0, [("all", 6438), ("iOS", 3974)], id="no-installs-in-the-base-week"),
        pytest.param(1, [("all", 6438), ("Android", 1), ("iOS", 3974)], id="one-install"),
    ],
)
def test_a_row_is_left_out_of_the_installs_only_when_its_base_week_is_of_nobody(first_day, found):
    header = case_header()
    got = installs(
        case_table("B", android_base_week(first_day)), header, windows_of(header), "fall"
    )
    assert [(r.seg, r.base) for r in got] == found


def test_a_day_pair_over_7_day_cohorts_finds_no_cohort_of_its_days():
    """A one-day window is no whole week: it is one cohort of itself, and the file has no row."""
    header = dataclasses.replace(
        case_header(),
        as_of=date(2026, 12, 10),
        basis="day_vs_week_earlier",
        current=DateRange(first=date(2026, 11, 29), last=date(2026, 11, 29)),
        base=DateRange(first=date(2026, 11, 22), last=date(2026, 11, 22)),
    )
    (found,) = retention_cells(read(WEEK_HEAD + LAST_WEEK + THIS_WEEK), header, windows_of(header))
    assert (found.state, found.cohort_size_base, found.cohort_size_current, found.newcombe) == (
        "missing",
        None,
        None,
        None,
    )
