"""The dates of a run: what a period may be written as, the three windows that a run compares and
what a window holds.

Every date below is a literal that can be checked against a calendar. Week numbers follow the ISO
rule (Monday first, week 1 holds the first Thursday of the year), so the rows that matter are the
ones at the turn of a year, where the ISO year and the calendar year differ, and the year that has
a 53rd week.
"""

from __future__ import annotations

from datetime import date

import pytest

from analyst_iv_diagnose.periods import (
    DateRange,
    PeriodError,
    Windows,
    build_windows,
    earlier_windows,
    parse_instant,
    parse_period,
    weekday_counts,
)


def span(first: str, last: str | None = None) -> DateRange:
    """The range from one ISO date to another, or the one day."""
    return DateRange(first=date.fromisoformat(first), last=date.fromisoformat(last or first))


# The case: week 48 of 2026 against week 47, and week 46 before that.
CURRENT = span("2026-11-23", "2026-11-29")
BASE = span("2026-11-16", "2026-11-22")
BEFORE = span("2026-11-09", "2026-11-15")


@pytest.mark.parametrize(
    ("text", "first", "last"),
    [
        ("2026-11-23", "2026-11-23", "2026-11-23"),
        ("2028-02-29", "2028-02-29", "2028-02-29"),
        ("2026-11-23..2026-11-29", "2026-11-23", "2026-11-29"),
        ("2026-11-23..2026-11-23", "2026-11-23", "2026-11-23"),
        ("2028-02-28..2028-03-01", "2028-02-28", "2028-03-01"),
        ("2026-W48", "2026-11-23", "2026-11-29"),
        ("2026-W01", "2025-12-29", "2026-01-04"),
        ("2026-W53", "2026-12-28", "2027-01-03"),
        ("2021-W52", "2021-12-27", "2022-01-02"),
        ("2027-W01", "2027-01-04", "2027-01-10"),
    ],
)
def test_a_period_is_a_date_a_range_or_an_iso_week(text, first, last):
    assert parse_period(text) == span(first, last)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "last week",
        " 2026-11-23",
        "2026-11-23 ",
        "2026-11-23\n",
        "2026-11-23T00:00",
        "20261123",
        "26-11-23",
        "2026-1-23",
        "2026-11-3",
        "\uff12\uff10\uff12\uff16-11-23",
        "2026-02-29",
        "2026-11-31",
        "2026-13-01",
        "2026-11-00",
        "0000-01-01",
        "2026-W48-1",
        "2026W48",
        "2026-w48",
        "2026-W4",
        "2026-W\uff14\uff18",
        "2026-W00",
        "2026-W54",
        "2025-W53",
        "9999-W52",
        "2026-11-29..2026-11-23",
        "2026-11-23..",
        "..2026-11-29",
        "2026-11-23...2026-11-29",
        "2026-11-23 .. 2026-11-29",
        "2026-11-23/2026-11-29",
        "2026-11-23..2026-11-29..2026-12-05",
        "2026-11-23..2026-W48",
        "2026-W47..2026-W48",
    ],
)
def test_text_outside_the_grammar_is_not_a_period(text):
    with pytest.raises(PeriodError):
        parse_period(text)


@pytest.mark.parametrize(
    ("text", "seconds"),
    [
        ("2026-11-29 14:00", 14 * 3600),
        ("2026-11-29T14:00", 14 * 3600),
        ("2026-11-29 14:00:30", 14 * 3600 + 30),
        ("2026-11-29 00:00", 0),
        ("2026-11-29 23:59:59", 86_399),
    ],
)
def test_an_instant_is_a_day_and_the_seconds_since_midnight(text, seconds):
    assert parse_instant(text) == (date(2026, 11, 29), seconds)


@pytest.mark.parametrize(
    "text",
    [
        "2026-11-29",
        "2026-11-29 14",
        "2026-11-29 4:00",
        "2026-11-29 24:00",
        "2026-11-29 14:60",
        "2026-11-29 14:00:60",
        "2026-11-29  14:00",
        "2026-11-29t14:00",
        "2026-11-29 14:00Z",
        "2026-11-29 14:00+01:00",
        "2026-11-29 14:00:00.5",
        "2026-11-29 14:00\n",
        "2026-11-31 14:00",
        "2026-11-29 \uff11\uff14:00",
    ],
)
def test_text_outside_the_grammar_is_not_an_instant(text):
    with pytest.raises(PeriodError):
        parse_instant(text)


