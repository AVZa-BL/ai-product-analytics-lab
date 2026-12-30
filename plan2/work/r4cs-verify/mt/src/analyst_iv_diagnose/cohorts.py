"""Retention cells and intervals, the same-age comparison, the retention range, the event contrast
and the installs timing. Standard library only; intervals are the one place a float is used.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from datetime import date, timedelta
from fractions import Fraction
from statistics import NormalDist
from typing import Final, Literal

from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.parameters import CONTRAST_MIN_DAYS
from analyst_iv_diagnose.periods import DateRange, Windows
from analyst_iv_diagnose.rank import (
    Direction,
    OnsetResult,
    SeriesRange,
    find_onset,
    rank_changes,
    window_change,
)
from analyst_iv_diagnose.readers.changelog import Event
from analyst_iv_diagnose.readers.retention import Cell, RetentionTable

CellStateName = Literal["not_yet_observable", "provisional", "observable", "missing"]

# the weakest first: a window is as weak as its weakest cell
_STRENGTH: Final[dict[str, int]] = {
    "missing": 0,
    "not_yet_observable": 1,
    "provisional": 2,
    "observable": 3,
}
_TOTAL_LEVEL: Final = 0.95
_BONFERRONI: Final = 0.05
_CONTRAST_LEVEL: Final = 95.0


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
    # None: a cohort of the window has no row in the file, whatever the age (not 0 installs), or,
    # for the base window of the older pair, no row at this age
    cohort_size_base: int | None
    cohort_size_current: int | None
    retained_base: int
    retained_current: int
    wilson_base: Interval | None
    wilson_current: Interval | None
    newcombe: Interval | None  # current against base; only for an observable or provisional state
    # the dimension's rows add to the `all` row; None for "all", and for the older pair when a
    # cohort of its older window lacks a row to add
    segment_sum: bool | None
    # the first row that the sum lacks (`2026-11-25 D1 platform=Android`): what makes it fail when
    # the fault is an absent row and not a count that differs; None otherwise
    absent_row: str | None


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
    model, lag_days, _ = _definition(header)
    steps = cell.age if model == "calendar" else cell.age + 1
    try:
        last_day = cell.cohort_end + timedelta(days=steps * (7 if cell.age_unit == "week" else 1))
    except OverflowError:  # past the last day the calendar has
        return "not_yet_observable"
    last_complete = as_of - timedelta(days=1)
    if last_day > last_complete:
        return "not_yet_observable"
    if last_day + timedelta(days=lag_days) > last_complete:
        return "provisional"
    return "observable" if cell.retained is not None else "missing"


def wilson(x: int, n: int, level: float = 0.95) -> Interval:
    """The Wilson score interval of x of n; n = 0 raises ValueError."""
    if n <= 0:
        raise ValueError("a cohort of no one has no interval")
    z = NormalDist().inv_cdf(1 - (1 - level) / 2)
    p = x / n
    scale = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / scale
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / scale
    low = 0.0 if x == 0 else max(0.0, centre - half)
    high = 1.0 if x == n else min(1.0, centre + half)
    return Interval(low=low, high=high, level=level)


def newcombe(x1: int, n1: int, x0: int, n0: int, level: float = 0.95) -> Interval:
    """The hybrid score interval of p1 - p0 from the two Wilson intervals (1 current, 0 base).

    Its ends stay within [-1, 1] by themselves, because sqrt(a^2 + b^2) <= a + b.
    """
    current, base = wilson(x1, n1, level), wilson(x0, n0, level)
    p1, p0 = x1 / n1, x0 / n0
    low = p1 - p0 - math.sqrt((p1 - current.low) ** 2 + (base.high - p0) ** 2)
    high = p1 - p0 + math.sqrt((current.high - p1) ** 2 + (p0 - base.low) ** 2)
    return Interval(low=low, high=high, level=level)


def segment_level(m_seg: int) -> float:
    """The level 1 - 0.05 / m_seg of a segment interval among m_seg comparisons."""
    return 1 - _BONFERRONI / m_seg


def retention_cells(
    table: RetentionTable, header: Header, windows: Windows
) -> tuple[RetentionCell, ...]:
    """One cell per declared age, for the `all` row and each segment value."""
    return _cells(table, header, windows, "W1")


def older_cells(
    table: RetentionTable, header: Header, windows: Windows
) -> tuple[RetentionCell, ...]:
    """The same cells for the base window against the window before it (`W0`); none when the
    table holds no cohort of that window or of an earlier day. A cohort of the window before that
    the file lacks is a blank cell, so the cell is `missing`: its size and its sum are not said, as
    nothing checked that window's rows, and an absent row is no fault of the sum."""
    if not any(cell.cohort_start <= windows.before.last for cell in table.cells):
        return ()
    return _cells(table, header, replace(windows, current=windows.base, base=windows.before), "W0")


