"""The ratio split, its two effects and the reversal flag, and what the reader and the data checks
make of a ratio table.

The case has no ratio table, so every table is written here. The reference values are the
published ones (Das Gupta 1993, Census P23-186, Example 5.1; the day-1 retention counts of the
case); every other expected figure is typed by hand, apart from the code.
"""

from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction

import pytest

from analyst_iv_diagnose.decompose import (
    TotalEffects,
    analyse,
    ratio_splits,
    window_value,
)
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.periods import build_windows
from analyst_iv_diagnose.quality import run_checks
from analyst_iv_diagnose.readers.breakdown import Breakdown, Row, read_breakdown
from analyst_iv_diagnose.readers.table import read_table

HEADER = read_header(
    "metric: Day-1 retention of installs\n"
    "definition: installs that return on day 1, over installs, per install day\n"
    "current: 2026-11-23..2026-11-29\n"
    "base: 2026-11-16..2026-11-22\n"
    "basis: week_over_week\n"
    "as_of: 2026-12-01\n"
    "time_zone: UTC\n",
    source="header.md",
    flags={},
).header
WINDOWS = build_windows(HEADER.current, HEADER.base, HEADER.basis)
BASE, CURRENT = "2026-W47", "2026-W48"
NEGATIVE = "is negative; a count cannot be below 0"


def read(text):
    return read_breakdown(read_table("breakdown.csv", text.encode()), HEADER)


def table(columns, rows):
    """A ratio table: the dimension columns, then (period, *dims, numerator, denominator) rows."""
    head = ",".join(["period", *columns, "numerator", "denominator"])
    return read("\n".join([head, *(",".join(map(str, row)) for row in rows)]) + "\n")


def weeks(columns, base, current):
    """The case's two weeks, one period each, from the (*dims, numerator, denominator) cells."""
    rows = [(BASE, *cell) for cell in base] + [(CURRENT, *cell) for cell in current]
    return table(columns, rows)


def platforms(base, current):
    return weeks(("platform",), base, current)


def percent(value, places=2):
    return round(float(value * 100), places)


def checked(data, name):
    return {check.name: check for check in run_checks(HEADER, WINDOWS, data)}[name]


# Das Gupta 1993, Example 5.1: 13 age groups, 1970 and 1985, as (share of the population in
# percent, rate) for 1970 and then for 1985.
DAS_GUPTA = [
    ("12.9", "1.9", "10.1", "2.2"),
    ("10.9", "25.8", "11.2", "24.3"),
    ("9.5", "45.7", "11.6", "45.8"),
    ("8.0", "49.6", "10.9", "52.5"),
    ("7.8", "51.2", "9.4", "56.1"),
    ("8.4", "51.6", "7.7", "55.6"),
    ("8.6", "51.8", "6.3", "56.0"),
    ("7.8", "54.9", "6.0", "57.4"),
    ("7.0", "58.7", "6.3", "57.2"),
    ("5.9", "60.4", "5.9", "61.2"),
    ("4.7", "62.8", "5.1", "63.9"),
    ("3.6", "66.6", "4.0", "68.6"),
    ("4.9", "66.8", "5.5", "72.2"),
]


def printed(value, text):
    """The exact value rounds to the printed figure (a tie at the last decimal counts)."""
    decimals = len(text.partition(".")[2])
    return abs(value - Fraction(text)) <= Fraction(5, 10 ** (decimals + 1))


def test_das_gupta_example_5_1_gives_the_printed_composition_and_rate_effects():
    rows = []
    for index, (share0, rate0, share1, rate1) in enumerate(DAS_GUPTA, start=1):
        age = f"age{index:02d}"
        rows.append((BASE, age, Decimal(share0) * Decimal(rate0), share0))
        rows.append((CURRENT, age, Decimal(share1) * Decimal(rate1), share1))
    data = table(("age",), rows)

    (split,) = ratio_splits(data, WINDOWS)

    crude0 = window_value(data, WINDOWS, aggregation=None, which="W0")
    crude1 = window_value(data, WINDOWS, aggregation=None, which="W1")
    age_structure = [(row.share_base + row.share_current) / 2 for row in split.rows]
    rates = [(row.rate_base + row.rate_current) / 2 for row in split.rows]
    figures = {
        "crude 1970": (crude0, "44.727"),
        "crude 1985": (crude1, "47.694"),
        "composition effect": (split.mix_effect_pp, "1.227"),
        "rate effect": (split.rate_effect_pp, "1.740"),
        "age-standardised 1970": (
            sum(w * row.rate_base for w, row in zip(age_structure, split.rows, strict=True)),
            "45.331",
        ),
        "age-standardised 1985": (
            sum(w * row.rate_current for w, row in zip(age_structure, split.rows, strict=True)),
            "47.071",
        ),
        "rate-standardised 1970": (
            sum(row.share_base * r for r, row in zip(rates, split.rows, strict=True)),
            "45.588",
        ),
        "rate-standardised 1985": (
            sum(row.share_current * r for r, row in zip(rates, split.rows, strict=True)),
            "46.815",
        ),
    }
    assert [name for name, (value, text) in figures.items() if not printed(value, text)] == []
    assert split.rate_effect_pp + split.mix_effect_pp == crude1 - crude0
    assert not split.reversal


