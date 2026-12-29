"""Typed results to `Fact`s, in the fixed order of the families, with withholding and top cuts.

The one place a result becomes an entry. Ids are assigned by the Ledger, never typed in code;
code finds an entry by its location.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.cohorts import ContrastResult, InstallsResult, RetentionCell
from analyst_iv_diagnose.decompose import (
    AdditiveRow,
    AdditiveSplit,
    FunnelStep,
    Movement,
    RatioRow,
    RatioSplit,
    TotalEffects,
)
from analyst_iv_diagnose.events import Candidates, Coverage, Relation
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.ledger import Fact, Ledger
from analyst_iv_diagnose.lifecycle import METRIC, Transition, lifecycle_offered
from analyst_iv_diagnose.locations import (
    FAMILIES,
    FAMILY_ORDER,
    family_of,
    make,
    parse,
    stat_class,
)
from analyst_iv_diagnose.parameters import PARAMETERS, SHARE_FLOOR, TOP_SEGMENTS, EntryClass
from analyst_iv_diagnose.periods import DateRange, Windows
from analyst_iv_diagnose.premise import Premise
from analyst_iv_diagnose.quality import WITHHOLDS, Check, reaches
from analyst_iv_diagnose.rank import Kind, SeriesRange, count_looks, series_range
from analyst_iv_diagnose.readers.changelog import Event
from analyst_iv_diagnose.vocab import Unit

FILE: Final[str] = "analyst-iv-diagnose"  # the `file` of every computed entry


@dataclass(frozen=True, kw_only=True)
class Computed:
    """Every typed result of one run. The fields of the later families default to empty."""

    header: Header
    windows: Windows
    checks: tuple[Check, ...]
    movements: tuple[Movement, ...] = ()  # the headline's, then the other metric's at each age
    additive: tuple[AdditiveSplit, ...] = ()
    ratio: tuple[RatioSplit, ...] = ()
    total_effects: TotalEffects | None = None
    funnel: tuple[FunnelStep, ...] = ()
    daily: Mapping[str, Mapping[date, Fraction]] = field(default_factory=dict)  # "all", "dim=value"
    # What each day of `daily` is over when the headline is a rate (same keys and days): the range
    # of a rate weighs each day by it. Empty for an additive headline.
    denominators: Mapping[str, Mapping[date, Fraction]] = field(default_factory=dict)
    # The range entry sets beyond the total's pair: the log's scopes, the retention totals.
    ranges: tuple[SeriesRange, ...] = ()
    premise: Premise | None = None
    events: tuple[Event, ...] = ()
    relations: tuple[Relation, ...] = ()
    candidates: tuple[Candidates, ...] = ()
    coverage: Coverage | None = None
    lifecycle: tuple[Transition, Transition] | None = None  # the current window's, then the base's
    retention: tuple[RetentionCell, ...] = ()  # the cells of the current window, then the older's
    installs: tuple[InstallsResult, ...] = ()
    contrasts: tuple[ContrastResult, ...] = ()
    retention_ages: tuple[int, ...] = ()  # every age the retention file holds, declared or not


# For each numeric class: the decimals written, the factor from the result to the number written
# (a percent is the fraction times 100), the `Fact.unit` and the unit in words of the label.
_CLASSES: Final[Mapping[EntryClass, tuple[int, int, Unit | None, str]]] = {
    "cnt": (0, 1, None, "number"),
    "val": (1, 1, None, "number"),
    "pct2": (2, 100, "percent", "percent"),
    "pct1": (1, 100, "percent", "percent"),
    "pp": (6, 1, "pp", "percentage points"),
    "p4": (4, 1, None, "number"),
    "ratio2": (2, 1, None, "number"),
    "day": (0, 1, None, "days"),
}
_WINDOW_WORDS: Final[Mapping[str, str]] = {
    "W1": "current against base",
    "W0": "base against the window before it",
}
_PARAMETER_CLASS: Final[Mapping[str, EntryClass]] = {p.name: p.klass for p in PARAMETERS}
_DAY_PAIR: Final[str] = " (a day against the same weekday a week earlier)"
_CROSSED: Final[str] = "(crossed)"
# The statistics of a crossed cell; a dimension's segment has them all.
_CROSSED_STATS: Final[frozenset[str]] = frozenset({"change", "own_change_pct", "share_of_change"})
# a value written as an entry with no text: a share under its floor, a change from no one
_BLANK: Final[str] = ""
_SHARES: Final[frozenset[tuple[str, str]]] = frozenset(
    {("split", "share_of_change"), ("relation", "scope_share"), ("lifecycle", "new_change_pct")}
)
# The flag that says a table does not add up is the finding of the check that withholds the rest of
# its entries, so no check withholds it.
_NEVER_HELD: Final[tuple[str, str]] = ("retention", "segment_sum")
# The statements of the premise that restate a figure or the sign of the movement: a check that
# withholds the movement withholds them too, or they would print what it withholds.
_RESTATES: Final[frozenset[str]] = frozenset(
    {"size_agrees", "direction_agrees", "other_metric_agrees"}
)


def _written(klass: EntryClass, value: Fraction | int | float) -> Decimal:
    """The number that an entry of the class writes for a result: rounded half up, a zero with no
    sign."""
    decimals, scale, _, _ = _CLASSES[klass]
    exact = Decimal(repr(float(value))) * scale
    rounded = exact.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    return abs(rounded) if rounded == 0 else rounded


def number_fact(location: str, klass: EntryClass, value: Fraction | int | float) -> Fact:
    """A fact whose text, value and unit are those of the class; rounded half up once, here."""
    text = str(_written(klass, value))
    return _fact(location, klass, text, float(text), _CLASSES[klass][2])


def _excludes_zero(low: float, high: float) -> bool:
    """Whether an interval leaves out 0 as its two entries print it, which is what the table, the
    gate and the sentences read: a low of 0.0000000248 is printed 0.000000 and leaves it in."""
    return _written("pp", low) > 0 or _written("pp", high) < 0


def words_fact(location: str, text: str) -> Fact:
    """A fact of class `words`: a date, a phrase, `yes` or `no`."""
    return _fact(location, "words", text)


def _fact(
    location: str,
    klass: EntryClass,
    text: str,
    value: float | None = None,
    unit: Unit | None = None,
) -> Fact:
    return Fact(
        label=_label(location, klass),
        text=text,
        file=FILE,
        location=location,
        trust="computed",
        value=value,
        unit=unit,
    )


def label_of(location: str, *, windows: Windows) -> str:
    """The label: metric, segment, window in words, age, event and stat with its unit.

    The words of a window are the same for every pair of dates, so `windows` is not read."""
    loc = parse(location)
    if loc.kind == "parameters" and loc.keys["stat"] == "value":
        return _label(location, _PARAMETER_CLASS[loc.keys["name"]])
    return _label(location, stat_class(loc.kind, loc.keys["stat"]))


def _label(location: str, klass: EntryClass) -> str:
    keys = parse(location).keys
    seg, dim = keys.get("seg", "all"), keys.get("dim")
    stat = keys["stat"].replace("_", " ")
    parts = [
        keys.get("metric"),
        None if seg == "all" else seg,
        _WINDOW_WORDS.get(keys.get("win", "")),
        f"D{keys['age']}" if "age" in keys else None,
        keys.get("ev"),
        keys.get("name") or keys.get("step"),
        dim if dim is not None and (seg == "all" or dim in (_CROSSED, "(total)")) else None,
        stat if klass == "words" else f"{stat} ({_CLASSES[klass][3]})",
    ]
    return ", ".join(part for part in parts if part)


def total_ranges(computed: Computed) -> tuple[SeriesRange, ...]:
    """The range of the total for the current and the base window, from its daily series.

    Nothing when the run has no daily series of the total (a table of weeks has none), and no range
    for a window whose change cannot be taken (a day of it missing, an additive older window of 0,
    or a day of a rate with no denominator). The total has an onset only when its change is beyond
    all the earlier changes, and not on a day pair. A rate weighs each of its days by what it is
    over, so that the change of its range is the movement's.
    """
    daily = computed.daily.get("all")
    if not daily:
        return ()
    movement = computed.movements[0]
    kind: Kind = "additive" if movement.kind == "additive" else "rate"
    denominators = computed.denominators["all"] if kind == "rate" else None
    day_grain = computed.windows.basis == "week_over_week"
    wins: tuple[Literal["W1", "W0"], ...] = ("W1", "W0")
    found = []
    for win in wins:
        try:
            ranged = series_range(
                movement.metric,
                win,
                "all",
                kind,
                daily,
                computed.windows,
                denominators=denominators,
                with_onset=day_grain,
            )
        except ValueError:  # a day missing, an additive older window of 0, a rate day with none
            continue
        found.append(
            ranged if ranged.rank.position == "beyond_all" else replace(ranged, onset=None)
        )
    return tuple(found)


def top_cut[T](rows: Sequence[T], top: int) -> tuple[tuple[T, ...], int]:
    """The largest `top` rows and how many fall into `(other)`; rows are ranked already."""
    return tuple(rows[:top]), max(0, len(rows) - top)


def segment_names(computed: Computed) -> tuple[str, ...]:
    """The segments that the ledger holds entries of, as a split writes them (`platform=iOS`): the
    largest rows of each dimension's split, with no crossed cell and no `(other)`. The splits of
    the retention at an age that is not the headline's are not named: they hold the same names."""
    head = computed.movements[0].age if computed.movements else None
    return tuple(
        row.seg
        for splits in (
            computed.additive,
            [split for split in computed.ratio if split.age == head],
        )
        for split in splits
        if split.dim != _CROSSED
        for row in top_cut(split.rows, TOP_SEGMENTS)[0]
    )


