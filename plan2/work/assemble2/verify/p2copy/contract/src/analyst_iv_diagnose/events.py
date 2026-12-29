"""Relations, candidates, the chance count and coverage of the change log.

Only for an additive headline on 7-day windows whose total is beyond all earlier changes.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Literal

from analyst_iv_diagnose.decompose import AdditiveSplit
from analyst_iv_diagnose.periods import Windows
from analyst_iv_diagnose.rank import OnsetResult
from analyst_iv_diagnose.readers.changelog import Event

YesNo = Literal["yes", "no"]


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
    scope_share: Fraction | None  # None = withheld under share_floor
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
    """Relate each event to the onset of its scope's series; installs are read when given."""
    raise NotImplementedError


def candidates(
    events: tuple[Event, ...],
    windows: Windows,
    onsets: Mapping[str, OnsetResult],
    found: tuple[Relation, ...],
) -> tuple[Candidates, ...]:
    """The chance count: how often a window of L days holds as many events as observed.

    `found` are the relations, which say whose scope moved with the net change."""
    raise NotImplementedError


def coverage(events: tuple[Event, ...]) -> Coverage:
    """The number of events, their first and last date and the caveat."""
    raise NotImplementedError


def evidence_level(relation: Relation) -> Literal[0, 1]:
    """1 when the onset is in the window and the scope moved, else 0."""
    raise NotImplementedError
