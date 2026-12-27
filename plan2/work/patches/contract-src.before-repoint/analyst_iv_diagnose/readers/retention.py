"""The retention table: counts only; a blank `retained` is a missing cell, never zero."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal

from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.readers.table import Table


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
    """Type the rows; raises InputError for a percent-only export or two non-`all` segments."""
    raise NotImplementedError