def facts(computed: Computed) -> tuple[Fact, ...]:
    """Every family but `gate`, in the family order; the ranges of the total and the looks too."""
    written: list[Fact] = []
    for family in FAMILY_ORDER:
        if family in _WRITERS:
            written += _WRITERS[family](computed)
    return tuple(written)


def withheld_ids(ledger: Ledger, computed: Computed) -> tuple[str, ...]:
    """The ids of the entries a failed check withholds and of those written with no text."""
    ids = []
    for entry in ledger:
        family = family_of(entry.location)
        if family is None:  # an entry parsed from an input has the file's own location
            continue
        keys = parse(entry.location).keys
        under_floor = not entry.text and (family, keys["stat"]) in _SHARES
        held_as = "movement" if family == "premise" and keys["stat"] in _RESTATES else family
        held = (family, keys["stat"]) != _NEVER_HELD and any(
            _held_back(check, held_as, keys.get("win")) for check in computed.checks
        )
        if under_floor or held:
            ids.append(entry.id)
    return tuple(ids)


def _held_back(check: Check, family: str, win: str | None) -> bool:
    """Whether this check withholds an entry of this family and window: only a failed check has
    families to withhold, and an entry with no window (the contrast) is withheld whole."""
    return family in check.withholds and reaches(WITHHOLDS[check.name].windows, win)