D1_BASE = [("iOS", 1762, 3974), ("Android", 652, 2464)]
D1_CURRENT = [("iOS", 922, 2011), ("Android", 640, 2400)]


def test_day_one_retention_of_the_case_falls_although_each_platform_rises():
    got = analyse(platforms(D1_BASE, D1_CURRENT), WINDOWS, HEADER)

    (split,) = got.ratio
    moved = got.movement
    assert (moved.kind, percent(moved.base), percent(moved.current), percent(moved.change_pp)) == (
        "ratio",
        37.50,
        35.41,
        -2.08,
    )
    assert (moved.change, moved.change_pct) == (None, None)
    assert (percent(split.rate_effect_pp), percent(split.mix_effect_pp), split.reversal) == (
        0.91,
        -2.99,
        True,
    )
    # By the size of the rate term, not by name: iOS first.
    assert [(row.seg, row.rank, row.rate_change_pp > 0) for row in split.rows] == [
        ("platform=iOS", 1, True),
        ("platform=Android", 2, True),
    ]
    assert {
        row.seg: (percent(row.share_base, 1), percent(row.share_current, 1)) for row in split.rows
    } == {
        "platform=iOS": (61.7, 45.6),
        "platform=Android": (38.3, 54.4),
    }
    assert got.effects.numerator_effect_pp + got.effects.denominator_effect_pp == moved.change_pp
    assert (got.additive, got.funnel, got.daily) == ((), (), {})


def test_a_segment_is_valued_by_its_own_counts_and_the_total_row_is_not_a_segment():
    # The current total row is not the sum of its parts (a check of its own finds that): it is
    # still the whole.
    with_total = platforms(
        D1_BASE + [("(total)", 2414, 6438)], D1_CURRENT + [("(total)", 1600, 4500)]
    )

    assert window_value(
        with_total, WINDOWS, aggregation=None, which="W1", seg="platform=iOS"
    ) == Fraction(922, 2011)
    assert window_value(with_total, WINDOWS, aggregation=None, which="W1") == Fraction(16, 45)
    assert ratio_splits(with_total, WINDOWS) == ratio_splits(
        platforms(D1_BASE, D1_CURRENT), WINDOWS
    )


ENTRY_EXIT_BASE = [("A", 10, 20), ("Z", 6, 10), ("D", 0, 0)]
ENTRY_EXIT_CURRENT = [("A", 15, 20), ("C", 4, 10), ("D", 0, 0)]


def test_a_segment_in_one_window_only_takes_the_other_rate_and_has_no_rate_term():
    (split,) = ratio_splits(platforms(ENTRY_EXIT_BASE, ENTRY_EXIT_CURRENT), WINDOWS)

    rows = {row.seg: row for row in split.rows}
    # D has nothing in either window: it is no segment of the split. Z, which leaves, is written
    # before C, which enters, but the rows without a rate term are in the order of their names.
    assert [row.seg for row in split.rows] == ["platform=A", "platform=C", "platform=Z"]
    assert split.entry_exit == ("platform=C", "platform=Z")
    assert (split.rate_effect_pp, split.mix_effect_pp) == (Fraction(1, 6), Fraction(-1, 15))
    exit_row, entry_row = rows["platform=Z"], rows["platform=C"]
    assert (
        exit_row.rate_base,
        exit_row.rate_current,
        exit_row.share_base,
        exit_row.share_current,
        exit_row.rate_term_pp,
    ) == (Fraction(3, 5), Fraction(3, 5), Fraction(1, 3), 0, 0)
    assert (
        entry_row.rate_base,
        entry_row.rate_current,
        entry_row.share_base,
        entry_row.share_current,
        entry_row.rate_term_pp,
    ) == (Fraction(2, 5), Fraction(2, 5), 0, Fraction(1, 3), 0)


