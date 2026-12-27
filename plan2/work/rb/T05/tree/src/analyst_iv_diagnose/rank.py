"""The usual range: rank entry, onset over the pair of windows, base-window check, looks."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction
from math import ceil
from typing import Literal

from analyst_iv_diagnose.parameters import K_WEEKS, N_MIN, P_REFERENCE
from analyst_iv_diagnose.periods import DateRange, Windows

Position = Literal["beyond_all", "within", "edge", "cannot_be_judged"]
OnsetValue = date | Literal["none", "not_located"]
Direction = Literal["fall", "rise"]
# additive: c = V0 / V1 - 1, V being a window's sum of its days; rate (a ratio, a funnel or a
# retention): c = V0 - V1, V being a window's sum of numerators over its sum of denominators
Kind = Literal["additive", "rate"]


@dataclass(frozen=True, kw_only=True)
class Rank:
    """Where the series' own change stands among its earlier like-for-like changes."""

    current: Fraction  # the series' own change
    n: int  # earlier like-for-like changes
    p_min: Fraction  # 1 / (n + 1), for every n
    five_percent_n: int  # the n at which p_min reaches the reference level: 19
    median: Fraction  # of all n + 1 changes, the current one included
    low: Fraction | None  # smallest of the earlier changes; None when there is none
    high: Fraction | None  # largest of the earlier changes
    position: Position


@dataclass(frozen=True, kw_only=True)
class OnsetResult:
    """The first day of a sustained move, searched over a pair of windows."""

    onset: OnsetValue
    onset_days: int | None  # 1..13; None unless onset is a date
    days_checked: int  # 14 for a pair of 7-day windows; 0 when the days needed are not all there


@dataclass(frozen=True, kw_only=True)
class Looks:
    """How many comparisons the run made, for the chance count."""

    m: int
    k: int
    m_series: int
    m_intervals: int
    m_contrasts: int


@dataclass(frozen=True, kw_only=True)
class SeriesRange:
    """One entry set of the `range` family."""

    metric: str
    win: Literal["W1", "W0"]
    seg: str  # "all"; a dimension value named in a change-log scope; the retention total
    age: int | None
    rank: Rank
    onset: OnsetResult | None  # None for W0 and for the retention range


def window_change(kind: Kind, newer: Fraction, older: Fraction) -> Fraction:
    """The change from the older window to the newer one, by the kind's formula."""
    return newer / older - 1 if kind == "additive" else newer - older


def rank_changes(current: Fraction, earlier: tuple[Fraction, ...], *, n_min: int = N_MIN) -> Rank:
    """Rank the current change among the earlier ones; pure.

    The median is that of all the changes, the current one included, so that when the changes are
    exchangeable each is as likely as any other to be the farthest from it: `beyond_all` (strictly
    farther than every earlier change) then has the probability 1 / (n + 1), which is `p_min`.
    """
    n = len(earlier)
    ordered = sorted((current, *earlier))
    half, odd = divmod(len(ordered), 2)
    median = ordered[half] if odd else (ordered[half - 1] + ordered[half]) / 2
    if n < n_min:
        position: Position = "cannot_be_judged"
    elif all(abs(current - median) > abs(change - median) for change in earlier):
        position = "beyond_all"
    elif min(earlier) <= current <= max(earlier):
        position = "within"
    else:
        position = "edge"
    return Rank(
        current=current,
        n=n,
        p_min=Fraction(1, n + 1),
        five_percent_n=reachable_n(1),
        median=median,
        low=min(earlier, default=None),
        high=max(earlier, default=None),
        position=position,
    )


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


def count_looks(
    series_beyond_all: tuple[bool, ...],
    intervals_exclude_zero: tuple[bool, ...],
    contrasts_exclude_zero: tuple[bool, ...],
) -> Looks:
    """Count the comparisons made (m) and the ones that stand out (k)."""
    return Looks(
        m=len(series_beyond_all) + len(intervals_exclude_zero) + len(contrasts_exclude_zero),
        k=sum(series_beyond_all) + sum(intervals_exclude_zero) + sum(contrasts_exclude_zero),
        m_series=len(series_beyond_all),
        m_intervals=len(intervals_exclude_zero),
        m_contrasts=len(contrasts_exclude_zero),
    )


def reachable_n(m: int, level: Fraction = P_REFERENCE) -> int:
    """The smallest history length n at which m comparisons can reach the level: n >= m / level - 1.

    One comparison can give a p of 1 / (n + 1) at the least, and m comparisons need `level / m`.
    """
    return ceil(m / level) - 1


def series_range(
    metric: str,
    win: Literal["W1", "W0"],
    seg: str,
    kind: Kind,
    daily: Mapping[date, Fraction],
    windows: Windows,
    *,
    denominators: Mapping[date, Fraction] | None = None,
    age: int | None = None,
    with_onset: bool = True,
) -> SeriesRange:
    """Rank one series' change over a window pair against its earlier changes, with its onset.

    The windows are those of `win` and the windows of the same length that step back 7 days from
    it, as far as every day of a window is in `daily`. An additive series' value in a window is
    the sum of its days; a rate's is the sum of its numerators over the sum of its denominators,
    that is each day's rate weighed by what the day is over, which `denominators` gives for every
    day of `daily`. A change of an additive series from a window of 0 is not defined, and is left
    out of the earlier changes. Raises `ValueError` when the change itself cannot be taken, and
    when a rate has no denominator for a day of `daily`. Only `W1` has an onset, searched in the
    direction of the change.
    """
    if kind == "rate":
        if denominators is None:
            raise ValueError(f"the rate of {seg} needs its daily denominators")
        missing = sorted(daily.keys() - denominators.keys())
        if missing:
            raise ValueError(f"the rate of {seg} has no denominator on {missing[0]}")
    values = _window_values(
        kind, daily, denominators or {}, windows.current if win == "W1" else windows.base
    )
    if len(values) < 2 or (kind == "additive" and values[1] == 0):
        raise ValueError(
            f"the change of {win} for {seg} needs two whole windows of days, the older not 0"
        )
    changes = [
        window_change(kind, newer, older)
        for newer, older in zip(values, values[1:], strict=False)
        if kind == "rate" or older != 0
    ]
    rank = rank_changes(changes[0], tuple(changes[1:]))
    onset = None
    if with_onset and win == "W1":
        direction: Direction = "fall" if rank.current < 0 else "rise"
        onset = find_onset(daily, windows, direction=direction)
    return SeriesRange(metric=metric, win=win, seg=seg, age=age, rank=rank, onset=onset)


def _window_values(
    kind: Kind,
    daily: Mapping[date, Fraction],
    denominators: Mapping[date, Fraction],
    newest: DateRange,
) -> list[Fraction]:
    """The value of `newest` and of the windows that step back from it 7 days at a time, the
    newest first, up to the first window that has a day missing: the sum of the days of an
    additive series, or for a rate the sum of each day's rate times its denominator over the sum
    of the denominators."""
    values = []
    window = newest
    while all(day in daily for day in window.dates()):
        if kind == "additive":
            values.append(sum((daily[day] for day in window.dates()), start=Fraction(0)))
        else:
            top = sum((daily[day] * denominators[day] for day in window.dates()), start=Fraction(0))
            bottom = sum((denominators[day] for day in window.dates()), start=Fraction(0))
            values.append(top / bottom)
        window = window.shifted(-7)
    return values