def _entries(
    kind: str,
    keys: Mapping[str, str],
    values: Mapping[str, object],
    *,
    rate: bool = False,
    whole: bool = True,
) -> list[Fact]:
    """The entries of one location: the statistics of the family that `values` holds, in the order
    of the family's list. A value of None is undefined and has no entry; `_BLANK` is an entry with
    no text. `rate` and `whole` pick the class of a statistic that has two."""
    written = []
    for stat in FAMILIES[kind].stats:
        value = values.get(stat)
        if value is None:
            continue
        location = make(kind, **keys, stat=stat)
        klass = stat_class(kind, stat, rate=rate, whole=whole)
        if value == _BLANK:
            written.append(_fact(location, klass, ""))
        elif klass == "words":
            written.append(words_fact(location, str(value)))
        else:
            assert isinstance(value, Fraction | int | float)
            written.append(number_fact(location, klass, value))
    return written


def _parameters(computed: Computed) -> list[Fact]:
    written = []
    for p in PARAMETERS:
        location = make("parameters", name=p.name, stat=p.stat)
        if isinstance(p.value, str):
            written.append(words_fact(location, p.text))
        else:
            written.append(number_fact(location, p.klass, p.value))
    return written


def _windows(computed: Computed) -> list[Fact]:
    windows, header = computed.windows, computed.header
    pair = _DAY_PAIR if windows.basis == "day_vs_week_earlier" else ""
    written = []
    for win, base, current in (
        ("W1", windows.base, windows.current),
        ("W0", windows.before, windows.base),
    ):
        values = {
            "dates": f"base {_dates(base)}; current {_dates(current)}{pair}",
            "basis": f"{windows.basis}{pair}",
            "length_days": current.days,
            "as_of": header.as_of.isoformat(),
            "data_through": header.data_through,
            "time_zone": header.time_zone,
        }
        written += _entries("window", {"win": win}, values)
    return written


