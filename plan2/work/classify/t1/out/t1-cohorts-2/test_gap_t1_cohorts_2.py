"""Gaps of `cohorts.py` that `tests/test_cohorts.py` leaves open: a table split two ways, a window
of one install, the size of a base window, a base week of nobody and 7-day cohorts under a day
pair.
"""

import dataclasses
from datetime import date, timedelta

import pytest

from analyst_iv_diagnose.cohorts import installs, older_cells, retention_cells
from analyst_iv_diagnose.periods import DateRange
from tests.test_cohorts import (
    LAST_WEEK,
    THIS_WEEK,
    WEEK_HEAD,
    case_header,
    case_table,
    gone,
    header_with,
    read,
    windows_of,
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


def test_the_rows_of_a_table_split_two_ways_follow_its_columns_and_add_up_per_dimension():
    header = case_header()
    cells = retention_cells(read(two_dimensions()), header, windows_of(header))
    assert [(c.dim, c.seg, c.segment_sum, c.absent_row) for c in cells] == [
        (None, "all", None, None),
        ("platform", "Android", True, None),
        ("platform", "iOS", True, None),
        ("country", "DE", True, None),
        ("country", "US", True, None),
    ]


@pytest.mark.parametrize(
    ("base", "current"),
    [
        pytest.param((1, 1), (800, 200), id="one-install-in-the-base-week"),
        pytest.param((1000, 300), (1, 0), id="one-install-in-the-current-week"),
    ],
)
def test_a_window_of_one_install_has_its_intervals(base, current):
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


def android_base_week(first_day: int):
    """A change that gives the Android cohorts of the base week `first_day` installs on the first
    day and none on the others, at every age."""

    def change(row):
        if row["platform"] == "Android" and row["cohort_start"] < "2026-11-23":
            size = first_day if row["cohort_start"] == "2026-11-16" else 0
            return {**row, "cohort_size": str(size), "retained": "0"}
        return row

    return change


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