@pytest.mark.parametrize(
    ("first", "last", "days", "iso", "week"),
    [
        ("2026-11-23", "2026-11-29", 7, "2026-11-23..2026-11-29", "2026-W48"),
        ("2026-01-05", "2026-01-11", 7, "2026-01-05..2026-01-11", "2026-W02"),
        ("2025-12-29", "2026-01-04", 7, "2025-12-29..2026-01-04", "2026-W01"),
        ("2026-12-28", "2027-01-03", 7, "2026-12-28..2027-01-03", "2026-W53"),
        ("0001-01-01", "0001-01-07", 7, "0001-01-01..0001-01-07", "0001-W01"),
        ("2026-11-22", "2026-11-22", 1, "2026-11-22", None),
        ("2026-11-23", "2026-11-23", 1, "2026-11-23", None),
        ("2026-11-24", "2026-11-30", 7, "2026-11-24..2026-11-30", None),
        ("2026-11-23", "2026-12-06", 14, "2026-11-23..2026-12-06", None),
    ],
)
def test_a_range_counts_prints_and_names_itself(first, last, days, iso, week):
    window = span(first, last)
    assert (window.days, window.iso(), window.week_label()) == (days, iso, week)


def test_dates_lists_every_day_in_order():
    assert span("2026-11-29", "2026-12-02").dates() == (
        date(2026, 11, 29),
        date(2026, 11, 30),
        date(2026, 12, 1),
        date(2026, 12, 2),
    )


def test_seven_days_that_are_not_an_iso_week_still_make_windows():
    current, base = span("2026-11-24", "2026-11-30"), span("2026-11-17", "2026-11-23")
    assert build_windows(current, base, "week_over_week") == Windows(
        current=current, base=base, before=span("2026-11-10", "2026-11-16"), basis="week_over_week"
    )


@pytest.mark.parametrize(
    ("current", "base", "basis"),
    [
        (CURRENT, span("2026-11-09", "2026-11-15"), "week_over_week"),
        (CURRENT, span("2026-11-17", "2026-11-23"), "week_over_week"),
        (CURRENT, span("2026-11-30", "2026-12-06"), "week_over_week"),
        (CURRENT, CURRENT, "week_over_week"),
        (CURRENT, span("2026-11-22"), "week_over_week"),
        (CURRENT, span("2026-11-16", "2026-11-23"), "week_over_week"),
        (CURRENT, BASE, "day_vs_week_earlier"),
        (span("2026-11-29"), span("2026-11-22"), "week_over_week"),
        (span("2026-11-29"), span("2026-11-21"), "day_vs_week_earlier"),
        (span("2026-11-24", "2026-11-29"), span("2026-11-17", "2026-11-22"), "week_over_week"),
        (span("2026-11-23", "2026-11-30"), span("2026-11-16", "2026-11-23"), "week_over_week"),
        (
            span("2026-11-23", "2026-11-24"),
            span("2026-11-16", "2026-11-17"),
            "day_vs_week_earlier",
        ),
        # the window before the base would start before the first day of the calendar
        (span("0001-01-08", "0001-01-14"), span("0001-01-01", "0001-01-07"), "week_over_week"),
        (span("0001-01-03"), span("0001-01-01"), "day_vs_week_earlier"),
    ],
)
def test_windows_that_do_not_fit_the_basis_are_not_built(current, base, basis):
    assert build_windows(current, base, basis) is None


@pytest.mark.parametrize(
    ("window", "counts"),
    [
        (CURRENT, (1, 1, 1, 1, 1, 1, 1)),
        (span("2026-11-25"), (0, 0, 1, 0, 0, 0, 0)),
        (span("2026-11-23", "2026-12-02"), (2, 2, 2, 1, 1, 1, 1)),
    ],
)
def test_weekday_counts_start_on_monday(window, counts):
    assert weekday_counts(window) == counts


@pytest.mark.parametrize(
    ("windows", "n", "earlier"),
    [
        (
            Windows(current=CURRENT, base=BASE, before=BEFORE, basis="week_over_week"),
            3,
            [
                ("2026-11-02", "2026-11-08"),
                ("2026-10-26", "2026-11-01"),
                ("2026-10-19", "2026-10-25"),
            ],
        ),
        (
            Windows(
                current=span("2026-11-29"),
                base=span("2026-11-22"),
                before=span("2026-11-15"),
                basis="day_vs_week_earlier",
            ),
            2,
            [("2026-11-08", "2026-11-08"), ("2026-11-01", "2026-11-01")],
        ),
    ],
)
def test_earlier_windows_step_back_a_week_each_newest_first(windows, n, earlier):
    assert earlier_windows(windows, n) == tuple(span(*pair) for pair in earlier)