def _dates(window: DateRange) -> str:
    label = window.week_label()
    return window.iso() if label is None else f"{window.iso()} ({label})"


def _checks(computed: Computed) -> list[Fact]:
    written = []
    for check in computed.checks:
        text = (
            "passed"
            if check.state == "passed"
            else f"{check.state}: {check.reason}; checkable with: {check.needs}"
        )
        written += _entries("check", {"name": check.name}, {"state": text})
    count = Counter(check.state for check in computed.checks)
    totals = {
        "n_passed": count["passed"],
        "n_failed": count["failed"],
        "n_not_checkable": count["not_checkable"],
    }
    return written + _entries("check", {"name": "(all)"}, totals)


def _movements(computed: Computed) -> list[Fact]:
    return [fact for movement in computed.movements for fact in _movement_entries(movement)]


def _movement_entries(movement: Movement) -> list[Fact]:
    keys = {"metric": movement.metric, "win": "W1", "seg": "all"}
    if movement.age is not None:
        keys["age"] = str(movement.age)
    values = {
        "base": movement.base,
        "current": movement.current,
        "change": movement.change,
        "change_pct": movement.change_pct,
        "change_pp": movement.change_pp,
    }
    return _entries("movement", keys, values, rate=movement.kind != "additive")


def change_texts(movement: Movement) -> tuple[str, str]:
    """The texts that the entries of a movement hold for its change in percent and its change, as
    the ledger writes them. A movement with no change in percent (a rate, or an additive one over
    a base of 0) has '' for it, and a rate's change is its change in points."""
    texts = {parse(fact.location).keys["stat"]: fact.text for fact in _movement_entries(movement)}
    return texts.get("change_pct", ""), texts.get("change", texts.get("change_pp", ""))


def _ratio_keys(computed: Computed, age: int | None) -> dict[str, str]:
    """The keys of a ratio split: the headline's metric, or the retention's at its age."""
    if age is None or computed.header.retention is None:
        return {"metric": computed.header.metric, "win": "W1"}
    return {"metric": computed.header.retention.metric, "win": "W1", "age": str(age)}


def _splits(computed: Computed) -> list[Fact]:
    keys = {"metric": computed.header.metric, "win": "W1"}
    written = []
    for split in computed.additive:
        written += _split(keys | {"dim": split.dim}, split)
    whole = _whole(computed.ratio)
    for ratio in computed.ratio:
        written += _ratio_split(_ratio_keys(computed, ratio.age) | {"dim": ratio.dim}, ratio, whole)
    if computed.total_effects is not None:
        effects = {
            "numerator_effect_pp": computed.total_effects.numerator_effect_pp,
            "denominator_effect_pp": computed.total_effects.denominator_effect_pp,
        }
        written += _entries("split", keys | {"dim": "(total)", "seg": "all"}, effects)
    return written


def _split(keys: dict[str, str], split: AdditiveSplit) -> list[Fact]:
    """One split: the entries of the whole (a dimension's only), then each of the largest rows by
    rank, then the rest of the rows as `(other)`."""
    crossed = split.dim == _CROSSED
    kept, cut = top_cut(split.rows, TOP_SEGMENTS)
    written = []
    if not crossed:
        whole = {
            "residual": split.residual,
            "cuts": cut,
            "shares_withheld": "yes" if split.shares_withheld else "no",
        }
        written += _entries("split", keys | {"seg": "all"}, whole)
    for row in kept:
        values = _values(row) | {"rank": row.rank}
        written += _entries("split", keys | {"seg": row.seg}, _kept(values, crossed))
    if cut:
        other = _other(split, split.rows[len(kept) :])
        seg = "(other)" if crossed else f"{split.dim}=(other)"
        written += _entries("split", keys | {"seg": seg}, _kept(_values(other), crossed))
    return written


