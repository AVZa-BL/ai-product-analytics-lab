"""The onset rule: the first day of a sustained move over a pair of windows.

The rule reads the 14 days of the pair and the four weeks before it, 42 days in all. The series
written here are a weekly pattern with the weekend above the weekdays, times a factor on the days
that moved, and a day is named by its place in the pair: day 1 is the base window's first day (a
Monday), day 14 the current window's last. The pattern is there so that a baseline taken from the
wrong weekday, or from every weekday, gives another answer. Each hand-built series is also run as
its mirror, a rise with every factor inverted, and the last test reads the case's own series.
"""

from __future__ import annotations

from datetime import date, timedelta
from fractions import Fraction

import pytest

from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.periods import DateRange, build_windows
from analyst_iv_diagnose.rank import OnsetResult, find_onset
from analyst_iv_diagnose.readers.breakdown import TOTAL, read_breakdown
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

FIRST = date(2026, 11, 16)
WINDOWS = build_windows(
    DateRange(first=date(2026, 11, 23), last=date(2026, 11, 29)),
    DateRange(first=FIRST, last=date(2026, 11, 22)),
    "week_over_week",
)
WEEK = (100, 100, 100, 100, 100, 130, 130)  # Monday first
FALL = Fraction(4, 5)
LOW = Fraction(7, 10)


def day(number):
    """The date of the day with that place in the pair."""
    return FIRST + timedelta(days=number - 1)


def step(first_day, last_day=14):
    """The factors of a move that holds from `first_day` to `last_day`."""
    return dict.fromkeys(range(first_day, last_day + 1), FALL)


def history(factors, length=42):
    """The last `length` days up to the pair's last day: the weekly pattern, times the factor of
    each day that `factors` names by its place in the pair."""
    days = {}
    for number in range(15 - length, 15):
        days[day(number)] = WEEK[day(number).weekday()] * factors.get(number, Fraction(1))
    return days


def shaped(factors, direction):
    """The factors of a fall as they are, and for a rise their mirror, every factor inverted."""
    if direction == "fall":
        return factors
    return {number: 1 / factor for number, factor in factors.items()}


def found(onset, onset_days, days_checked=14):
    return OnsetResult(onset=onset, onset_days=onset_days, days_checked=days_checked)


NONE = found("none", None)


@pytest.mark.parametrize("direction", ["fall", "rise"])
@pytest.mark.parametrize(
    ("factors", "expected"),
    [
        pytest.param({}, NONE, id="no-change"),
        pytest.param(step(10), found(day(10), 5), id="step-on-a-mid-pair-day"),
        pytest.param(step(2), found(day(2), 13), id="step-on-the-second-day"),
        pytest.param(step(1), found("not_located", None), id="step-on-the-base-windows-first-day"),
        pytest.param(step(0), NONE, id="step-the-day-before-the-pair"),
        pytest.param({14: 1 - Fraction(1, 10**32)}, found(day(14), 1), id="a-hair-on-the-last-day"),
        pytest.param(step(3, 13), NONE, id="move-ends-a-day-early"),
        pytest.param({3: LOW} | step(10), found(day(11), 4), id="a-low-day-sets-the-bar"),
    ],
)
def test_the_onset_of_a_hand_built_series(factors, expected, direction):
    daily = history(shaped(factors, direction))
    assert find_onset(daily, WINDOWS, direction=direction) == expected


@pytest.mark.parametrize(("direction", "other"), [("fall", "rise"), ("rise", "fall")])
def test_a_move_the_other_way_is_no_onset(direction, other):
    daily = history(shaped(step(10), direction))
    assert find_onset(daily, WINDOWS, direction=other) == NONE


@pytest.mark.parametrize(
    ("options", "length", "expected"),
    [
        pytest.param({}, 42, found(day(11), 4), id="the-fourth-week-back-counts"),
        pytest.param({"k_weeks": 3}, 35, found(day(10), 5), id="three-weeks-stop-short-of-it"),
    ],
)
def test_the_baseline_reaches_k_weeks_back(options, length, expected):
    # day -18 is the fourth Wednesday back from day 10; a dip there raises the bar on day 10
    daily = history({-18: LOW} | step(10), length)
    assert find_onset(daily, WINDOWS, direction="fall", **options) == expected


@pytest.mark.parametrize(
    "missing",
    [
        pytest.param(-27, id="the-earliest-day"),
        pytest.param(-10, id="a-day-of-the-history"),
        pytest.param(14, id="the-last-day"),
    ],
)
def test_a_day_missing_of_the_42_is_no_onset(missing):
    daily = history(step(10))
    del daily[day(missing)]
    assert find_onset(daily, WINDOWS, direction="fall") == found("none", None, 0)


@pytest.fixture(scope="module")
def case():
    files = file_set("A")
    header = read_header(files["header"].read_text(), source="header.md", flags={}).header
    table = read_breakdown(read_table("breakdown.csv", files["breakdown"].read_bytes()), header)
    return build_windows(header.current, header.base, header.basis), table


def by_day(table, column, value):
    """The cells of each day added up: all of them, or those whose `column` holds `value`."""
    days = {}
    for row in table.rows:
        if TOTAL in row.dims:
            continue
        if column is None or row.dims[table.dimensions.index(column)] == value:
            days[row.period] = days.get(row.period, 0) + row.value
    return days


@pytest.mark.parametrize(
    ("column", "value", "expected"),
    [
        pytest.param(None, None, found(date(2026, 11, 25), 5), id="total"),
        pytest.param("platform", "iOS", found(date(2026, 11, 23), 7), id="iOS"),
        pytest.param("country", "US", found(date(2026, 11, 23), 7), id="US"),
        pytest.param("country", "ROW", found(date(2026, 11, 25), 5), id="ROW"),
        pytest.param("platform", "Android", NONE, id="Android"),
    ],
)
def test_the_onsets_of_the_cases_series(case, column, value, expected):
    windows, table = case
    assert find_onset(by_day(table, column, value), windows, direction="fall") == expected