@pytest.mark.parametrize(
    ("base", "current", "reversal"),
    [
        pytest.param(
            [("A", 33, 50), ("B", 22, 100)],
            [("A", 60, 100), ("B", 10, 50)],
            True,
            id="both-rates-fall-the-rate-rises",
        ),
        pytest.param(
            [("A", 60, 100), ("B", 10, 50)],
            [("A", 30, 50), ("B", 22, 100)],
            False,
            id="one-rate-does-not-move",
        ),
        pytest.param(
            [("A", 60, 100)],
            [("A", 66, 100), ("B", 2, 100)],
            False,
            id="one-segment-with-a-rate-in-both-windows",
        ),
        pytest.param(
            [("A", 60, 100), ("B", 10, 50), ("C", 30, 100)],
            [("A", 33, 50), ("B", 22, 100), ("D", 5, 50)],
            True,
            id="a-segment-that-leaves-and-one-that-enters-are-not-compared",
        ),
    ],
)
def test_the_rate_moves_against_every_segment_only_when_two_segments_all_move_against_it(
    base, current, reversal
):
    (split,) = ratio_splits(platforms(base, current), WINDOWS)

    assert split.reversal is reversal


def test_offsetting_segments_show_in_the_rate_terms_and_not_in_the_effects():
    base = [("A", 60, 100), ("B", 40, 100)]
    current = [("A", 40, 100), ("B", 60, 100)]

    (split,) = ratio_splits(platforms(base, current), WINDOWS)

    assert (split.rate_effect_pp, split.mix_effect_pp) == (0, 0)
    # The terms are of one size: they are ranked by size, so by name, and not by sign.
    assert [(row.seg, row.rate_term_pp) for row in split.rows] == [
        ("platform=A", Fraction(-1, 10)),
        ("platform=B", Fraction(1, 10)),
    ]
    assert split.reversal is False


def test_the_splits_are_each_dimension_in_column_order_then_the_crossed_cells():
    base = [
        ("iOS", "US", 10, 40),
        ("iOS", "ROW", 20, 50),
        ("Android", "US", 5, 10),
        ("Android", "ROW", 8, 20),
    ]
    current = [
        ("iOS", "US", 8, 30),
        ("iOS", "ROW", 26, 60),
        ("Android", "US", 6, 12),
        ("Android", "ROW", 9, 18),
    ]
    data = weeks(("platform", "country"), base, current)

    splits = ratio_splits(data, WINDOWS)

    change = window_value(data, WINDOWS, aggregation=None, which="W1") - window_value(
        data, WINDOWS, aggregation=None, which="W0"
    )
    assert [split.dim for split in splits] == ["platform", "country", "(crossed)"]
    assert [sorted(row.seg for row in split.rows) for split in splits] == [
        ["platform=Android", "platform=iOS"],
        ["country=ROW", "country=US"],
        [
            "platform=Android;country=ROW",
            "platform=Android;country=US",
            "platform=iOS;country=ROW",
            "platform=iOS;country=US",
        ],
    ]
    assert [split.rate_effect_pp + split.mix_effect_pp for split in splits] == [change] * 3


def day_rows(base, current):
    """Day rows of the two windows from the (numerator, denominator) of each of the 14 days."""
    first = date(2026, 11, 16)
    return [
        ((first + timedelta(days=n)).isoformat(), a, b) for n, (a, b) in enumerate(base + current)
    ]


def test_a_window_is_the_ratio_of_its_sums_and_a_day_without_a_denominator_has_no_rate():
    # Base: one day of 1 over 2, six days of 1 over 10: the mean of the daily rates (0.157) is not
    # the ratio of the sums (7 over 62). Current: six days of 3 over 10 and a day with nothing.
    data = table((), day_rows([(1, 2)] + [(1, 10)] * 6, [(3, 10)] * 6 + [(0, 0)]))

    got = analyse(data, WINDOWS, HEADER)

    assert (got.movement.base, got.movement.current) == (Fraction(7, 62), Fraction(3, 10))
    assert got.ratio == ()
    assert got.effects == TotalEffects(
        numerator_effect_pp=Fraction(671, 3720), denominator_effect_pp=Fraction(25, 3720)
    )
    assert set(got.daily) == {"all"}
    assert got.daily["all"][date(2026, 11, 16)] == Fraction(1, 2)
    assert got.daily["all"][date(2026, 11, 17)] == Fraction(1, 10)
    assert len(got.daily["all"]) == 13
    assert date(2026, 11, 29) not in got.daily["all"]