def _kept(values: Mapping[str, object], crossed: bool) -> dict[str, object]:
    return {stat: v for stat, v in values.items() if not crossed or stat in _CROSSED_STATS}


def _values(row: AdditiveRow) -> dict[str, object]:
    return {
        "base": row.base,
        "current": row.current,
        "change": row.change,
        "own_change_pct": row.own_change_pct,
        "contribution_pp": row.contribution_pp,
        # a share under its floor is an entry with no text, withheld with the failed checks'
        "share_of_change": _BLANK if row.share_of_change is None else row.share_of_change,
        "share_base": row.share_base,
        "share_current": row.share_current,
    }


def _other(split: AdditiveSplit, rest: Sequence[AdditiveRow]) -> AdditiveRow:
    """The rows beyond the top taken as one row, with each figure as the split takes it."""
    base = sum((row.base for row in rest), start=Fraction(0))
    current = sum((row.current for row in rest), start=Fraction(0))
    base_total = sum((row.base for row in split.rows), start=Fraction(0))
    current_total = sum((row.current for row in split.rows), start=Fraction(0))
    net = current_total - base_total
    change = current - base
    shared = not split.shares_withheld and abs(change) >= SHARE_FLOOR * abs(net)
    return AdditiveRow(
        seg=f"{split.dim}=(other)",
        base=base,
        current=current,
        change=change,
        own_change_pct=change / base if base else None,
        contribution_pp=change / base_total,
        share_of_change=change / net if shared else None,
        share_base=base / base_total,
        share_current=current / current_total,
        rank=0,  # the rest has no rank entry
    )


def _whole(splits: Sequence[RatioSplit]) -> bool:
    """Whether every count of the table is a whole number: then the counts are written as whole
    numbers, and else with one decimal, all of them alike."""
    return all(
        count.denominator == 1
        for split in splits
        for row in split.rows
        for count in (
            row.numerator_base,
            row.numerator_current,
            row.denominator_base,
            row.denominator_current,
        )
    )


def _ratio_split(keys: dict[str, str], split: RatioSplit, whole: bool) -> list[Fact]:
    """One ratio split: the entries of the whole (a dimension's cuts, then the two effects, the
    reversal flag and the segments of one window only, of every row), then each of the largest
    segments by rank, then the rest as `(other)`. The crossed cells have the whole, with no cuts,
    and nothing else."""
    crossed = split.dim == _CROSSED
    kept, cut = top_cut(split.rows, TOP_SEGMENTS)
    effects = {
        "cuts": None if crossed else cut,
        "rate_effect_pp": split.rate_effect_pp,
        "mix_effect_pp": split.mix_effect_pp,
        "reversal": "yes" if split.reversal else "no",
        "entry_exit": ", ".join(split.entry_exit) or "none",
    }
    written = _entries("split", keys | {"seg": "all"}, effects)
    if not crossed:
        for row in kept:
            written += _entries("split", keys | {"seg": row.seg}, _ratio_values(row), whole=whole)
        if cut:
            other = _ratio_other(split, split.rows[len(kept) :])
            values = _ratio_values(other) | {"rank": None}  # the rest has no rank entry
            written += _entries("split", keys | {"seg": other.seg}, values, whole=whole)
    return written


def _ratio_other(split: RatioSplit, rest: Sequence[RatioRow]) -> RatioRow:
    """The rows beyond the top taken as one row, with each figure as the split takes it: the counts
    and the shares add up, a rate is that of the sums (a window with no denominator takes the
    other window's rate), and the rate term is the sum of the terms."""

    def total(name: str) -> Fraction:
        return sum((getattr(row, name) for row in rest), start=Fraction(0))

    a0, a1 = total("numerator_base"), total("numerator_current")
    b0, b1 = total("denominator_base"), total("denominator_current")
    r0 = a0 / b0 if b0 else a1 / b1
    r1 = a1 / b1 if b1 else r0
    return RatioRow(
        seg=f"{split.dim}=(other)",
        numerator_base=a0,
        numerator_current=a1,
        denominator_base=b0,
        denominator_current=b1,
        rate_base=r0,
        rate_current=r1,
        rate_change_pp=r1 - r0,
        rate_term_pp=total("rate_term_pp"),
        share_base=total("share_base"),
        share_current=total("share_current"),
        rank=0,
    )


