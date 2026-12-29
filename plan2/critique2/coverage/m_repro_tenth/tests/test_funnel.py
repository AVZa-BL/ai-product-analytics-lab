"""The exact Shapley engine, the funnel it splits, and what the reader and the data checks make of
a funnel table.

The case has no funnel table, so every table is written here. The reference values are the
published ones (Das Gupta 1993, Census P23-186, Examples 2.1 to 2.3); the engine is also held to
its definition, the average over every order of the factors, written again below. Every other
expected figure is typed by hand, apart from the code.
"""

from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction
from itertools import permutations
from math import prod

import pytest

from analyst_iv_diagnose.decompose import FunnelStep, analyse, funnel, shapley
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.periods import build_windows
from analyst_iv_diagnose.quality import run_checks
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.table import read_table

STEPS = ("Visit", "Cart", "Checkout", "Purchase")
HEADER = read_header(
    "metric: Purchase conversion\n"
    "definition: users who purchase, over users who visit, per day\n"
    "current: 2026-11-23..2026-11-29\n"
    "base: 2026-11-16..2026-11-22\n"
    "basis: week_over_week\n"
    f"funnel_steps: {' > '.join(STEPS)}\n"
    "as_of: 2026-12-01\n"
    "time_zone: UTC\n",
    source="header.md",
    flags={},
).header
WINDOWS = build_windows(HEADER.current, HEADER.base, HEADER.basis)
BASE, CURRENT = "2026-W47", "2026-W48"
FILE = "breakdown.csv"
NESTED = (1000, 600, 300, 150)
LATER = (1000, 500, 300, 180)


def read(text, header=HEADER):
    return read_breakdown(read_table(FILE, text.encode()), header)


def table(rows, columns=(), header=HEADER):
    """A funnel table: the dimension columns, then (period, *dims, step, users) rows."""
    head = ",".join(["period", *columns, "step", "value"])
    return read("\n".join([head, *(",".join(map(str, row)) for row in rows)]) + "\n", header)


def weeks(base, current, steps=STEPS):
    """The case's two weeks, from the users at each step (first to last) of each window."""
    rows = [
        (period, step, users)
        for period, counts in ((BASE, base), (CURRENT, current))
        for step, users in zip(steps, counts, strict=True)
    ]
    return table(rows, header=replace(HEADER, funnel_steps=steps))


def checked(data, name):
    return {check.name: check for check in run_checks(HEADER, WINDOWS, data)}[name]


# Das Gupta 1993, Examples 2.1 to 2.3: the factors of a product, in the base and in the current
# period, with the published effect of each factor and of the whole change.
EXAMPLES = [
    pytest.param(
        ("10930", "0.717892"),
        ("16591", "0.825974"),
        ("4369.91", "1487.26"),
        "5857.17",
        id="example-2.1",
    ),
    pytest.param(
        ("51.76746", "0.45919", "0.52638"),
        ("84.90502", "0.75756", "0.51065"),
        ("10.440", "10.559", "-0.666"),
        "20.333",
        id="example-2.2",
    ),
    pytest.param(
        ("25.3", "0.214", "0.279", "0.949"),
        ("32.7", "0.290", "0.473", "0.986"),
        ("0.689", "0.812", "1.383", "0.105"),
        "2.989",
        id="example-2.3",
    ),
]


@pytest.mark.parametrize(("base", "current", "effects", "total"), EXAMPLES)
def test_shapley_gives_the_published_effects_of_each_factor_and_of_the_change(
    base, current, effects, total
):
    got = shapley(tuple(map(Fraction, base)), tuple(map(Fraction, current)))

    # The inputs are printed rounded, so the figures agree to one unit of the last printed decimal.
    unit = Fraction(1, 10 ** len(total.partition(".")[2]))
    values = [*got, sum(got)]
    printed = [*effects, total]
    assert [
        (v, p) for v, p in zip(values, printed, strict=True) if abs(v - Fraction(p)) > unit
    ] == []


def by_definition(base, current):
    """The change each factor causes, averaged over every order in which the factors change."""
    totals = [Fraction(0)] * len(base)
    orders = list(permutations(range(len(base))))
    for order in orders:
        state = list(base)
        for k in order:
            before = prod(state)
            state[k] = current[k]
            totals[k] += prod(state) - before
    return tuple(total / len(orders) for total in totals)


F = Fraction