def _cells(
    table: RetentionTable, header: Header, windows: Windows, win: Literal["W1", "W0"]
) -> tuple[RetentionCell, ...]:
    view = _View(table, header)
    older = win == "W0"
    ages = _definition(header)[2]
    segments = _segments(table)
    segment_values = {dim: [seg for d, seg in segments if d == dim] for dim, _ in segments}
    level = segment_level(len(segments) * len(ages)) if segments else _TOTAL_LEVEL
    cells: list[RetentionCell] = []
    for age in ages:
        for dim, seg in ((None, "all"), *segments):
            base = view.window(windows.base, age, dim, seg)
            current = view.window(windows.current, age, dim, seg)
            state = min(base.state, current.state, key=_STRENGTH.__getitem__)
            row_level = _TOTAL_LEVEL if dim is None else level
            wilson_base = wilson_current = difference = None
            if (
                state in ("observable", "provisional")
                and base.whole
                and current.whole
                and base.size > 0
                and current.size > 0
            ):
                wilson_base = wilson(base.kept, base.size, row_level)
                wilson_current = wilson(current.kept, current.size, row_level)
                difference = newcombe(current.kept, current.size, base.kept, base.size, row_level)
            cells.append(
                RetentionCell(
                    age=age,
                    win=win,
                    seg=seg,
                    dim=dim,
                    state=state,
                    cohort_size_base=(
                        None
                        if not view.sized(windows.base, dim, seg)
                        or (older and not view.holds(windows.base, age, dim, seg))
                        else base.size
                    ),
                    cohort_size_current=(
                        current.size if view.sized(windows.current, dim, seg) else None
                    ),
                    retained_base=base.kept,
                    retained_current=current.kept,
                    wilson_base=wilson_base,
                    wilson_current=wilson_current,
                    newcombe=difference,
                    segment_sum=(
                        None
                        if dim is None
                        else view.segment_sum(windows, age, dim, segment_values[dim], older=older)
                    ),
                    absent_row=(
                        None
                        if dim is None
                        else view.first_absent(windows, age, dim, segment_values[dim], older=older)
                    ),
                )
            )
    return tuple(cells)


def retention_range(
    table: RetentionTable, header: Header, windows: Windows, age: int
) -> SeriesRange:
    """The usual range of the retention total at one age, over tiles of 7 cohort days; no onset."""
    spec = header.retention
    assert spec is not None  # a retention range is asked for only when the headline is retention
    view = _View(table, header)
    values: list[Fraction] = []
    tile = DateRange(first=windows.current.last - timedelta(days=6), last=windows.current.last)
    while True:  # tiles step back 7 days, up to the first with a cell that is not observable
        found = view.window(tile, age, None, "all")
        if found.state != "observable" or found.size == 0:
            break
        values.append(Fraction(found.kept, found.size))
        tile = tile.shifted(-7)
    if len(values) < 2:
        raise ValueError(f"the retention at age {age} needs two whole windows of 7 cohort days")
    changes = [
        window_change("rate", newer, older)
        for newer, older in zip(values, values[1:], strict=False)
    ]
    rank = rank_changes(changes[0], tuple(changes[1:]))
    return SeriesRange(metric=spec.metric, win="W1", seg="all", age=age, rank=rank, onset=None)