def ratio_cells(
    computed: Computed, dim: str, shown: Mapping[str, object], age: int | None = None
) -> dict[str, dict[str, str]]:
    """The text that the entries of each row of the ratio split of a dimension (at an age, for the
    retention) hold, for the rows that are not among the `shown` segments (the ledger folds them
    into `(other)`); a statistic that is undefined is left out."""
    whole = _whole(computed.ratio)  # the class of the counts is the table's, decided once
    keys = _ratio_keys(computed, age) | {"dim": dim}
    return {
        row.seg: {
            parse(fact.location).keys["stat"]: fact.text
            for fact in _entries("split", keys | {"seg": row.seg}, _ratio_values(row), whole=whole)
        }
        for split in computed.ratio
        if split.dim == dim and split.age == age
        for row in split.rows
        if row.seg not in shown
    }


def _ratio_values(row: RatioRow) -> dict[str, object]:
    change = row.denominator_current - row.denominator_base
    return {
        "numerator_base": row.numerator_base,
        "numerator_current": row.numerator_current,
        "denominator_base": row.denominator_base,
        "denominator_current": row.denominator_current,
        "denominator_change": change,
        # a segment that had no denominator in the base window has no percent change of it
        "denominator_change_pct": change / row.denominator_base if row.denominator_base else None,
        "rate_base": row.rate_base,
        "rate_current": row.rate_current,
        "rate_change_pp": row.rate_change_pp,
        "rate_term_pp": row.rate_term_pp,
        "share_base": row.share_base,
        "share_current": row.share_current,
        "rank": row.rank,
    }


def _funnel(computed: Computed) -> list[Fact]:
    """The rates of each step but the first and its contribution to the end-to-end change."""
    keys = {"metric": computed.header.metric, "win": "W1"}
    written = []
    for step in computed.funnel:
        values = {
            "rate_base": step.rate_base,
            "rate_current": step.rate_current,
            "contribution_pp": step.contribution_pp,
        }
        written += _entries("funnel", keys | {"step": step.step}, values)
    return written


def _ranges(computed: Computed) -> list[Fact]:
    """The range of the total, then of each series given with the run: its statistics and, for a
    series with an onset, the onset. A series of a rate is written in points."""
    rates = {m.metric: m.kind != "additive" for m in computed.movements}
    written = []
    for ranged in (*total_ranges(computed), *computed.ranges):
        keys = {"metric": ranged.metric, "win": ranged.win, "seg": ranged.seg}
        if ranged.age is not None:
            keys["age"] = str(ranged.age)
        rank, onset = ranged.rank, ranged.onset
        values = {
            "current": rank.current,
            "n": rank.n,
            "p_min": rank.p_min,
            "five_percent_n": rank.five_percent_n,
            "median": rank.median,
            "min": rank.low,
            "max": rank.high,
            "position": rank.position,
            "onset": None if onset is None else onset.onset,
            "onset_days": None if onset is None else onset.onset_days,
        }
        written += _entries("range", keys, values, rate=rates[ranged.metric])
    return written


def _looks(computed: Computed) -> list[Fact]:
    """The looks of the run: its series (each exceeded when beyond all its earlier changes; a
    retention range that cannot be judged is none), its retention intervals of the current window
    that compare observable cells, and its event contrasts (each exceeded when its interval
    leaves out 0). A run with no look has none."""
    series = [
        s
        for s in (*total_ranges(computed), *computed.ranges)
        if not (s.age is not None and s.rank.position == "cannot_be_judged")
    ]
    intervals = [
        cell.newcombe
        for cell in computed.retention
        if cell.win == "W1" and cell.state == "observable" and cell.newcombe is not None
    ]
    looks = count_looks(
        tuple(s.rank.position == "beyond_all" for s in series),
        tuple(_excludes_zero(i.low, i.high) for i in intervals),
        tuple(_excludes_zero(c.low, c.high) for c in computed.contrasts),
    )
    values = {
        "m": looks.m,
        "k": looks.k,
        "m_series": looks.m_series,
        "m_intervals": looks.m_intervals,
        "m_contrasts": looks.m_contrasts,
    }
    return _entries("looks", {}, values) if looks.m else []


