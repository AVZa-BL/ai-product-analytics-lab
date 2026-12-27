"""ISO date and week grammar, the windows of a run, weekday composition. A leaf below `header`."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal

Basis = Literal["week_over_week", "day_vs_week_earlier"]


class PeriodError(ValueError):
    """A period text outside the grammar: an ISO date, an `a..b` range of them or an ISO week."""


@dataclass(frozen=True, kw_only=True)
class DateRange:
    """A range of calendar days, both ends included."""

    first: date
    last: date

    @property
    def days(self) -> int:
        """The number of days in the range."""
        raise NotImplementedError

    def shifted(self, days: int) -> DateRange:
        """The same range moved by `days` (negative: earlier)."""
        raise NotImplementedError

    def dates(self) -> tuple[date, ...]:
        """Every day of the range, in order."""
        raise NotImplementedError

    def iso(self) -> str:
        """`2026-11-23..2026-11-29`, or one date for a one-day range."""
        raise NotImplementedError

    def week_label(self) -> str | None:
        """`2026-W48` when the range is one whole ISO week, else None."""
        raise NotImplementedError


@dataclass(frozen=True, kw_only=True)
class Windows:
    """The three windows of a run: current against base (W1), base against before (W0)."""

    current: DateRange
    base: DateRange
    before: DateRange
    basis: Basis


def parse_period(text: str) -> DateRange:
    """Read an ISO date, an `a..b` range of ISO dates or an ISO week; raises PeriodError."""
    raise NotImplementedError


def parse_day(text: str) -> date:
    """Read one strict ISO calendar date; raises PeriodError."""
    raise NotImplementedError


def parse_instant(text: str) -> tuple[date, int]:
    """Read an ISO timestamp as (date, seconds since midnight) in the header's own zone."""
    raise NotImplementedError


def build_windows(current: DateRange, base: DateRange, basis: Basis) -> Windows | None:
    """The three windows, or None when base is not current shifted back or the basis differs."""
    raise NotImplementedError


def weekday_counts(window: DateRange) -> tuple[int, ...]:
    """Days per weekday, Monday first: one of each for a 7-day window."""
    raise NotImplementedError


def earlier_windows(windows: Windows, n: int) -> tuple[DateRange, ...]:
    """The n windows before `windows.before`, newest first, each shifted back 7 days."""
    raise NotImplementedError
