"""Contribution and shares (additive), ratio split, effects, reversal, Shapley engine, funnel.

Every result is an exact Fraction; nothing is rounded here.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Literal

from analyst_iv_diagnose.header import Aggregation, Header, HeadlineKind
from analyst_iv_diagnose.parameters import GROSS_FLOOR, SHARE_FLOOR, TOP_SEGMENTS
from analyst_iv_diagnose.periods import DateRange, Windows
from analyst_iv_diagnose.readers.breakdown import TOTAL, Breakdown

_CROSSED = "(crossed)"
_NEEDS_AGGREGATION = "an additive breakdown needs an aggregation: sum, mean or as_given"

Cell = tuple[str, ...]  # one value per dimension column


@dataclass(frozen=True, kw_only=True)
class AdditiveRow:
    """One segment of an additive split."""

    seg: str  # "platform=iOS", "(other)" or a crossed cell "platform=iOS;country=US"
    base: Fraction
    current: Fraction
    change: Fraction
    own_change_pct: Fraction | None  # None when base is 0
    contribution_pp: Fraction  # change / total base
    share_of_change: Fraction | None  # None = withheld under share_floor or gross_floor
    share_base: Fraction
    share_current: Fraction
    rank: int  # by absolute change, ties by name


@dataclass(frozen=True, kw_only=True)
class AdditiveSplit:
    """The split of an additive headline by one dimension, or by the crossed cells."""

    dim: str  # a dimension, or "(crossed)"
    rows: tuple[AdditiveRow, ...]  # every row (the printed table); entries only for the top ones
    residual: Fraction | None  # the (total) row's change minus the parts'; only with a (total) row
    cuts: int  # number of segments beyond `top`, which the ledger folds into (other)
    shares_withheld: bool  # gross_floor withholds the shares of the whole dimension


@dataclass(frozen=True, kw_only=True)
class RatioRow:
    """One segment of a ratio split."""

    seg: str
    numerator_base: Fraction
    numerator_current: Fraction
    denominator_base: Fraction
    denominator_current: Fraction
    rate_base: Fraction
    rate_current: Fraction
    rate_change_pp: Fraction
    rate_term_pp: Fraction
    share_base: Fraction  # of the denominator
    share_current: Fraction
    rank: int  # by absolute rate term


@dataclass(frozen=True, kw_only=True)
class RatioSplit:
    """The split of a ratio headline by one dimension, or by the crossed cells."""

    dim: str  # a dimension or "(crossed)"
    rows: tuple[RatioRow, ...]
    rate_effect_pp: Fraction
    mix_effect_pp: Fraction
    reversal: bool  # the overall rate moves against every segment's rate
    entry_exit: tuple[str, ...]  # segments present in one window only
    age: int | None = None  # the retention age, set by the caller of a retention split


@dataclass(frozen=True, kw_only=True)
class TotalEffects:
    """What the numerator and what the denominator contributed to a ratio's change."""

    numerator_effect_pp: Fraction
    denominator_effect_pp: Fraction


@dataclass(frozen=True, kw_only=True)
class FunnelStep:
    """One conversion step of a funnel headline."""

    step: str
    rate_base: Fraction
    rate_current: Fraction
    contribution_pp: Fraction  # exact Shapley value over the subsets of the other steps


@dataclass(frozen=True, kw_only=True)
class Movement:
    """One entry set of the `movement` family."""

    metric: str
    kind: HeadlineKind
    age: int | None  # the retention age; None otherwise
    base: Fraction
    current: Fraction
    change: Fraction | None  # additive only
    change_pct: Fraction | None  # additive only
    change_pp: Fraction | None  # ratio, funnel and retention


@dataclass(frozen=True, kw_only=True)
class Analysis:
    """The typed results of one run on the breakdown."""

    movement: Movement
    additive: tuple[AdditiveSplit, ...]  # dimensions in column order, then (crossed); () if not
    ratio: tuple[RatioSplit, ...]  # likewise for a ratio headline
    effects: TotalEffects | None  # ratio headline only
    funnel: tuple[FunnelStep, ...]  # funnel headline only
    daily: Mapping[str, Mapping[date, Fraction]]  # headline by day: "all" and each "dim=value"


