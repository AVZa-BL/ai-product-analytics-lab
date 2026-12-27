"""The usual range: rank entry, onset over the pair of windows, base-window check, looks."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction
from typing import Literal

from analyst_iv_diagnose.parameters import K_WEEKS
from analyst_iv_diagnose.periods import DateRange, Windows

OnsetValue = date | Literal["none", "not_located"]
Direction = Literal["fall", "rise"]


@dataclass(frozen=True, kw_only=True)
class OnsetResult:
    """The first day of a sustained move, searched over a pair of windows."""

    onset: OnsetValue
    onset_days: int | None  # 1..13; None unless onset is a date
    days_checked: int  # 14 for a pair of 7-day windows; 0 when the days needed are not all there


def _beyond_from(
    daily: Mapping[date, Fraction],
    candidate: date,
    last: date,
    direction: Direction,
    k_weeks: int,
) -> bool:
    """Whether every day from `candidate` to `last` is beyond the baseline of its own weekday.

    The baseline of a day is its weekday over the `k_weeks` weeks before `candidate`, so days
    of the pair before `candidate` belong to it.
    """
    for day in DateRange(first=candidate, last=last).dates():
        back = (day - candidate).days // 7 + 1  # the nearest whole week back that is before it
        baseline = [daily[day - timedelta(weeks=back + n)] for n in range(k_weeks)]
        if direction == "fall":
            beyond = daily[day] < min(baseline)
        else:
            beyond = daily[day] > max(baseline)
        if not beyond:
            return False
    return True


def find_onset(
    daily: Mapping[date, Fraction],
    windows: Windows,
    *,
    direction: Direction,
    k_weeks: int = K_WEEKS,
) -> OnsetResult:
    """Locate the onset over the pair of windows; 42 days up to the window's end are needed.

    For a fall, the onset is the first day `d` from the base window's first day on such that
    every day from `d` to the current window's last day lies strictly below the lowest value of
    its weekday over the `k_weeks` weeks before `d` (strictly above the highest, for a rise).
    It is `not_located` when that first day is the base window's first day, and `none` when no
    day qualifies or when a day of the 42 is not in `daily`. `onset_days` counts both ends.
    """
    pair = DateRange(first=windows.base.first, last=windows.current.last)
    needed = DateRange(first=pair.first - timedelta(weeks=k_weeks), last=pair.last)
    if not all(day in daily for day in needed.dates()):
        return OnsetResult(onset="none", onset_days=None, days_checked=0)
    for candidate in pair.dates():
        if _beyond_from(daily, candidate, pair.last, direction, k_weeks):
            if candidate == pair.first:
                return OnsetResult(onset="not_located", onset_days=None, days_checked=pair.days)
            days = (pair.last - candidate).days + 1
            return OnsetResult(onset=candidate, onset_days=days, days_checked=pair.days)
    return OnsetResult(onset="none", onset_days=None, days_checked=pair.days)
