"""Relations, candidates, the chance count and coverage of the change log.

Only for an additive headline on 7-day windows whose total is beyond all earlier changes.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.decompose import AdditiveSplit
from analyst_iv_diagnose.parameters import GROSS_FLOOR, L_DAYS, SHARE_FLOOR
from analyst_iv_diagnose.periods import DateRange, Windows
from analyst_iv_diagnose.rank import OnsetResult
from analyst_iv_diagnose.readers.changelog import Event, Scope

YesNo = Literal["yes", "no"]

# The fixed sentence printed beside the log; code writes N, D1 and D2.
CAVEAT: Final = (
    "The change log lists <N> events from <D1> to <D2>; it may be incomplete: a cause that "
    "is not logged cannot be found, and an event that precedes the movement is a filter "
    "result, not a finding."
)
_FLAGGED: Final = "all (the scope names more than one dimension, so the total is read)"
_NO_ONSET: Final = OnsetResult(onset="none", onset_days=None, days_checked=0)
_L: Final = timedelta(days=L_DAYS)


@dataclass(frozen=True, kw_only=True)
class Relation:
    """One entry set of the `relation` family: an event against the movement."""

    ev: str
    series: str  # the segment the event's scope is read on; "all" for the total
    onset_series: str  # words
    onset: OnsetResult
    in_window: YesNo
    lag_start: int | None  # days from the event's start to the onset; only when onset is a date
    lag_end: int | None  # likewise from the event's end
    scope_share: Fraction | None  # None = withheld under share_floor or scope_moved cannot_say
    scope_share_base: Fraction
    scope_moved: Literal["yes", "no", "cannot_say"]
    overlaps: int | None
    overlaps_in_scope: int | None
    installs_lag: int | None  # days; None unless the onset and the installs' onset are dates


@dataclass(frozen=True, kw_only=True)
class Candidates:
    """One entry set of the `candidates` family, per series whose onset is a date."""

    seg: str
    n_in_L: int
    n_window_scope: int
    n_on_onset_day: int
    n_days_at_least: int
    n_days_checked: int


@dataclass(frozen=True, kw_only=True)
class Coverage:
    """What the log lists, and the fixed caveat printed beside it."""

    events_listed: int
    first_date: date
    last_date: date
    caveat: str  # the fixed sentence with N, D1 and D2 filled by code


def relations(
    events: tuple[Event, ...],
    windows: Windows,
    splits: tuple[AdditiveSplit, ...],
    onsets: Mapping[str, OnsetResult],
    *,
    installs: Mapping[str, OnsetResult] | None = None,
) -> tuple[Relation, ...]:
    """Relate each event to the onset of its scope's series, in log order.

    The scope is read on the finest split, the crossed cells of a table with two dimensions or
    more. An event whose scope matches no cell (it names a dimension that is not a column, or a
    value that no row holds) has no relation (its scope is not checkable), and a day pair has none
    at all. A scope whose share of the net change cannot be judged (`scope_moved` is `cannot_say`)
    has no share. `onsets` and `installs` are keyed by series: `all` or `dimension=value`.
    """
    if windows.basis != "week_over_week" or not splits:
        return ()
    cells = [(dict(_pairs(row.seg)), row.base, row.change) for row in splits[-1].rows]
    delta = sum((change for _, _, change in cells), start=Fraction(0))
    base_total = sum((base for _, base, _ in cells), start=Fraction(0))
    found = []
    for event in events:
        inside = [
            (base, change)
            for pairs, base, change in cells
            if all(pairs.get(name) == value for name, value in event.scope.pairs)
        ]
        if not inside:
            continue
        delta_in = sum((change for _, change in inside), start=Fraction(0))
        gross = abs(delta_in) + abs(delta - delta_in)
        if delta == 0 or abs(delta) < GROSS_FLOOR * gross:
            moved = "cannot_say"
        else:
            moved = "yes" if delta_in / delta >= SHARE_FLOOR else "no"
        withheld = moved == "cannot_say" or abs(delta_in) < SHARE_FLOOR * abs(delta)
        series, words = _series(event.scope)
        onset = onsets.get(series, _NO_ONSET)
        day = onset.onset if isinstance(onset.onset, date) else None
        installs_onset = (installs or {}).get(series, _NO_ONSET).onset
        in_window, lag_start, lag_end, overlaps, in_scope, installs_lag = _timing(
            event, events, day, installs_onset
        )
        found.append(
            Relation(
                ev=event.id,
                series=series,
                onset_series=words,
                onset=onset,
                in_window=in_window,
                lag_start=lag_start,
                lag_end=lag_end,
                scope_share=None if withheld else delta_in / delta,
                scope_share_base=sum((base for base, _ in inside), start=Fraction(0)) / base_total,
                scope_moved=moved,
                overlaps=overlaps,
                overlaps_in_scope=in_scope,
                installs_lag=installs_lag,
            )
        )
    return tuple(found)


def candidates(
    events: tuple[Event, ...],
    windows: Windows,
    onsets: Mapping[str, OnsetResult],
    found: tuple[Relation, ...],
) -> tuple[Candidates, ...]:
    """The chance count: how often a window of L days holds as many events as observed.

    One entry for each series of `onsets` whose onset is a date, in the order given; `found` are
    the relations, which say whose scope moved with the net change.
    """
    moved = {relation.ev for relation in found if relation.scope_moved == "yes"}
    days = DateRange(first=windows.base.first, last=windows.current.last).dates()
    entries = []
    for seg, onset in onsets.items():
        day = onset.onset
        if not isinstance(day, date):
            continue
        listed = [event for event in events if _meets(event, day - _L, day)]
        entries.append(
            Candidates(
                seg=seg,
                n_in_L=len(listed),
                n_window_scope=sum(event.id in moved for event in listed),
                n_on_onset_day=sum(_meets(event, day, day) for event in events),
                n_days_at_least=sum(
                    sum(_meets(event, d - _L, d) for event in events) >= len(listed) for d in days
                ),
                n_days_checked=len(days),
            )
        )
    return tuple(entries)


def coverage(events: tuple[Event, ...]) -> Coverage:
    """The number of events, their first and last date and the caveat."""
    first = min(event.start for event in events)
    last = max(event.end for event in events)
    caveat = (
        CAVEAT.replace("<N>", str(len(events)))
        .replace("<D1>", first.isoformat())
        .replace("<D2>", last.isoformat())
    )
    return Coverage(events_listed=len(events), first_date=first, last_date=last, caveat=caveat)


def evidence_level(relation: Relation) -> Literal[0, 1]:
    """1 when the onset is in the window and the scope moved, else 0."""
    return 1 if relation.in_window == "yes" and relation.scope_moved == "yes" else 0


def _meets(event: Event, first: date, last: date) -> bool:
    """True when the event's interval meets the days `first` to `last`."""
    return event.start <= last and event.end >= first


def _timing(
    event: Event, events: tuple[Event, ...], day: date | None, installs_onset: object
) -> tuple[YesNo, int | None, int | None, int | None, int | None, int | None]:
    """What the onset day says of the event: whether it is in the candidate window, its lags, the
    events around it and the installs lag; without a date, only `no`."""
    if day is None:
        return "no", None, None, None, None, None
    around = [e for e in events if e.id != event.id and _meets(e, day - _L, day + _L)]
    return (
        "yes" if _meets(event, day - _L, day) else "no",
        (day - event.start).days,
        (day - event.end).days,
        len(around),
        sum(e.scope.intersects(event.scope) for e in around),
        (day - installs_onset).days if isinstance(installs_onset, date) else None,
    )


def _pairs(seg: str) -> list[tuple[str, str]]:
    """`platform=iOS;country=US` as its (dimension, value) pairs."""
    return [(name, value) for name, _, value in (part.partition("=") for part in seg.split(";"))]


def _series(scope: Scope) -> tuple[str, str]:
    """The series an event is read on, and the words that say so."""
    if not scope.pairs:
        return "all", "all"
    if len(scope.pairs) == 1:
        return scope.text(), scope.text()
    return "all", _FLAGGED