def test_shapley_is_the_average_over_orders_adds_up_exactly_and_changes_sign_with_the_periods():
    # Five factors, the most a funnel of six steps has; a zero in the base and another in the
    # current period, one factor above 1.
    base = (F(0), F(1, 2), F(2, 3), F(3, 4), F(4, 5))
    current = (F(2), F(1, 3), F(5, 7), F(0), F(1, 9))

    got = shapley(base, current)

    assert got == by_definition(base, current)
    assert sum(got) == prod(current) - prod(base)
    assert shapley(current, base) == tuple(-value for value in got)


def steps_of(base_rates, current_rates, contributions):
    return tuple(
        FunnelStep(step=step, rate_base=b, rate_current=c, contribution_pp=x)
        for step, b, c, x in zip(STEPS[1:], base_rates, current_rates, contributions, strict=True)
    )


# The rates of the steps are 3/5, 1/2, 1/2 in the base and 1/2, 3/5, 3/5 in the current period:
# 3/20 and 9/50 end to end. The last row has nobody past the first step in the base at all.
FUNNELS = [
    pytest.param(
        NESTED,
        LATER,
        steps_of(
            (F(3, 5), F(1, 2), F(1, 2)),
            (F(1, 2), F(3, 5), F(3, 5)),
            (F(-91, 3000), F(181, 6000), F(181, 6000)),
        ),
        id="a-nested-funnel",
    ),
    pytest.param(
        (1000, 0, 0, 0),
        LATER,
        steps_of(
            (F(0), F(0), F(0)),
            (F(1, 2), F(3, 5), F(3, 5)),
            (F(3, 50), F(3, 50), F(3, 50)),
        ),
        id="nobody-past-the-first-step-in-the-base",
    ),
]


@pytest.mark.parametrize(("base", "current", "expected"), FUNNELS)
def test_each_step_gets_its_exact_share_of_the_end_to_end_change(base, current, expected):
    got = funnel(weeks(base, current), WINDOWS, STEPS)

    assert got == expected
    assert sum(step.contribution_pp for step in got) == Fraction(
        current[-1], current[0]
    ) - Fraction(base[-1], base[0])
    mirror = funnel(weeks(current, base), WINDOWS, STEPS)
    assert [step.contribution_pp for step in mirror] == [-step.contribution_pp for step in got]


def ladder(count):
    """A funnel of `count` steps S0, S1, ... whose users fall by 100 a step, and by 90 later."""
    names = tuple(f"S{k}" for k in range(count))
    data = weeks(
        [1000 - 100 * k for k in range(count)], [1000 - 90 * k for k in range(count)], names
    )
    return data, names


def test_a_funnel_has_at_most_six_steps():
    data, names = ladder(6)
    got = funnel(data, WINDOWS, names)
    assert len(got) == 5
    assert sum(step.contribution_pp for step in got) == Fraction(55, 100) - Fraction(50, 100)

    data, names = ladder(7)
    with pytest.raises(ValueError) as caught:
        funnel(data, WINDOWS, names)
    assert str(caught.value) == "a funnel has at most 6 steps, and funnel_steps names 7"


def test_a_window_with_no_users_at_the_first_step_has_no_rate():
    with pytest.raises(ValueError) as caught:
        funnel(weeks((0, 0, 0, 0), LATER), WINDOWS, STEPS)

    assert str(caught.value) == (
        "the first step of 2026-11-16..2026-11-22 has no users, so no rate is defined"
    )


