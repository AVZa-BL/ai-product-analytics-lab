"""Contribution and shares (additive), ratio split, effects, reversal, Shapley engine, funnel.

Every result is an exact Fraction; nothing is rounded here.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, replace
from datetime import date
from fractions import Fraction
from itertools import combinations, pairwise
from math import factorial, prod
from operator import attrgetter
from typing import Literal

from analyst_iv_diagnose.header import Aggregation, Header, HeadlineKind
from analyst_iv_diagnose.parameters import (
    FUNNEL_STEPS_MAX,
    GROSS_FLOOR,
    SHARE_FLOOR,
    TOP_SEGMENTS,
)
from analyst_iv_diagnose.periods import DateRange, Windows
from analyst_iv_diagnose.readers.breakdown import TOTAL, Breakdown, Row

_CROSSED = "(crossed)"
_NEEDS_AGGREGATION = "an additive breakdown needs an aggregation: sum, mean or as_given"
_NEEDS_STEPS = "a funnel breakdown needs funnel_steps: the step names, first to last"

Cell = tuple[str, ...]  # one value per dimension column
Measure = Callable[[Row], Fraction | None]  # what a row counts; None when it counts nothing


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
    # What each day of `daily` is over, for a rate: the day's denominator, or its users at the
    # first step (funnel, "all" only); the same keys and days. {} for an additive headline.
    denominators: Mapping[str, Mapping[date, Fraction]]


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
        for dim, parts in _groups(data, cells)
    )


def ratio_splits(data: Breakdown, windows: Windows) -> tuple[RatioSplit, ...]:
    """Split a ratio headline by each dimension in column order, then by the crossed cells."""
    base, current = _cell_counts(data, windows.base), _cell_counts(data, windows.current)
    cells = list(dict.fromkeys([*base, *current]))  # in the order of the file
    return tuple(_ratio_split(dim, parts, base, current) for dim, parts in _groups(data, cells))


def total_effects(
    numerators: tuple[Fraction, Fraction], denominators: tuple[Fraction, Fraction]
) -> TotalEffects:
    """What the numerator and what the denominator contributed to the change of a ratio, from the
    (base, current) pairs of each: the change of the numerator at the average reciprocal of the
    denominator, and the change of that reciprocal at the average numerator. Together they make the
    change of the ratio exactly."""
    (a0, a1), (b0, b1) = numerators, denominators
    return TotalEffects(
        numerator_effect_pp=(a1 - a0) * (1 / b0 + 1 / b1) / 2,
        denominator_effect_pp=(a0 + a1) * (1 / b1 - 1 / b0) / 2,
    )


def two_factor_split(
    weights: tuple[Fraction, Fraction], rates: tuple[Fraction, Fraction]
) -> tuple[Fraction, Fraction]:
    """The rate effect and the mix effect of one segment from its (base, current) weights and
    rates: the change of the rate at the average weight, and the change of the weight at the
    average rate."""
    (w0, w1), (r0, r1) = weights, rates
    return (w0 + w1) / 2 * (r1 - r0), (r0 + r1) / 2 * (w1 - w0)


def shapley(base: tuple[Fraction, ...], current: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    """Exact Shapley value of each factor of a product that moves from `base` to `current`: the
    change it causes, averaged over every order in which the factors change. The values add up to
    the change of the product; a factor of 0 needs no care, for nothing is divided or logged."""
    count = len(base)
    values = []
    for k in range(count):
        others = [i for i in range(count) if i != k]
        total = Fraction(0)
        for size in range(count):
            weight = Fraction(factorial(size) * factorial(count - size - 1), factorial(count))
            for moved in combinations(others, size):
                rest = prod(current[i] if i in moved else base[i] for i in others)
                total += weight * rest * (current[k] - base[k])
        values.append(total)
    return tuple(values)


def funnel(data: Breakdown, windows: Windows, steps: tuple[str, ...]) -> tuple[FunnelStep, ...]:
    """The contribution of each conversion step to the end-to-end change (at most 6 steps)."""
    if len(steps) > FUNNEL_STEPS_MAX:
        raise ValueError(
            f"a funnel has at most {FUNNEL_STEPS_MAX} steps, and funnel_steps names {len(steps)}"
        )
    base, current = (
        _step_rates(data, windows.base, steps),
        _step_rates(data, windows.current, steps),
    )
    shares = shapley(base, current)
    return tuple(
        FunnelStep(step=step, rate_base=b, rate_current=c, contribution_pp=share)
        for step, b, c, share in zip(steps[1:], base, current, shares, strict=True)
    )


def window_value(
    data: Breakdown,
    windows: Windows,
    *,
    aggregation: Aggregation | None,
    which: Literal["W1", "W0"],
    seg: str = "all",
) -> Fraction:
    """The value of one segment ("all" or "dim=value") over the current or the base window: of an
    additive breakdown, or of a ratio breakdown, whose value is the sum of the numerators over the
    sum of the denominators (a funnel's value is built by `analyse`, which has its steps).

    `W1` is the current window and `W0` the base window, each the later window of its pair; the
    window before the base is reached by passing the windows of the base against it."""
    window = windows.current if which == "W1" else windows.base
    if data.kind == "ratio":
        numerator, denominator = _ratio(data, window, seg)
        if denominator == 0:
            raise ValueError(f"the denominator of {window.iso()} is 0, so no rate is defined")
        return numerator / denominator
    return _pick(data, *_values(data, window, aggregation), seg)


def movement(
    data: Breakdown, windows: Windows, *, metric: str, aggregation: Aggregation | None
) -> Movement:
    """The headline's base, current and change over the two windows (additive or ratio)."""
    base = window_value(data, windows, aggregation=aggregation, which="W0")
    current = window_value(data, windows, aggregation=aggregation, which="W1")
    change = current - base
    if data.kind == "ratio":
        return Movement(
            metric=metric,
            kind="ratio",
            age=None,
            base=base,
            current=current,
            change=None,
            change_pct=None,
            change_pp=change,
        )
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
    if data.kind == "funnel":
        return _analyse_funnel(data, windows, header)
    headline = movement(data, windows, metric=header.metric, aggregation=header.aggregation)
    if data.kind == "ratio":
        (a0, b0), (a1, b1) = _ratio(data, windows.base), _ratio(data, windows.current)
        rates, over = _daily_rates(
            _daily_sums(data, attrgetter("numerator")),
            _daily_sums(data, attrgetter("denominator")),
        )
        return Analysis(
            movement=headline,
            additive=(),
            ratio=ratio_splits(data, windows),
            effects=total_effects((a0, a1), (b0, b1)),
            funnel=(),
            daily=rates,
            denominators=over,
        )
    assert header.aggregation is not None  # movement has refused a header without one
    return Analysis(
        movement=headline,
        additive=additive_splits(data, windows, aggregation=header.aggregation, top=TOP_SEGMENTS),
        ratio=(),
        effects=None,
        funnel=(),
        daily=_daily_sums(data, attrgetter("value")),
        denominators={},
    )


def _analyse_funnel(data: Breakdown, windows: Windows, header: Header) -> Analysis:
    """A funnel headline is the end-to-end rate: the product of the rates of its steps."""
    if not header.funnel_steps:
        raise ValueError(_NEEDS_STEPS)
    steps = funnel(data, windows, header.funnel_steps)
    base = prod((step.rate_base for step in steps), start=Fraction(1))
    current = prod((step.rate_current for step in steps), start=Fraction(1))
    first, last = header.funnel_steps[0], header.funnel_steps[-1]
    rates, users = _daily_rates(
        _daily_sums(data, _users_at(last)), _daily_sums(data, _users_at(first))
    )
    return Analysis(
        movement=Movement(
            metric=header.metric,
            kind="funnel",
            age=None,
            base=base,
            current=current,
            change=None,
            change_pct=None,
            change_pp=current - base,
        ),
        additive=(),
        ratio=(),
        effects=None,
        funnel=steps,
        daily={key: days for key, days in rates.items() if key == "all"},  # the others are summed
        denominators={key: days for key, days in users.items() if key == "all"},
    )


def _periods(data: Breakdown, window: DateRange) -> Collection[date | str | None]:
    """The periods of the table that a window is made of: its days, or its week."""
    return set(window.dates()) if data.grain == "day" else {window.week_label()}


def _sum_rows(
    data: Breakdown, periods: Collection[date | str | None], measure: Measure
) -> tuple[dict[Cell, Fraction], Fraction]:
    """What each cell counts over the periods, and what the (total) row counts (0 when the table
    has none)."""
    has_total = data.has_total_row()
    total_row = (TOTAL,) * len(data.dimensions)
    cells: dict[Cell, Fraction] = {}
    total = Fraction(0)
    for row in data.rows:
        held = measure(row)
        if row.period not in periods or held is None:
            continue
        if has_total and row.dims == total_row:
            total += held
        else:
            cells[row.dims] = cells.get(row.dims, Fraction(0)) + held
    return cells, total


def _pick(data: Breakdown, cells: dict[Cell, Fraction], total: Fraction, seg: str) -> Fraction:
    """One segment of what a table counts: `all` (the (total) row when there is one, else the sum
    of the cells), or the cells that hold `dimension=value`, crossed ones joined by `;`."""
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
    cells, total = _sum_rows(data, periods, attrgetter("value"))
    if aggregation == "mean":
        cells = {cell: held / window.days for cell, held in cells.items()}
        total /= window.days
    return cells, total


def _ratio(data: Breakdown, window: DateRange, seg: str = "all") -> tuple[Fraction, Fraction]:
    """The numerator and the denominator that one segment counts over the window."""
    periods = _periods(data, window)
    return (
        _pick(data, *_sum_rows(data, periods, attrgetter("numerator")), seg),
        _pick(data, *_sum_rows(data, periods, attrgetter("denominator")), seg),
    )


def _cell_counts(data: Breakdown, window: DateRange) -> dict[Cell, tuple[Fraction, Fraction]]:
    """The numerator and the denominator of each cell over the window."""
    periods = _periods(data, window)
    numerators, _ = _sum_rows(data, periods, attrgetter("numerator"))
    denominators, _ = _sum_rows(data, periods, attrgetter("denominator"))
    return {cell: (held, denominators[cell]) for cell, held in numerators.items()}


def _users_at(step: str) -> Measure:
    """The users that a funnel row counts at the step; the rows of other steps count nothing."""
    return lambda row: row.value if row.step == step else None


def _step_rates(data: Breakdown, window: DateRange, steps: tuple[str, ...]) -> tuple[Fraction, ...]:
    """The rate of each step after the first: its users over the users of the step before (0
    when that step has none), over the window."""
    periods = _periods(data, window)
    users = [_pick(data, *_sum_rows(data, periods, _users_at(step)), "all") for step in steps]
    if users[0] == 0:
        raise ValueError(f"the first step of {window.iso()} has no users, so no rate is defined")
    return tuple(after / before if before else Fraction(0) for before, after in pairwise(users))


def _groups(data: Breakdown, cells: list[Cell]) -> list[tuple[str, dict[str, list[Cell]]]]:
    """The splits of a table: each dimension in column order, then the crossed cells. Each maps
    a segment to the cells it holds."""
    splits: list[tuple[str, dict[str, list[Cell]]]] = []
    for index, dimension in enumerate(data.dimensions):
        by_value: dict[str, list[Cell]] = {}
        for cell in cells:
            by_value.setdefault(f"{dimension}={cell[index]}", []).append(cell)
        splits.append((dimension, by_value))
    if len(data.dimensions) > 1:
        splits.append((_CROSSED, {_cell_name(data.dimensions, cell): [cell] for cell in cells}))
    return splits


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


def _ratio_split(
    dim: str,
    parts: dict[str, list[Cell]],
    base: dict[Cell, tuple[Fraction, Fraction]],
    current: dict[Cell, tuple[Fraction, Fraction]],
) -> RatioSplit:
    """One split: `parts` maps each segment to the cells it holds. A segment that has a
    denominator in one window only takes its rate from the other, so that it has a mix term
    and no rate term."""
    held = {seg: (_add(base, group), _add(current, group)) for seg, group in parts.items()}
    held = {seg: pair for seg, pair in held.items() if pair[0][1] or pair[1][1]}
    base_total = sum((b0 for (_, b0), _ in held.values()), start=Fraction(0))
    current_total = sum((b1 for _, (_, b1) in held.values()), start=Fraction(0))
    rows = []
    rate_effect = mix_effect = Fraction(0)
    for seg, ((a0, b0), (a1, b1)) in held.items():
        w0, w1 = b0 / base_total, b1 / current_total
        r0 = a0 / b0 if b0 else a1 / b1
        r1 = a1 / b1 if b1 else r0
        rate, mix = two_factor_split((w0, w1), (r0, r1))
        rate_effect += rate
        mix_effect += mix
        rows.append(
            RatioRow(
                seg=seg,
                numerator_base=a0,
                numerator_current=a1,
                denominator_base=b0,
                denominator_current=b1,
                rate_base=r0,
                rate_current=r1,
                rate_change_pp=r1 - r0,
                rate_term_pp=rate,
                share_base=w0,
                share_current=w1,
                rank=0,
            )
        )
    ranked = sorted(rows, key=lambda row: (-abs(row.rate_term_pp), row.seg))
    ranked = [replace(row, rank=rank) for rank, row in enumerate(ranked, start=1)]
    # The rate of the whole moved by rate effect + mix effect. It moves against the rate of every
    # segment that has one in both windows, and there are at least two such segments.
    change = rate_effect + mix_effect
    both = [row for row in ranked if row.denominator_base and row.denominator_current]
    return RatioSplit(
        dim=dim,
        rows=tuple(ranked),
        rate_effect_pp=rate_effect,
        mix_effect_pp=mix_effect,
        reversal=len(both) >= 2 and all(row.rate_change_pp * change < 0 for row in both),
        entry_exit=tuple(row.seg for row in ranked if row not in both),
    )


def _add(
    counts: dict[Cell, tuple[Fraction, Fraction]], group: list[Cell]
) -> tuple[Fraction, Fraction]:
    """The numerator and the denominator that the cells of a segment hold in one window."""
    held = [counts[cell] for cell in group if cell in counts]
    return (
        sum((a for a, _ in held), start=Fraction(0)),
        sum((b for _, b in held), start=Fraction(0)),
    )


def _daily_sums(data: Breakdown, measure: Measure) -> dict[str, dict[date, Fraction]]:
    """What the rows count by day, `all` and each `dimension=value`, from a day-grain table only."""
    if data.grain != "day":
        return {}
    has_total = data.has_total_row()
    total_row = (TOTAL,) * len(data.dimensions)
    series: dict[str, dict[date, Fraction]] = {}
    for row in data.rows:
        held = measure(row)
        assert isinstance(row.period, date)  # a day row
        if held is None:
            continue
        if has_total and row.dims == total_row:
            keys = ["all"]
        else:
            keys = [f"{d}={v}" for d, v in zip(data.dimensions, row.dims, strict=True)]
            if not has_total:
                keys.append("all")
        for key in keys:
            days = series.setdefault(key, {})
            days[row.period] = days.get(row.period, Fraction(0)) + held
    return series


def _daily_rates(
    tops: dict[str, dict[date, Fraction]], bottoms: dict[str, dict[date, Fraction]]
) -> tuple[dict[str, dict[date, Fraction]], dict[str, dict[date, Fraction]]]:
    """The rate of each series by day and what each is over; a day with nothing counted below has
    neither."""
    over = {key: {day: held for day, held in days.items() if held} for key, days in bottoms.items()}
    rates = {
        key: {day: tops.get(key, {}).get(day, Fraction(0)) / held for day, held in days.items()}
        for key, days in over.items()
    }
    return rates, over
