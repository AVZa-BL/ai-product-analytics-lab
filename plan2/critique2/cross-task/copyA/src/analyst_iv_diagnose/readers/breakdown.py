"""Breakdown rows to a typed table. Gaps and duplicates are KEPT: `rows_complete` judges them."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.periods import PeriodError, parse_day, parse_period
from analyst_iv_diagnose.readers.table import Table

RESERVED: Final[tuple[str, ...]] = ("period", "value", "numerator", "denominator", "step")
TOTAL: Final[str] = "(total)"

_MAX_PROBLEMS = 20  # a refusal keeps this many individual problems (InputError.problems)
# Python's own reader of numbers takes 1e3, +5, 5., .5, 1/2, 1_000 and the digits of other scripts,
# so a cell is matched whole against this grammar first; Fraction then keeps it exact.
_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")
_PERIODS = "an ISO date (2026-11-23) or an ISO week (2026-W48)"
# The columns of each kind that hold a number.
_NUMBERS: Final = {
    "additive": ("value",),
    "ratio": ("numerator", "denominator"),
    "funnel": ("value",),
}


@dataclass(frozen=True, kw_only=True)
class Row:
    """One row of the file."""

    period: date | str  # an ISO date (day grain) or an ISO week "2026-W48" (week grain)
    dims: tuple[str, ...]  # one value per dimension column; every one "(total)" for the total row
    value: Fraction | None  # additive: the cell; funnel: the users; ratio: n / d, None if d is 0
    numerator: Fraction | None  # ratio kind only
    denominator: Fraction | None  # ratio kind only
    step: str | None  # funnel kind only
    line: int  # file line, for messages


@dataclass(frozen=True, kw_only=True)
class Breakdown:
    """The breakdown as read: duplicates and holes are not removed."""

    kind: Literal["additive", "ratio", "funnel"]
    grain: Literal["day", "week"]
    dimensions: tuple[str, ...]  # column order = the order of crossed cells and of entries
    rows: tuple[Row, ...]

    def periods(self) -> tuple[date | str, ...]:
        """The distinct periods of the rows, earliest first (an ISO week sorts as its text)."""
        return tuple(sorted({row.period for row in self.rows}))

    def has_total_row(self) -> bool:
        """True when a row carries `(total)` in every dimension column (there must be one)."""
        return bool(self.dimensions) and any(
            all(value == TOTAL for value in row.dims) for row in self.rows
        )


def read_breakdown(table: Table, header: Header) -> Breakdown:
    """Type the rows; raises InputError for a non-ISO or mixed grain, a bad count or column, or a
    funnel step that the header does not name."""
    file, columns = table.file, table.header
    kind = _kind(file, columns)
    dimensions = tuple(column for column in columns if column not in RESERVED)
    rows: list[Row] = []
    problems: list[str] = []
    found = 0
    grain: Literal["day", "week"] | None = None
    for line, cells in enumerate(table.rows, start=2):
        record = dict(zip(columns, cells, strict=True))
        failures: list[tuple[str, str]] = []  # the column and what is wrong with its cell
        period: date | str | None = None
        numbers: dict[str, Fraction] = {}
        try:
            kind_of_period, parsed = _period(record["period"])
            grain = grain or kind_of_period
            if kind_of_period == grain:
                period = parsed
            else:
                reason = f"is a {kind_of_period} but the first period is a {grain}; one grain only"
                failures.append(("period", reason))
        except ValueError as error:
            failures.append(("period", str(error)))
        if kind == "funnel" and header.funnel_steps and record["step"] not in header.funnel_steps:
            names = " > ".join(header.funnel_steps)
            failures.append(("step", f"is not one of the funnel steps {names}"))
        for column in _NUMBERS[kind]:
            try:
                numbers[column] = (_number if kind == "additive" else _count)(record[column])
            except ValueError as error:
                failures.append((column, str(error)))
        for column, reason in failures:
            found += 1
            if found <= _MAX_PROBLEMS:
                shown = record[column] or "(empty)"
                problems.append(f"{file}: row {line}, column {column}: {shown} {reason}")
        if period is not None and not failures:
            value = numbers.get("value")
            if kind == "ratio":
                numerator, denominator = numbers["numerator"], numbers["denominator"]
                value = numerator / denominator if denominator else None
            rows.append(
                Row(
                    period=period,
                    dims=tuple(record[name] for name in dimensions),
                    value=value,
                    numerator=numbers.get("numerator"),
                    denominator=numbers.get("denominator"),
                    step=record.get("step"),
                    line=line,
                )
            )
    if found:
        first = problems[0]
        message = first if found == 1 else f"{file}: {found} cell(s) cannot be read; first: {first}"
        raise InputError(message, problems=problems)
    assert grain is not None  # the table has a row, and none of its rows had a problem
    return Breakdown(kind=kind, grain=grain, dimensions=dimensions, rows=tuple(rows))


def _kind(file: str, columns: tuple[str, ...]) -> Literal["additive", "ratio", "funnel"]:
    """What the columns make of the table; raises InputError for columns that make none."""
    if "period" not in columns:
        raise InputError(f"{file}: has no column named period")
    value, numerator, denominator = (
        name in columns for name in ("value", "numerator", "denominator")
    )
    if numerator != denominator:
        raise InputError(f"{file}: needs a {'denominator' if numerator else 'numerator'} column")
    if value and numerator:
        raise InputError(
            f"{file}: cannot use a value column with numerator and denominator columns"
        )
    if not (value or numerator):
        raise InputError(f"{file}: needs a value column, or numerator and denominator columns")
    if "step" in columns and not value:
        raise InputError(f"{file}: a step column needs a value column, the users at each step")
    for column in columns:
        if column not in RESERVED and column.casefold() in RESERVED:
            names = f"{', '.join(RESERVED[:-1])} or {RESERVED[-1]}"
            raise InputError(
                f"{file}: row 1, column {column}: {column} is a reserved name;"
                f" a dimension cannot be called {names}"
            )
    return "funnel" if "step" in columns else "ratio" if numerator else "additive"


def _period(text: str) -> tuple[Literal["day", "week"], date | str]:
    """An ISO date or an ISO week, as its grain and as a row keeps it; ValueError says what is
    wrong. A range of seven days that is a whole week is not a week."""
    try:
        return "day", parse_day(text)
    except PeriodError:
        pass
    try:
        if parse_period(text).week_label() == text:
            return "week", text
    except PeriodError:
        pass
    raise ValueError(f"is not {_PERIODS}")


def _number(text: str) -> Fraction:
    """A count or value as an exact fraction; ValueError says what is wrong."""
    if _NUMBER.fullmatch(text):
        return Fraction(text)
    raise ValueError(
        "uses a decimal comma; write it with a point" if "," in text else "is not a number"
    )


def _count(text: str) -> Fraction:
    """A count of users, or a numerator or a denominator: a number, and not below 0."""
    number = _number(text)
    if number < 0:
        raise ValueError("is negative; a count cannot be below 0")
    return number