def additive_splits(
    data: Breakdown,
    windows: Windows,
    *,
    aggregation: Aggregation,
    top: int,
    share_floor: Fraction = SHARE_FLOOR,
    gross_floor: Fraction = GROSS_FLOOR,
) -> tuple[AdditiveSplit, ...]:
    """Split an additive headline by each dimension in column order, then by the crossed cells."""
    base, base_total = _values(data, windows.base, aggregation)
    current, current_total = _values(data, windows.current, aggregation)
    residual = None
    if data.has_total_row():
        parts = sum(current.values(), start=Fraction(0)) - sum(base.values(), start=Fraction(0))
        residual = current_total - base_total - parts
    cells = list(dict.fromkeys([*base, *current]))  # in the order of the file
    splits: list[tuple[str, dict[str, list[Cell]]]] = []
    for index, dimension in enumerate(data.dimensions):
        by_value: dict[str, list[Cell]] = {}
        for cell in cells:
            by_value.setdefault(f"{dimension}={cell[index]}", []).append(cell)
        splits.append((dimension, by_value))
    if len(data.dimensions) > 1:
        splits.append((_CROSSED, {_cell_name(data.dimensions, cell): [cell] for cell in cells}))
    return tuple(
        _split(
            dim,
            parts,
            base,
            current,
            residual,
            top=top,
            share_floor=share_floor,
            gross_floor=gross_floor,
        )
        for dim, parts in splits
    )


def window_value(
    data: Breakdown,
    windows: Windows,
    *,
    aggregation: Aggregation | None,
    which: Literal["W1", "W0"],
    seg: str = "all",
) -> Fraction:
    """The value of one segment ("all" or "dim=value") over the current or the base window.

    `W1` is the current window and `W0` the base window, each the later window of its pair; the
    window before the base is reached by passing the windows of the base against it."""
    window = windows.current if which == "W1" else windows.base
    cells, total = _values(data, window, aggregation)
    if seg == "all":
        return total if data.has_total_row() else sum(cells.values(), start=Fraction(0))
    wanted = [
        (data.dimensions.index(dimension), value)
        for dimension, _, value in (pair.partition("=") for pair in seg.split(";"))
    ]
    return sum(
        (held for cell, held in cells.items() if all(cell[i] == v for i, v in wanted)),
        start=Fraction(0),
    )


def movement(
    data: Breakdown, windows: Windows, *, metric: str, aggregation: Aggregation | None
) -> Movement:
    """The headline's base, current and change over the two windows."""
    base = window_value(data, windows, aggregation=aggregation, which="W0")
    current = window_value(data, windows, aggregation=aggregation, which="W1")
    change = current - base
    return Movement(
        metric=metric,
        kind="additive",
        age=None,
        base=base,
        current=current,
        change=change,
        change_pct=change / base if base else None,
        change_pp=None,
    )


def analyse(data: Breakdown, windows: Windows, header: Header) -> Analysis:
    """Run the arithmetic of the headline's kind: movement, splits, effects, funnel, series."""
    headline = movement(data, windows, metric=header.metric, aggregation=header.aggregation)
    assert header.aggregation is not None  # movement has refused a header without one
    return Analysis(
        movement=headline,
        additive=additive_splits(data, windows, aggregation=header.aggregation, top=TOP_SEGMENTS),
        ratio=(),
        effects=None,
        funnel=(),
        daily=_daily(data),
    )


