"""Retention cells and intervals, the same-age comparison, the retention range, the event contrast
and the installs timing. Standard library only; intervals are the one place a float is used.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Literal

from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.periods import Windows
from analyst_iv_diagnose.rank import Direction, OnsetResult, SeriesRange
from analyst_iv_diagnose.readers.changelog import Event
from analyst_iv_diagnose.readers.retention import Cell, RetentionTable

CellStateName = Literal["not_yet_observable", "provisional", "observable", "missing"]


@dataclass(frozen=True, kw_only=True)
class Interval:
    """A confidence interval; a float because Wilson and Newcombe need a square root."""

    low: float
    high: float
    level: float  # 0.95, or 1 - 0.05 / m_seg for a segment


@dataclass(frozen=True, kw_only=True)
class RetentionCell:
    """One entry set of the `retention` family: an age and a segment over the two windows."""

    age: int
    win: Literal["W1", "W0"]
    seg: str  # "all" or the segment value
    dim: str | None  # the segment column; None for "all"
    state: CellStateName  # the weakest state among the cells of both windows
    cohort_size_base: int
    cohort_size_current: int
    retained_base: int
    retained_current: int
    wilson_base: Interval | None
    wilson_current: Interval | None
    newcombe: Interval | None  # current against base; only for an observable or provisional state
    segment_sum: bool | None  # the dimension's rows add to the `all` row; None for "all"


@dataclass(frozen=True, kw_only=True)
class ContrastResult:
    """One entry set of the `contrast` family: the retention rate before and from an event."""

    ev: str
    age: int
    seg: str
    rate_before: Fraction
    rate_from: Fraction
    change_pp: Fraction
    low: float  # the 95% Newcombe interval of the change, as a fraction of 1
    high: float
    level: float  # always 95.0
    days_each_side: int  # a multiple of 7; below 7 there is no contrast at all


@dataclass(frozen=True, kw_only=True)
class InstallsResult:
    """One entry set of the `installs` family: cohort sizes of the two windows and their timing."""

    win: Literal["W1"]
    dim: str | None
    seg: str
    base: int
    current: int
    change_pct: Fraction
    first_day_below_base: date | Literal["none"] | None  # None for 7-day cohorts
    days_below_base: int | None
    installs_onset: OnsetResult | None  # needs 7 * k_weeks + 14 days up to the window's end
    rise: bool  # the headline rose: the above-base names take the place of the below-base ones


def cell_state(cell: Cell, header: Header, as_of: date) -> CellStateName:
    """not_yet_observable, provisional, observable or missing, from the cell's last day."""
    raise NotImplementedError


def wilson(x: int, n: int, level: float = 0.95) -> Interval:
    """The Wilson score interval of x of n; n = 0 raises ValueError."""
    raise NotImplementedError


def newcombe(x1: int, n1: int, x0: int, n0: int, level: float = 0.95) -> Interval:
    """The hybrid score interval of p1 - p0 from the two Wilson intervals (1 current, 0 base)."""
    raise NotImplementedError


def segment_level(m_seg: int) -> float:
    """The level 1 - 0.05 / m_seg of a segment interval among m_seg comparisons."""
    raise NotImplementedError


def retention_cells(
    table: RetentionTable, header: Header, windows: Windows
) -> tuple[RetentionCell, ...]:
    """One cell per declared age, for the `all` row and each segment value."""
    raise NotImplementedError


def retention_range(
    table: RetentionTable, header: Header, windows: Windows, age: int
) -> SeriesRange:
    """The usual range of the retention total at one age, over tiles of 7 cohort days; no onset."""
    raise NotImplementedError


def event_contrast(
    table: RetentionTable, header: Header, event: Event, age: int
) -> ContrastResult | None:
    """The retention before and from an event over whole weeks each side; None when w < 1."""
    raise NotImplementedError


def installs(
    table: RetentionTable, header: Header, windows: Windows, direction: Direction
) -> tuple[InstallsResult, ...]:
    """The cohort sizes of the two windows for `all` and each segment value, with their timing."""
    raise NotImplementedError
