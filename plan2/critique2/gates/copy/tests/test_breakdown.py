"""The breakdown reader: what a row becomes, what it keeps as found and what it refuses.

The case's own breakdown is the fixture of the reading. The tables that hold holes (a missing day, a
repeated row, an absent cell) and every refusal are small tables written here, so that each
expected value is typed by hand, apart from the code.
"""

from datetime import date
from fractions import Fraction

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.readers.breakdown import Breakdown, Row, read_breakdown
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

NAME = "breakdown.csv"
HEADER = read_header(
    "metric: Daily active players\n"
    "definition: distinct players with a session on a UTC day, per day\n"
    "current: 2026-11-23..2026-11-29\n"
    "base: 2026-11-16..2026-11-22\n"
    "basis: week_over_week\n"
    "aggregation: sum\n"
    "as_of: 2026-12-01\n"
    "time_zone: UTC\n",
    source="header.md",
    flags={},
).header
PERIOD_WORDS = "an ISO date (2026-11-23) or an ISO week (2026-W48)"
NOT_A_NUMBER = "is not a number"
DECIMAL_COMMA = "uses a decimal comma; write it with a point"


def read(text: str) -> Breakdown:
    return read_breakdown(read_table(NAME, text.encode()), HEADER)


def refusal(text: str) -> InputError:
    with pytest.raises(InputError) as caught:
        read(text)
    return caught.value


def row(period, dims, value, line) -> Row:
    return Row(
        period=period,
        dims=dims,
        value=value,
        numerator=None,
        denominator=None,
        step=None,
        line=line,
    )


def test_the_case_breakdown_is_read_whole():
    path = file_set("A")["breakdown"]
    got = read_breakdown(read_table(path.name, path.read_bytes()), HEADER)

    assert (got.kind, got.grain, got.dimensions) == ("additive", "day", ("platform", "country"))
    # 98 days of four crossed cells and the total row of the day.
    assert len(got.rows) == 490
    assert got.rows[0] == row(date(2026, 8, 24), ("iOS", "US"), Fraction(2292), 2)
    assert got.rows[-1] == row(date(2026, 11, 29), ("(total)", "(total)"), Fraction(5201), 491)
    periods = got.periods()
    assert (len(periods), periods[0], periods[-1]) == (98, date(2026, 8, 24), date(2026, 11, 29))
    assert got.has_total_row()


# Nothing is repaired, guessed or put in order: the 24th has no rows, the 25th holds iOS/US twice
# (with two values) and no iOS/ROW, and the rows are not in the order of the days.
DAYS = (
    "period,platform,country,value\n"
    "2026-11-25,iOS,US,0.1\n"
    "2026-11-23,iOS,US,-7\n"
    "2026-11-25,iOS,US,12.50\n"
    "2026-11-23,iOS,ROW,007\n"
    "2026-11-23,iOS,(total),0\n"
)
WEEKS = "period,platform,value\n2026-W49,iOS,6\n2026-W48,iOS,5\n"


@pytest.mark.parametrize(
    ("text", "expected", "periods"),
    [
        pytest.param(
            DAYS,
            Breakdown(
                kind="additive",
                grain="day",
                dimensions=("platform", "country"),
                rows=(
                    row(date(2026, 11, 25), ("iOS", "US"), Fraction(1, 10), 2),
                    row(date(2026, 11, 23), ("iOS", "US"), Fraction(-7), 3),
                    row(date(2026, 11, 25), ("iOS", "US"), Fraction(25, 2), 4),
                    row(date(2026, 11, 23), ("iOS", "ROW"), Fraction(7), 5),
                    row(date(2026, 11, 23), ("iOS", "(total)"), Fraction(0), 6),
                ),
            ),
            (date(2026, 11, 23), date(2026, 11, 25)),
            id="days-with-a-gap-a-repeated-row-and-an-absent-cell",
        ),
        pytest.param(
            WEEKS,
            Breakdown(
                kind="additive",
                grain="week",
                dimensions=("platform",),
                rows=(
                    row("2026-W49", ("iOS",), Fraction(6), 2),
                    row("2026-W48", ("iOS",), Fraction(5), 3),
                ),
            ),
            ("2026-W48", "2026-W49"),
            id="weeks",
        ),
    ],
)
def test_rows_are_typed_exactly_and_kept_as_found(text, expected, periods):
    got = read(text)
    assert got == expected
    assert got.periods() == periods


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(
            "period,platform,country,value\n2026-11-23,iOS,US,1\n2026-11-23,(total),(total),1\n",
            True,
            id="a-total-row",
        ),
        pytest.param(
            "period,platform,country,value\n2026-11-23,iOS,(total),1\n",
            False,
            id="total-in-one-column-only",
        ),
        pytest.param("period,value\n2026-11-23,1\n", False, id="no-dimension-column"),
    ],
)
def test_a_total_row_has_total_in_every_dimension_column(text, expected):
    assert read(text).has_total_row() is expected