def test_a_ratio_has_a_series_of_rates_by_day_for_each_segment_and_for_the_whole():
    first = date(2026, 11, 16)
    days = [first + timedelta(days=n) for n in range(14)]
    rows = []
    for n, day in enumerate(days):
        ios, android = (n + 1, 4), (0, 0) if n == 13 else (1, 2)
        total = (ios[0] + android[0], ios[1] + android[1])
        rows += [(day, "iOS", *ios), (day, "Android", *android), (day, "(total)", *total)]

    got = analyse(table(("platform",), rows), WINDOWS, HEADER)

    assert got.daily == {
        "platform=iOS": {day: Fraction(n + 1, 4) for n, day in enumerate(days)},
        "platform=Android": {day: Fraction(1, 2) for day in days[:13]},
        "all": {day: Fraction(n + 2, 6) for n, day in enumerate(days[:13])}
        | {days[13]: Fraction(7, 2)},
    }


@pytest.mark.parametrize(
    ("base", "current", "window"),
    [
        pytest.param([("A", 0, 0)], [("A", 1, 2)], "2026-11-16..2026-11-22", id="in-the-base"),
        pytest.param([("A", 1, 2)], [("A", 0, 0)], "2026-11-23..2026-11-29", id="in-the-current"),
    ],
)
def test_a_window_with_no_denominator_has_no_rate(base, current, window):
    with pytest.raises(ValueError) as caught:
        analyse(platforms(base, current), WINDOWS, HEADER)

    assert str(caught.value) == f"the denominator of {window} is 0, so no rate is defined"


def test_ratio_rows_are_typed_exactly_and_a_zero_denominator_is_read_not_repaired():
    got = read(
        "period,platform,numerator,denominator\n"
        "2026-W48,iOS,3,4\n"
        "2026-W48,Android,0,0\n"
        "2026-W47,iOS,1.5,007\n"
    )

    assert got == Breakdown(
        kind="ratio",
        grain="week",
        dimensions=("platform",),
        rows=(
            Row(
                period="2026-W48",
                dims=("iOS",),
                value=Fraction(3, 4),
                numerator=Fraction(3),
                denominator=Fraction(4),
                step=None,
                line=2,
            ),
            Row(
                period="2026-W48",
                dims=("Android",),
                value=None,
                numerator=Fraction(0),
                denominator=Fraction(0),
                step=None,
                line=3,
            ),
            Row(
                period="2026-W47",
                dims=("iOS",),
                value=Fraction(3, 14),
                numerator=Fraction(3, 2),
                denominator=Fraction(7),
                step=None,
                line=4,
            ),
        ),
    )


@pytest.mark.parametrize(
    ("column", "cell", "reason"),
    [
        pytest.param("numerator", "-1", NEGATIVE, id="negative-numerator"),
        pytest.param("numerator", "1,5", "uses a decimal comma; write it with a point", id="comma"),
    ],
)
def test_a_count_that_is_not_a_plain_number_from_zero_up_is_refused(column, cell, reason):
    cells = {"numerator": "1", "denominator": "2", column: f'"{cell}"'}
    text = (
        "period,platform,numerator,denominator\n"
        f"2026-W48,iOS,{cells['numerator']},{cells['denominator']}\n"
    )

    with pytest.raises(InputError) as caught:
        read(text)

    assert str(caught.value) == f"breakdown.csv: row 2, column {column}: {cell} {reason}"


def test_a_numerator_over_no_denominator_fails_rows_complete():
    data = platforms([("iOS", 1, 4), ("Android", 2, 0)], [("iOS", 2, 4), ("Android", 0, 0)])

    check = checked(data, "rows_complete")

    assert (check.state, check.reason) == (
        "failed",
        "2026-W47 platform=Android has a numerator and no denominator at row 3",
    )


@pytest.mark.parametrize(
    "total",
    [
        pytest.param((8, 12), id="the-numerators-differ"),
        pytest.param((7, 13), id="the-denominators-differ"),
    ],
)
def test_the_numerators_and_the_denominators_of_the_parts_each_add_up_to_the_total_row(total):
    """The parts of the base week add up (1 + 2 over 4 + 6), and the current ones to 7 over 12."""
    base = [("iOS", 1, 4), ("Android", 2, 6), ("(total)", 3, 10)]
    current = [("iOS", 3, 5), ("Android", 4, 7), ("(total)", *total)]

    check = checked(platforms(base, current), "parts_sum_to_total")

    assert (check.state, check.reason) == (
        "failed",
        "the parts of 2026-W48 do not sum to the (total) row",
    )