def _events(computed: Computed) -> list[Fact]:
    """The log's rows in file order: one line that holds the row, and its dates and share as the
    file gives them (the end only when the file gives it)."""
    written = []
    for event in computed.events:
        days = f"{event.start}..{event.end}" if event.end_given else f"{event.start}"
        line = f"{event.id} | {days} | {event.kind} | {event.scope.text()} | {event.text}"
        values = {
            "description": line,
            "start": f"{event.start}",
            "end": f"{event.end}" if event.end_given else None,
            "rollout_share": event.rollout_share,
        }
        written += _entries("event", {"ev": event.id}, values)
    return written


def _relations(computed: Computed) -> list[Fact]:
    """Each event against the movement of the series its scope names; a share under its floor is
    an entry with no text. What the onset does not give (a lag, the overlaps) has no entry."""
    written = []
    for found in computed.relations:
        keys = {
            "metric": computed.header.metric,
            "win": "W1",
            "seg": found.series,
            "ev": found.ev,
        }
        values = {
            "onset_series": found.onset_series,
            "onset": found.onset.onset,
            "lag_start": found.lag_start,
            "lag_end": found.lag_end,
            "in_window": found.in_window,
            "scope_share": _BLANK if found.scope_share is None else found.scope_share,
            "scope_share_base": found.scope_share_base,
            "scope_moved": found.scope_moved,
            "overlaps": found.overlaps,
            "overlaps_in_scope": found.overlaps_in_scope,
            "installs_lag": found.installs_lag,
        }
        written += _entries("relation", keys, values)
    return written


def _candidates(computed: Computed) -> list[Fact]:
    """How many events are listed near the onset of each series that has one, and how often that
    many are listed by chance."""
    written = []
    for found in computed.candidates:
        values = {
            "n_in_L": found.n_in_L,
            "n_window_scope": found.n_window_scope,
            "n_on_onset_day": found.n_on_onset_day,
            "n_days_at_least": found.n_days_at_least,
            "n_days_checked": found.n_days_checked,
        }
        written += _entries("candidates", {"win": "W1", "seg": found.seg}, values)
    return written


def _coverage(computed: Computed) -> list[Fact]:
    """What the log lists and its caveat; a run with no log has none."""
    found = computed.coverage
    if found is None:
        return []
    values = {
        "events_listed": found.events_listed,
        "first_date": f"{found.first_date}",
        "last_date": f"{found.last_date}",
        "caveat": found.caveat,
    }
    return _entries("coverage", {}, values)


def _premise(computed: Computed) -> list[Fact]:
    """What the brief says, read against the run: seven statements in the family's order. A run
    with no premise has none."""
    if computed.premise is None:
        return []
    values = {stat: getattr(computed.premise, stat) for stat in FAMILIES["premise"].stats}
    return _entries("premise", {}, values)


def _lifecycle(computed: Computed) -> list[Fact]:
    """The flows of the two transitions; only the current one has the figures of the one before
    it. A basis that offers no lifecycle, or a run with no players file, has none."""
    found = computed.lifecycle
    if found is None or not lifecycle_offered(
        computed.header.basis, computed.header.aggregation, computed.movements[0].kind
    ):
        return []
    current, base = found
    written: list[Fact] = []
    for transition, previous in ((current, base), (base, None)):
        values: dict[str, object] = {
            "active_before": transition.active_before,
            "active_after": transition.active_after,
            "change": transition.active_after - transition.active_before,
            "quick_ratio": transition.quick_ratio,
            "identities": "yes" if transition.identities else "no",
        }
        for flow in ("new", "retained", "resurrected", "churned"):
            values[flow] = getattr(transition, flow)
            if previous is not None:
                values[f"{flow}_previous"] = getattr(previous, flow)
                values[f"{flow}_vs_previous"] = getattr(transition, flow) - getattr(previous, flow)
        if previous is not None:
            values["quick_ratio_previous"] = previous.quick_ratio
            # a change from no new players at all is no percent
            values["new_change_pct"] = (
                Fraction(transition.new - previous.new, previous.new) if previous.new else _BLANK
            )
        written += _entries(
            "lifecycle", {"metric": METRIC, "win": transition.win, "seg": "all"}, values
        )
    return written