def _values(
    data: Breakdown, window: DateRange, aggregation: Aggregation | None
) -> tuple[dict[Cell, Fraction], Fraction]:
    """What each cell holds over the window, and what the (total) row holds (0 when the table has
    none): the sum of the days, their mean, or the period of the table that is the window."""
    if aggregation is None:
        raise ValueError(_NEEDS_AGGREGATION)
    periods: set[date | str]
    if aggregation == "as_given":
        period: date | str | None = None
        if data.grain == "week":
            period = window.week_label()
        elif window.days == 1:
            period = window.first
        if period is None:
            raise ValueError(
                f"aggregation as_given reads one period of the table, and {window.iso()} is not"
                f" one {data.grain}"
            )
        periods = {period}
    elif data.grain == "week":
        raise ValueError(f"a week-grain breakdown needs aggregation as_given, not {aggregation}")
    else:
        periods = set(window.dates())
    has_total = data.has_total_row()
    total_row = (TOTAL,) * len(data.dimensions)
    cells: dict[Cell, Fraction] = {}
    total = Fraction(0)
    for row in data.rows:
        if row.period not in periods:
            continue
        assert row.value is not None  # an additive row carries its cell
        if has_total and row.dims == total_row:
            total += row.value
        else:
            cells[row.dims] = cells.get(row.dims, Fraction(0)) + row.value
    if aggregation == "mean":
        cells = {cell: held / window.days for cell, held in cells.items()}
        total /= window.days
    return cells, total


def _cell_name(dimensions: tuple[str, ...], cell: Cell) -> str:
    """A crossed cell as the ledger names it: `platform=iOS;country=US`."""
    return ";".join(
        f"{dimension}={value}" for dimension, value in zip(dimensions, cell, strict=True)
    )


def _split(
    dim: str,
    parts: dict[str, list[Cell]],
    base: dict[Cell, Fraction],
    current: dict[Cell, Fraction],
    residual: Fraction | None,
    *,
    top: int,
    share_floor: Fraction,
    gross_floor: Fraction,
) -> AdditiveSplit:
    """One split: `parts` maps each segment to the cells it holds."""
    held = {
        seg: (
            sum((base.get(cell, Fraction(0)) for cell in group), start=Fraction(0)),
            sum((current.get(cell, Fraction(0)) for cell in group), start=Fraction(0)),
        )
        for seg, group in parts.items()
    }
    base_total = sum((a for a, _ in held.values()), start=Fraction(0))
    current_total = sum((b for _, b in held.values()), start=Fraction(0))
    for window, total in (("base", base_total), ("current", current_total)):
        if total == 0:
            raise ValueError(
                f"{dim}: the total of the {window} window is 0, so no share is defined"
            )
    net = current_total - base_total
    gross = sum((abs(b - a) for a, b in held.values()), start=Fraction(0))
    withheld = net == 0 or abs(net) < gross_floor * gross
    ranked = sorted(held, key=lambda seg: (-abs(held[seg][1] - held[seg][0]), seg))
    rows = []
    for rank, seg in enumerate(ranked, start=1):
        a, b = held[seg]
        change = b - a
        shared = not withheld and abs(change) >= share_floor * abs(net)
        rows.append(
            AdditiveRow(
                seg=seg,
                base=a,
                current=b,
                change=change,
                own_change_pct=change / a if a else None,
                contribution_pp=change / base_total,
                share_of_change=change / net if shared else None,
                share_base=a / base_total,
                share_current=b / current_total,
                rank=rank,
            )
        )
    return AdditiveSplit(
        dim=dim,
        rows=tuple(rows),
        residual=residual,
        cuts=max(0, len(rows) - top),
        shares_withheld=withheld,
    )


def _daily(data: Breakdown) -> dict[str, dict[date, Fraction]]:
    """The headline by day, `all` and each `dimension=value`, from a day-grain table only."""
    if data.grain != "day":
        return {}
    has_total = data.has_total_row()
    total_row = (TOTAL,) * len(data.dimensions)
    series: dict[str, dict[date, Fraction]] = {}
    for row in data.rows:
        assert isinstance(row.period, date) and row.value is not None  # a day row, with its cell
        if has_total and row.dims == total_row:
            keys = ["all"]
        else:
            keys = [f"{d}={v}" for d, v in zip(data.dimensions, row.dims, strict=True)]
            if not has_total:
                keys.append("all")
        for key in keys:
            days = series.setdefault(key, {})
            days[row.period] = days.get(row.period, Fraction(0)) + row.value
    return series