@pytest.mark.parametrize(
    ("cell", "reason"),
    [
        pytest.param("1e3", NOT_A_NUMBER, id="exponent"),
        pytest.param("+5", NOT_A_NUMBER, id="plus-sign"),
        pytest.param("5.", NOT_A_NUMBER, id="point-and-no-decimals"),
        pytest.param(".5", NOT_A_NUMBER, id="point-and-no-whole-part"),
        pytest.param("1/2", NOT_A_NUMBER, id="fraction"),
        pytest.param("1_000", NOT_A_NUMBER, id="underscore"),
        pytest.param("\u0663", NOT_A_NUMBER, id="digit-of-another-script"),
        pytest.param("--5", NOT_A_NUMBER, id="two-minus-signs"),
        pytest.param("5-", NOT_A_NUMBER, id="trailing-minus"),
        pytest.param("(5)", NOT_A_NUMBER, id="parentheses"),
        pytest.param("abc", NOT_A_NUMBER, id="text"),
        pytest.param("", NOT_A_NUMBER, id="empty"),
        pytest.param("1,5", DECIMAL_COMMA, id="decimal-comma"),
        pytest.param("1,234", DECIMAL_COMMA, id="thousands-comma"),
    ],
)
def test_a_value_outside_the_number_grammar_is_refused(cell, reason):
    text = f'period,platform,value\n2026-11-23,iOS,"{cell}"\n'
    shown = cell or "(empty)"
    assert str(refusal(text)) == f"{NAME}: row 2, column value: {shown} {reason}"


@pytest.mark.parametrize(
    ("rows", "problem"),
    [
        pytest.param(
            "2026-13-45,1\n", f"row 2, column period: 2026-13-45 is not {PERIOD_WORDS}", id="no-day"
        ),
        pytest.param(
            "23/11/2026,1\n",
            f"row 2, column period: 23/11/2026 is not {PERIOD_WORDS}",
            id="slashes",
        ),
        pytest.param(
            "2026-11-23..2026-11-29,1\n",
            f"row 2, column period: 2026-11-23..2026-11-29 is not {PERIOD_WORDS}",
            id="a-range-that-is-a-whole-week",
        ),
        pytest.param(
            ",1\n", f"row 2, column period: (empty) is not {PERIOD_WORDS}", id="empty-period"
        ),
        pytest.param(
            "2026-11-23,1\n2026-W48,1\n",
            "row 3, column period: 2026-W48 is a week but the first period is a day;"
            " one grain only",
            id="a-week-among-days",
        ),
        pytest.param(
            "2026-W48,1\n2026-11-23,1\n",
            "row 3, column period: 2026-11-23 is a day but the first period is a week;"
            " one grain only",
            id="a-day-among-weeks",
        ),
    ],
)
def test_a_period_that_is_not_one_iso_grain_is_refused(rows, problem):
    assert str(refusal("period,value\n" + rows)) == f"{NAME}: {problem}"


RESERVED_NAME = (
    "row 1, column {name}: {name} is a reserved name; a dimension cannot be called period, value,"
    " numerator, denominator or step"
)


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        pytest.param("platform,value\niOS,1\n", "has no column named period", id="no-period"),
        pytest.param(
            "period,platform\n2026-11-23,iOS\n",
            "needs a value column, or numerator and denominator columns",
            id="no-value",
        ),
        pytest.param(
            "period,numerator\n2026-11-23,1\n", "needs a denominator column", id="numerator-alone"
        ),
        pytest.param(
            "period,denominator\n2026-11-23,1\n", "needs a numerator column", id="denominator-alone"
        ),
        pytest.param(
            "period,value,numerator\n2026-11-23,1,1\n",
            "needs a denominator column",
            id="value-and-numerator",
        ),
        pytest.param(
            "period,value,numerator,denominator\n2026-11-23,1,1,1\n",
            "cannot use a value column with numerator and denominator columns",
            id="value-and-both",
        ),
        *(
            pytest.param(
                f"period,{name},value\n2026-11-23,x,1\n",
                RESERVED_NAME.format(name=name),
                id=f"dimension-called-{name}",
            )
            for name in ("Period", "Value", "Numerator", "Denominator", "Step")
        ),
    ],
)
def test_columns_that_make_no_breakdown_are_refused(text, reason):
    assert str(refusal(text)) == f"{NAME}: {reason}"


def test_several_bad_cells_are_counted_and_the_first_is_named():
    text = "period,platform,value\n2026-11-23x,iOS,1x\n2026-11-24,iOS,2\n2026-11-25,iOS,y\n"
    problems = [
        f"{NAME}: row 2, column period: 2026-11-23x is not {PERIOD_WORDS}",
        f"{NAME}: row 2, column value: 1x {NOT_A_NUMBER}",
        f"{NAME}: row 4, column value: y {NOT_A_NUMBER}",
    ]
    error = refusal(text)
    assert str(error) == f"{NAME}: 3 cell(s) cannot be read; first: {problems[0]}"
    assert error.problems == tuple(problems)


def test_only_the_first_twenty_problems_are_kept():
    text = "period,value\n" + "2026-11-23,x\n" * 25
    error = refusal(text)
    first = f"{NAME}: row 2, column value: x {NOT_A_NUMBER}"
    assert str(error) == f"{NAME}: 25 cell(s) cannot be read; first: {first}"
    assert error.problems == tuple(
        f"{NAME}: row {line}, column value: x {NOT_A_NUMBER}" for line in range(2, 22)
    )
