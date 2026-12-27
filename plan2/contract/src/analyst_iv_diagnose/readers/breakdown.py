"""Breakdown rows to a typed table. Gaps and duplicates are KEPT: `rows_complete` judges them."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.readers.table import Table

RESERVED: Final[tuple[str, ...]] = ("period", "value", "numerator", "denominator", "step")
TOTAL: Final[str] = "(total)"


@dataclass(frozen=True, kw_only=True)
class Row:
    """One row of the file."""

    period: date | str  # an ISO date (day grain) or an ISO week "2026-W48" (week grain)
    dims: tuple[str, ...]  # one value per dimension column; every one "(total)" for the total row
    value: Fraction | None  # additive: the cell; ratio: numerator / denominator, None if zero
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
        """The distinct periods of the rows, in order."""
        raise NotImplementedError

    def has_total_row(self) -> bool:
        """True when a row carries `(total)` in every dimension column."""
        raise NotImplementedError


def read_breakdown(table: Table, header: Header) -> Breakdown:
    """Type the rows; raises InputError for a non-ISO or mixed grain, a bad count or column."""
    raise NotImplementedError
