"""ISO date and week grammar, the windows of a run, weekday composition. A leaf below `header`."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Final, Literal

Basis = Literal["week_over_week", "day_vs_week_earlier"]

# The grammar is written with [0-9] and read whole. Python's own reader of ISO dates takes
# 20261123 and 2026-W48-1, `\d` takes the digits of other scripts, and `$` lets a line end through.
_DAY = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_WEEK = re.compile(r"([0-9]{4})-W([0-9]{2})")
_INSTANT = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})[ T]([0-9]{2}):([0-9]{2})(?::([0-9]{2}))?")
_WEEK_DAYS = 7
_WINDOW_DAYS: Final = {"week_over_week": 7, "day_vs_week_earlier": 1}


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
        return (self.last - self.first).days + 1

    def shifted(self, days: int) -> DateRange:
        """The same range moved by `days` (negative: earlier)."""
        try:
            moved = timedelta(days=days)
            return DateRange(first=self.first + moved, last=self.last + moved)
        except OverflowError as error:
            raise PeriodError(f"{self.iso()} moved by {days} days leaves the calendar") from error

    def dates(self) -> tuple[date, ...]:
        """Every day of the range, in order."""
        return tuple(self.first + timedelta(days=n) for n in range(self.days))

    def iso(self) -> str:
        """`2026-11-23..2026-11-29`, or one date for a one-day range."""
        if self.first == self.last:
            return self.first.isoformat()
        return f"{self.first.isoformat()}..{self.last.isoformat()}"

    def week_label(self) -> str | None:
        """`2026-W48` when the range is one whole ISO week, else None."""
        if self.days != _WEEK_DAYS or self.first.weekday() != 0:
            return None
        year, week, _ = self.first.isocalendar()
        return f"{year:04d}-W{week:02d}"


@dataclass(frozen=True, kw_only=True)
class Windows:
    """The three windows of a run: current against base (W1), base against before (W0)."""

    current: DateRange
    base: DateRange
    before: DateRange
    basis: Basis


def parse_period(text: str) -> DateRange:
    """Read an ISO date, an `a..b` range of ISO dates or an ISO week; raises PeriodError."""
    if week := _WEEK.fullmatch(text):
        year, number = int(week[1]), int(week[2])
        try:
            first = date.fromisocalendar(year, number, 1)
            last = date.fromisocalendar(year, number, 7)
        except ValueError as error:
            raise PeriodError(f"{text!r} is not an ISO week") from error
        return DateRange(first=first, last=last)
    start, dots, end = text.partition("..")
    first = parse_day(start)
    last = parse_day(end) if dots else first
    if last < first:
        raise PeriodError(f"{text!r} ends before it starts")
    return DateRange(first=first, last=last)


def parse_day(text: str) -> date:
    """Read one strict ISO calendar date; raises PeriodError."""
    if found := _DAY.fullmatch(text):
        try:
            return date(int(found[1]), int(found[2]), int(found[3]))
        except ValueError:
            pass
    raise PeriodError(f"{text!r} is not an ISO date (YYYY-MM-DD)")


def parse_instant(text: str) -> tuple[date, int]:
    """Read an ISO timestamp as (date, seconds since midnight) in the header's own zone."""
    found = _INSTANT.fullmatch(text)
    if found:
        hours, minutes, seconds = int(found[2]), int(found[3]), int(found[4] or 0)
        if hours < 24 and minutes < 60 and seconds < 60:
            return parse_day(found[1]), hours * 3600 + minutes * 60 + seconds
    raise PeriodError(f"{text!r} is not an ISO timestamp (YYYY-MM-DD HH:MM or HH:MM:SS)")


def build_windows(current: DateRange, base: DateRange, basis: Basis) -> Windows | None:
    """The three windows, or None when base is not current shifted back or the basis differs."""
    try:
        expected_base = current.shifted(-_WEEK_DAYS)
        before = base.shifted(-_WEEK_DAYS)
    except PeriodError:
        return None
    if current.days != _WINDOW_DAYS[basis] or base != expected_base:
        return None
    return Windows(current=current, base=base, before=before, basis=basis)


def weekday_counts(window: DateRange) -> tuple[int, ...]:
    """Days per weekday, Monday first: one of each for a 7-day window."""
    counts = [0] * _WEEK_DAYS
    for day in window.dates():
        counts[day.weekday()] += 1
    return tuple(counts)


def earlier_windows(windows: Windows, n: int) -> tuple[DateRange, ...]:
    """The n windows before `windows.before`, newest first, each shifted back 7 days."""
    return tuple(windows.before.shifted(-_WEEK_DAYS * step) for step in range(1, n + 1))