def event_contrast(
    table: RetentionTable, header: Header, event: Event, age: int
) -> ContrastResult | None:
    """The retention before and from an event over the most whole weeks that the table holds on
    both sides, every cohort of them; None when that is less than a week."""
    pairs = event.scope.pairs  # a column or a value the table lacks has no cells: no contrast
    if len(pairs) > 1:
        return None
    dim, seg = pairs[0] if pairs else (None, "all")
    first = min(cell.cohort_start for cell in table.cells)
    last = max(cell.cohort_end for cell in table.cells)
    view = _View(table, header)
    most = min((event.start - first).days // 7, ((last - event.start).days + 1) // 7)
    least = math.ceil(CONTRAST_MIN_DAYS / 7)
    for weeks in range(most, least - 1, -1):  # a hole that fewer weeks leave out is no bar
        days = 7 * weeks
        earlier = DateRange(
            first=event.start - timedelta(days=days), last=event.start - timedelta(days=1)
        )
        later = DateRange(first=event.start, last=event.start + timedelta(days=days - 1))
        if view.holds(earlier, age, dim, seg) and view.holds(later, age, dim, seg):
            break
    else:
        return None
    before = view.window(earlier, age, dim, seg)
    after = view.window(later, age, dim, seg)
    if before.state != "observable" or after.state != "observable":
        return None
    if before.size == 0 or after.size == 0:
        return None
    rate_before = Fraction(before.kept, before.size)
    rate_from = Fraction(after.kept, after.size)
    interval = newcombe(after.kept, after.size, before.kept, before.size, _TOTAL_LEVEL)
    return ContrastResult(
        ev=event.id,
        age=age,
        seg=event.scope.text(),
        rate_before=rate_before,
        rate_from=rate_from,
        change_pp=rate_from - rate_before,
        low=interval.low,
        high=interval.high,
        level=_CONTRAST_LEVEL,
        days_each_side=days,
    )


def installs(
    table: RetentionTable, header: Header, windows: Windows, direction: Direction
) -> tuple[InstallsResult, ...]:
    """The cohort sizes of the two windows for `all` and each segment value, with their timing. A
    row of which a cohort of either window has no row in the table is left out: that cohort is not
    0 installs, and what its window held is not said."""
    view = _View(table, header)
    results: list[InstallsResult] = []
    for dim, seg in ((None, "all"), *_segments(table)):
        if not (view.sized(windows.base, dim, seg) and view.sized(windows.current, dim, seg)):
            continue
        sizes = {
            (start, end): size
            for (start, end, row_dim, row_seg), size in view.sizes.items()
            if (row_dim, row_seg) == (dim, seg)
        }
        total = {
            name: sum(sizes[cohort] for cohort in view.cohorts(window))
            for name, window in (("base", windows.base), ("current", windows.current))
        }
        if total["base"] == 0:  # a change from nothing is not a change
            continue
        first_day: date | Literal["none"] | None = None
        days_beyond: int | None = None
        onset: OnsetResult | None = None
        if table.cohort_grain == "day":
            daily = {start: Fraction(size) for (start, _), size in sizes.items()}
            beyond = [day for day in windows.current.dates() if _beyond(daily, day, direction)]
            first_day = beyond[0] if beyond else "none"
            days_beyond = len(beyond)
            found = find_onset(daily, windows, direction=direction)
            onset = found if found.days_checked else None
        results.append(
            InstallsResult(
                win="W1",
                dim=dim,
                seg=seg,
                base=total["base"],
                current=total["current"],
                change_pct=Fraction(total["current"], total["base"]) - 1,
                first_day_below_base=first_day,
                days_below_base=days_beyond,
                installs_onset=onset,
                rise=direction == "rise",
            )
        )
    return tuple(results)


def _beyond(daily: dict[date, Fraction], day: date, direction: Direction) -> bool:
    """Whether the cohort of `day` is below (a fall) or above (a rise) that of a week earlier."""
    now, week_earlier = daily.get(day), daily.get(day - timedelta(days=7))
    if now is None or week_earlier is None:
        return False
    return now < week_earlier if direction == "fall" else now > week_earlier


def _definition(header: Header) -> tuple[Literal["calendar", "24h"], int, tuple[int, ...]]:
    """The window model, the lag in days and the declared ages; the defaults without any key."""
    spec = header.retention
    if spec is None:
        return "calendar", 0, (1, 7, 30)
    return spec.window_model, spec.lag_days, spec.ages


def _segments(table: RetentionTable) -> tuple[tuple[str, str], ...]:
    """Each (column, value) of a segment row, by the order of the columns and then the value."""
    found = {(cell.dim, cell.seg) for cell in table.cells if cell.dim is not None}
    return tuple(sorted(found, key=lambda pair: (table.segment_columns.index(pair[0]), pair[1])))


@dataclass(frozen=True)
class _Window:
    """The cells of one row of the table over a window: the weakest state, the sums of what is
    there, and whether every cell of the window is there with its count."""

    state: CellStateName
    size: int
    kept: int
    whole: bool


class _View:
    """A table indexed for the questions of this module; the first of two equal rows is the row."""

    def __init__(self, table: RetentionTable, header: Header) -> None:
        self.table = table
        self.header = header
        self.rows: dict[tuple[date, date, int, str | None, str], Cell] = {}
        self.sizes: dict[tuple[date, date, str | None, str], int] = {}
        self.units: dict[int, Literal["day", "week"]] = {}
        for cell in table.cells:
            self.rows.setdefault(
                (cell.cohort_start, cell.cohort_end, cell.age, cell.dim, cell.seg), cell
            )
            self.sizes.setdefault(
                (cell.cohort_start, cell.cohort_end, cell.dim, cell.seg), cell.cohort_size
            )
            self.units.setdefault(cell.age, cell.age_unit)

    def cohorts(self, window: DateRange) -> tuple[tuple[date, date], ...]:
        """The cohorts a window holds: each of its days, or for 7-day cohorts each week of it (the
        window itself when it is not whole weeks)."""
        if self.table.cohort_grain == "week":
            weeks, rest = divmod(window.days, 7)
            if weeks and not rest:
                starts = (window.first + timedelta(days=7 * n) for n in range(weeks))
                return tuple((start, start + timedelta(days=6)) for start in starts)
            return ((window.first, window.last),)
        return tuple((day, day) for day in window.dates())

    def sized(self, window: DateRange, dim: str | None, seg: str) -> bool:
        """Whether the file has a row, of any age, for every cohort of a window in one row: a
        cohort with no row has no size, which is not 0."""
        return all((*cohort, dim, seg) in self.sizes for cohort in self.cohorts(window))

    def holds(self, window: DateRange, age: int, dim: str | None, seg: str) -> bool:
        """Whether the file has a row for every cohort of a window at one age of one row."""
        return all((*cohort, age, dim, seg) in self.rows for cohort in self.cohorts(window))

    def window(self, window: DateRange, age: int, dim: str | None, seg: str) -> _Window:
        """The cells at one age of one row over a window; a cell the file lacks is a blank one."""
        cells = [
            self.rows.get((start, end, age, dim, seg)) or self._blank(start, end, age, dim, seg)
            for start, end in self.cohorts(window)
        ]
        states = [cell_state(cell, self.header, self.header.as_of) for cell in cells]
        return _Window(
            state=min(states, key=_STRENGTH.__getitem__),
            size=sum(cell.cohort_size for cell in cells),
            kept=sum(cell.retained for cell in cells if cell.retained is not None),
            whole=all(cell.retained is not None for cell in cells),
        )

    def _blank(self, start: date, end: date, age: int, dim: str | None, seg: str) -> Cell:
        """The cell that a row the file lacks is read as: a blank one, in the unit of the other
        rows of its age."""
        return Cell(
            cohort_start=start,
            cohort_end=end,
            age=age,
            age_unit=self.units.get(age, "day"),
            cohort_size=self.sizes.get((start, end, dim, seg), 0),  # a row of another age
            retained=None,
            dim=dim,
            seg=seg,
            line=0,
        )

    def first_absent(
        self, windows: Windows, age: int, dim: str, values: list[str], *, older: bool = False
    ) -> str | None:
        """The first row, of the `all` row and the rows of `dim`, that a cohort of the two windows
        lacks, as `2026-11-25 D1 platform=Android`; None when none is lacking. A row of a cohort
        that is not yet due is not lacking: its cell is not yet observable, as for any blank cell.
        For the older pair (`older`) the window before is not read."""
        for window in (windows.base, windows.current):
            if older and window is windows.base:
                continue
            for start, end in self.cohorts(window):
                for row_dim, seg in ((None, "all"), *((dim, value) for value in values)):
                    if (start, end, age, row_dim, seg) in self.rows:
                        continue
                    blank = self._blank(start, end, age, row_dim, seg)
                    if cell_state(blank, self.header, self.header.as_of) != "not_yet_observable":
                        return f"{start} D{age} {'all' if row_dim is None else f'{dim}={seg}'}"
        return None

    def segment_sum(
        self, windows: Windows, age: int, dim: str, values: list[str], *, older: bool = False
    ) -> bool | None:
        """Whether, for every cohort of both windows, the rows of `dim` add to the `all` row. A row
        that a cohort lacks fails the sum (`first_absent`), unless the cohort is not yet due; a
        cohort that lacks a row and is not yet due, or for the older pair (`older`) a cohort of its
        base window that lacks a row, is not added and the answer, unless a cohort that is there
        fails, is None: nothing says that window is whole."""
        if self.first_absent(windows, age, dim, values, older=older):
            return False
        unread = False
        for window in (windows.base, windows.current):
            for start, end in self.cohorts(window):
                total = self.rows.get((start, end, age, None, "all"))
                parts = [self.rows.get((start, end, age, dim, value)) for value in values]
                if total is None or any(part is None for part in parts):
                    unread = True  # a cohort not yet due, or the window before of the older pair
                    continue
                rows = [part for part in parts if part is not None]
                if sum(part.cohort_size for part in rows) != total.cohort_size:
                    return False
                kept = [total.retained, *(part.retained for part in rows)]
                if None not in kept and sum(kept[1:]) != kept[0]:  # a blank cannot be compared
                    return False
        return None if unread else True