def _definition(computed: Computed) -> str:
    """The header's retention keys as one text: what a retained install is."""
    spec = computed.header.retention
    assert spec is not None  # a retention cell exists only when the header begins the set
    return (
        f"kind {spec.kind}; return_event {spec.return_event}; anchor_event {spec.anchor_event};"
        f" denominator {spec.denominator}; window_model {spec.window_model};"
        f" lag_days {spec.lag_days}"
    )


def _retention(computed: Computed) -> list[Fact]:
    """The cells of each age, row and window: the state and the sizes always, the counts and the
    intervals when the cells of both windows are there to be counted."""
    spec = computed.header.retention
    written: list[Fact] = []
    for cell in computed.retention:
        assert spec is not None
        keys = {
            "metric": spec.metric,
            "win": cell.win,
            "age": str(cell.age),
            "seg": "all" if cell.dim is None else f"{cell.dim}={cell.seg}",
        }
        if cell.dim is not None:
            keys["dim"] = cell.dim
        values: dict[str, object] = {
            "cell_state": cell.state,
            "cohort_size_base": cell.cohort_size_base,
            "cohort_size_current": cell.cohort_size_current,
            "definition": _definition(computed),
            "segment_sum": None
            if cell.segment_sum is None
            else "yes"
            if cell.segment_sum
            else "no",
        }
        if cell.wilson_base and cell.wilson_current and cell.newcombe:
            values |= {
                "retained_base": cell.retained_base,
                "retained_current": cell.retained_current,
                "wilson_low_base": cell.wilson_base.low,
                "wilson_high_base": cell.wilson_base.high,
                "wilson_low_current": cell.wilson_current.low,
                "wilson_high_current": cell.wilson_current.high,
                "newcombe_low": cell.newcombe.low,
                "newcombe_high": cell.newcombe.high,
                "interval_level": cell.newcombe.level,
            }
        written += _entries("retention", keys, values)
    return written


def _installs(computed: Computed) -> list[Fact]:
    """The cohort sizes of each row and the days that the installs of the current window lie
    below (a fall) or above (a rise) those of the same weekday of the base window."""
    written: list[Fact] = []
    for found in computed.installs:
        keys = {"win": found.win, "seg": "all" if found.dim is None else f"{found.dim}={found.seg}"}
        if found.dim is not None:
            keys["dim"] = found.dim
        side = "above" if found.rise else "below"
        values: dict[str, object] = {
            "base": found.base,
            "current": found.current,
            "change_pct": found.change_pct,
            f"first_day_{side}_base": found.first_day_below_base,
            f"days_{side}_base": found.days_below_base,
            "installs_onset": None if found.installs_onset is None else found.installs_onset.onset,
        }
        written += _entries("installs", keys, values)
    return written


def _contrasts(computed: Computed) -> list[Fact]:
    """Each event's retention before and from its start, over whole weeks each side."""
    written: list[Fact] = []
    for found in computed.contrasts:
        keys = {"ev": found.ev, "age": str(found.age), "seg": found.seg}
        values = {
            "rate_before": found.rate_before,
            "rate_from": found.rate_from,
            "change_pp": found.change_pp,
            "low": found.low,
            "high": found.high,
            "interval_level": found.level / 100,
            "days_each_side": found.days_each_side,
        }
        written += _entries("contrast", keys, values)
    return written


_WRITERS: Final[Mapping[str, Callable[[Computed], list[Fact]]]] = {
    "parameters": _parameters,
    "window": _windows,
    "check": _checks,
    "movement": _movements,
    "split": _splits,
    "funnel": _funnel,
    "range": _ranges,
    "looks": _looks,
    "premise": _premise,
    "event": _events,
    "relation": _relations,
    "candidates": _candidates,
    "coverage": _coverage,
    "lifecycle": _lifecycle,
    "retention": _retention,
    "installs": _installs,
    "contrast": _contrasts,
}
