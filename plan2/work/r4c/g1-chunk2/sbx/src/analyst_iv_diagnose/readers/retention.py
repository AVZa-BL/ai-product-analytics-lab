"""The retention table: counts only; a blank `retained` is a missing cell, never zero."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Final, Literal

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.periods import PeriodError, parse_day
from analyst_iv_diagnose.readers.table import Table

_MAX_PROBLEMS = 20  # a refusal keeps this many individual problems (InputError.problems)
# What a table may hold before a row is read: the distinct values of its segment columns, together.
# The ledger writes every one (4,300 to 5,300 characters each at one age on the smallest table), so
# about 70 fill its 400,000 characters whatever the columns; and the computing before that check
# grows with the square of the values (300 values in a column take 2 seconds, 2,400 take 2
# minutes; 60 values in each of 20 columns take 21 seconds on 60 days of cohorts). 60 values in
# one column still fit.
_MAX_SEGMENT_VALUES = 60  # `all` not counted
_FIXED: Final = ("cohort_start", "cohort_end", "age", "age_unit", "cohort_size", "retained")
# Python's own reader of numbers takes +5, 1_000 and the digits of other scripts, so a count is
# matched whole against this grammar first; fifteen digits is far above any count of players.
_WHOLE = re.compile(r"[0-9]{1,15}")
_BAD_DATE = "is not an ISO date (2026-11-23)"
_NOT_WHOLE = "is not a whole number"
_COHORT = "a cohort is one install day or a 7-day window"
_KINDS: Final = {"day": "a day cohort", "week": "a 7-day cohort"}


@dataclass(frozen=True, kw_only=True)
class Cell:
    """One row of the file: a cohort, an age and one segment."""

    cohort_start: date
    cohort_end: date
    age: int
    age_unit: Literal["day", "week"]
    cohort_size: int
    retained: int | None  # None is a blank: a missing cell
    dim: str | None  # the one segment column whose value is not `all`; None for the total row
    seg: str  # that value; `all` for the total row
    line: int  # file line, for messages


@dataclass(frozen=True, kw_only=True)
class RetentionTable:
    """The cells as read: holes and duplicates are kept for the checks."""

    segment_columns: tuple[str, ...]
    cells: tuple[Cell, ...]
    cohort_grain: Literal["day", "week"]  # one install day, or a 7-day window


def read_retention(table: Table, header: Header) -> RetentionTable:
    """Type the rows; raises InputError for a percent-only export, a column that no row calls
    `all` (a percent, a rate or a note beside the segments), or two non-`all` segments.

    The reading depends on the file alone: the header is not consulted. A blank `retained`, a row
    that is missing, a row twice, a cohort size that changes between ages and an age the header
    does not declare are kept as they are, for the checks that find them.
    """
    file, columns = table.file, table.header
    for name in _FIXED:
        if name not in columns:
            raise InputError(f"{file}: has no column named {name}")
    segment_columns = tuple(name for name in columns if name not in _FIXED)
    _refuse_a_column_with_no_total(table, segment_columns)
    _refuse_too_many_values(table, segment_columns)
    cells: list[Cell] = []
    problems: list[str] = []
    found = 0
    grain: Literal["day", "week"] | None = None
    for line, values in enumerate(table.rows, start=2):
        record = dict(zip(columns, values, strict=True))
        cell, failures, kind = _read_row(file, line, record, segment_columns, grain)
        grain = grain or kind
        found += len(failures)
        problems.extend(failures[: _MAX_PROBLEMS - len(problems)])
        if cell is not None:
            cells.append(cell)
    if found:
        first = problems[0]
        message = first if found == 1 else f"{file}: {found} cell(s) cannot be read; first: {first}"
        raise InputError(message, problems=problems)
    assert grain is not None  # the table has a row, and none of its rows had a problem
    return RetentionTable(segment_columns=segment_columns, cells=tuple(cells), cohort_grain=grain)


def _refuse_a_column_with_no_total(table: Table, segment_columns: tuple[str, ...]) -> None:
    """Raises InputError for one segment column that holds `all` in no row: every other name is
    read as a segment, so a percent, a rate or a note would be one, and so would a segment whose
    total rows are written blank or `All`. Two such columns are a row split by two dimensions,
    which the reading of the rows refuses in its own words."""
    lacking = [
        name
        for name in segment_columns
        if "all" not in {row[table.header.index(name)] for row in table.rows}
    ]
    if len(lacking) == 1:
        raise InputError(
            f"{table.file}: column {lacking[0]} is not one of the fixed columns and holds `all` in"
            " no row; remove it if it is a percent, a rate or a note, and write `all` in the total"
            " rows if it is a segment"
        )


def _refuse_too_many_values(table: Table, segment_columns: tuple[str, ...]) -> None:
    """Raises InputError for a table whose segment columns hold more distinct values (a column's
    `all` left out) than the limit above."""
    held = {
        name: {row[table.header.index(name)] for row in table.rows} - {"all"}
        for name in segment_columns
    }
    total = sum(len(values) for values in held.values())
    if total > _MAX_SEGMENT_VALUES:
        most = max(held, key=lambda name: len(held[name]))
        raise InputError(
            f"{table.file}: its segment columns hold {total} distinct values (the most in {most}:"
            f" {len(held[most])}); the limit is {_MAX_SEGMENT_VALUES} in all; group the small ones"
            " into one value of their column, so that its rows still add to the all row"
        )


def _read_row(
    file: str,
    line: int,
    record: dict[str, str],
    segment_columns: tuple[str, ...],
    grain: Literal["day", "week"] | None,
) -> tuple[Cell | None, list[str], Literal["day", "week"] | None]:
    """One row as a cell (None when it has a problem), its problems, and its cohort grain (None
    when its cohort has no length of a day or a week)."""
    failures: list[str] = []

    def fail(column: str, reason: str) -> None:
        shown = record[column] or "(empty)"
        failures.append(f"{file}: row {line}, column {column}: {shown} {reason}")

    days: dict[str, date] = {}
    for column in ("cohort_start", "cohort_end"):
        try:
            days[column] = parse_day(record[column])
        except PeriodError:
            fail(column, _BAD_DATE)
    kind: Literal["day", "week"] | None = None
    if len(days) == 2:
        length = (days["cohort_end"] - days["cohort_start"]).days + 1
        if length < 1:
            fail("cohort_end", "ends before it starts")
        elif length not in (1, 7):
            fail("cohort_end", f"is a cohort of {length} days; {_COHORT}")
        else:
            kind = "day" if length == 1 else "week"
            first = grain or kind
            if kind != first:
                reason = f"is {_KINDS[kind]} but the first cohort is {_KINDS[first]}"
                fail("cohort_end", f"{reason}; one cohort grain only")
    counts: dict[str, int] = {}
    for column in ("age", "cohort_size", "retained"):
        if column == "retained" and not record[column]:
            continue  # a blank is a missing cell, kept as None
        if _WHOLE.fullmatch(record[column]):
            counts[column] = int(record[column])
        else:
            fail(column, _NOT_WHOLE)
    if record["age_unit"] not in ("day", "week"):
        fail("age_unit", "is not day or week")
    size = counts.get("cohort_size")
    if size is not None and counts.get("retained", 0) > size:
        fail("retained", f"is more than its cohort_size ({size})")
    named = [name for name in segment_columns if record[name] != "all"]
    if len(named) > 1:
        failures.append(
            f"{file}: row {line} has two or more segment columns that are not all"
            f" ({', '.join(named)}); a row splits by one dimension at a time"
        )
    if failures:
        return None, failures, kind
    cell = Cell(
        cohort_start=days["cohort_start"],
        cohort_end=days["cohort_end"],
        age=counts["age"],
        age_unit="day" if record["age_unit"] == "day" else "week",
        cohort_size=counts["cohort_size"],
        retained=counts.get("retained"),
        dim=named[0] if named else None,
        seg=record[named[0]] if named else "all",
        line=line,
    )
    return cell, failures, kind
