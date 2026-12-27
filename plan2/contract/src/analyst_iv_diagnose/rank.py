"""The usual range: rank entry, onset over the pair of windows, base-window check, looks."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Literal

from analyst_iv_diagnose.parameters import K_WEEKS, N_MIN, P_REFERENCE
from analyst_iv_diagnose.periods import Windows

Position = Literal["beyond_all", "within", "edge", "cannot_be_judged"]
OnsetValue = date | Literal["none", "not_located"]
Direction = Literal["fall", "rise"]
# additive: c = V0 / V1 - 1; rate (a ratio or a retention): c = V0 - V1
Kind = Literal["additive", "rate"]


@dataclass(frozen=True, kw_only=True)
class Rank:
    """Where the series' own change stands among its earlier like-for-like changes."""

    current: Fraction  # the series' own change
    n: int  # earlier like-for-like changes
    p_min: Fraction  # 1 / (n + 1), also below n_min and for n = 0
    five_percent_n: int  # the n at which p_min reaches the reference level: 19
    median: Fraction  # of all n + 1 changes, the current one included; the current change when n = 0
    low: Fraction | None  # smallest of the earlier changes
    high: Fraction | None  # largest of the earlier changes
    position: Position


@dataclass(frozen=True, kw_only=True)
class OnsetResult:
    """The first day of a sustained move, searched over a pair of windows."""

    onset: OnsetValue
    onset_days: int | None  # 1..13; None unless onset is a date
    days_checked: int  # 14 for a pair of 7-day windows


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
    raise NotImplementedError


def rank_changes(current: Fraction, earlier: tuple[Fraction, ...], *, n_min: int = N_MIN) -> Rank:
    """Rank the current change among the earlier ones; pure."""
    raise NotImplementedError


def find_onset(
    daily: Mapping[date, Fraction],
    windows: Windows,
    *,
    direction: Direction,
    k_weeks: int = K_WEEKS,
) -> OnsetResult:
    """Locate the onset over the pair of windows; 42 days up to the window's end are needed."""
    raise NotImplementedError


def count_looks(
    series_beyond_all: tuple[bool, ...],
    intervals_exclude_zero: tuple[bool, ...],
    contrasts_exclude_zero: tuple[bool, ...],
) -> Looks:
    """Count the comparisons made (m) and the ones that stand out (k)."""
    raise NotImplementedError


def reachable_n(m: int, level: Fraction = P_REFERENCE) -> int:
    """The smallest history length n at which m comparisons can reach the level: n >= 20 m - 1."""
    raise NotImplementedError


def series_range(
    metric: str,
    win: Literal["W1", "W0"],
    seg: str,
    kind: Kind,
    daily: Mapping[date, Fraction],
    windows: Windows,
    *,
    age: int | None = None,
    with_onset: bool = True,
) -> SeriesRange:
    """Rank one series' change over a window pair against its earlier changes, with its onset."""
    raise NotImplementedError