def day_table():
    """Fourteen days of two platforms and their (total) rows, as 7 times the funnels above split
    60 to 40."""
    first = date(2026, 11, 16)
    rows = []
    for n in range(14):
        day = (first + timedelta(days=n)).isoformat()
        for step, users in zip(STEPS, NESTED if n < 7 else LATER, strict=True):
            rows += [
                (day, "iOS", step, users * 6 // 10),
                (day, "Android", step, users * 4 // 10),
                (day, "(total)", step, users),
            ]
    return table(rows, columns=("platform",))


def test_the_analysis_of_a_funnel_sums_the_other_dimensions_away_and_has_a_series_by_day():
    got = analyse(day_table(), WINDOWS, HEADER)

    moved = got.movement
    assert (moved.kind, moved.base, moved.current, moved.change_pp) == (
        "funnel",
        Fraction(3, 20),
        Fraction(9, 50),
        Fraction(3, 100),
    )
    assert (moved.change, moved.change_pct) == (None, None)
    assert [step.contribution_pp for step in got.funnel] == [
        Fraction(-91, 3000),
        Fraction(181, 6000),
        Fraction(181, 6000),
    ]
    assert (got.additive, got.ratio, got.effects) == ((), (), None)
    assert got.daily == {
        "all": {
            date(2026, 11, 16) + timedelta(days=n): Fraction(3, 20) if n < 7 else Fraction(9, 50)
            for n in range(14)
        }
    }


def test_a_funnel_without_funnel_steps_in_the_header_is_read_and_then_asks_for_them():
    header = replace(HEADER, funnel_steps=())
    data = read("period,step,value\n2026-W48,Browse,3\n", header)

    assert data.rows[0].step == "Browse"
    with pytest.raises(ValueError) as caught:
        analyse(data, WINDOWS, header)
    assert (
        str(caught.value) == "a funnel breakdown needs funnel_steps: the step names, first to last"
    )


STEP_WORDS = "is not one of the funnel steps Visit > Cart > Checkout > Purchase"
NEGATIVE = "is negative; a count cannot be below 0"


@pytest.mark.parametrize(
    ("text", "message"),
    [
        pytest.param(
            "period,step,value\n2026-W48,Visit,-3\n",
            f"{FILE}: row 2, column value: -3 {NEGATIVE}",
            id="a-negative-count",
        ),
        pytest.param(
            "period,step,value\n2026-W48,,3\n",
            f"{FILE}: row 2, column step: (empty) {STEP_WORDS}",
            id="an-empty-step",
        ),
        pytest.param(
            "period,step,numerator,denominator\n2026-W48,Visit,3,4\n",
            f"{FILE}: a step column needs a value column, the users at each step",
            id="a-step-column-with-no-value-column",
        ),
    ],
)
def test_a_funnel_table_that_cannot_be_read_is_refused_in_words(text, message):
    with pytest.raises(InputError) as caught:
        read(text)

    assert str(caught.value) == message


def rows_of(base, current, *, repeat=None, without=None):
    """Funnel rows of the two weeks, one row per step; `repeat` names a row to write twice, by its
    place among the eight, and `without` a step that has no row at all."""
    rows = [
        f"{period},{step},{users}"
        for period, counts in ((BASE, base), (CURRENT, current))
        for step, users in zip(STEPS, counts, strict=True)
        if step != without
    ]
    if repeat is not None:
        rows.append(rows[repeat])
    return "period,step,value\n" + "\n".join(rows) + "\n"


@pytest.mark.parametrize(
    ("text", "state", "reason"),
    [
        pytest.param(
            rows_of(NESTED, (1000, 500, 500, 180)), "passed", "", id="the-same-users-is-nested"
        ),
        pytest.param(
            rows_of(NESTED, (1000, 500, 300, 400)),
            "failed",
            "2026-W48 (total): Purchase has more users than Checkout",
            id="the-last-step-above-the-one-before",
        ),
        pytest.param(
            rows_of(NESTED, (1000, 1200, 300, 180)),
            "failed",
            "2026-W48 (total): Cart has more users than Visit",
            id="the-second-step-above-the-first",
        ),
        pytest.param(
            rows_of(NESTED, LATER, repeat=5),
            "failed",
            "2026-W48 (total), step Cart is repeated at row 10 (first at row 7)",
            id="a-step-written-twice",
        ),
        pytest.param(
            rows_of(NESTED, LATER, without="Cart"),
            "failed",
            "2 missing or duplicate rows; first: 2026-W47 has no row for (total), step Cart",
            id="a-step-of-the-header-with-no-row-in-any-period",
        ),
        pytest.param(
            "period,value\n2026-W47,5\n2026-W48,6\n",
            "passed",
            "",
            id="no-steps-in-an-additive-table",
        ),
    ],
)
def test_rows_complete_finds_steps_that_are_not_nested_repeated_or_missing(text, state, reason):
    check = checked(read(text), "rows_complete")

    assert (check.state, check.reason) == (state, reason)


def test_the_parts_of_each_step_add_up_to_the_total_row_of_the_step():
    """Each step is compared on its own: two steps off by one in opposite ways, in the current
    week, are errors although the steps together add up; the base week is whole."""
    rows = []
    for period, counts in ((BASE, NESTED), (CURRENT, LATER)):
        for position, (step, whole) in enumerate(zip(STEPS, counts, strict=True)):
            total = (1001, 499)[position] if period == CURRENT and position < 2 else whole
            rows += [
                (period, "iOS", step, whole * 6 // 10),
                (period, "Android", step, whole * 4 // 10),
                (period, "(total)", step, total),
            ]

    check = checked(table(rows, columns=("platform",)), "parts_sum_to_total")

    assert (check.state, check.reason) == (
        "failed",
        "the parts of 2026-W48 do not sum to the (total) row",
    )
