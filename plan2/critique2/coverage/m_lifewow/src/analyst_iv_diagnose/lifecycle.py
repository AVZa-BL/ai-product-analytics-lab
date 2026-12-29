"""Lifecycle accounting of the players active in a window: flows of two transitions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.header import Aggregation, HeadlineKind
from analyst_iv_diagnose.periods import Basis, DateRange, Windows
from analyst_iv_diagnose.readers.players import Players

METRIC: Final[str] = "Active players in the window"  # the `metric` of every `lifecycle` entry

# A daily headline is read on single days, a weekly distinct one on its 7-day windows; the mean of
# a week's daily values has no set of players behind it.
_OFFERED: Final = {
    ("day_vs_week_earlier", "sum"),
    ("day_vs_week_earlier", "mean"),
    ("week_over_week", "as_given"),
    ("week_over_week", "mean"),
}


@dataclass(frozen=True, kw_only=True)
class Transition:
    """The flows between the players active before and the players active after."""

    win: Literal["W1", "W0"]
    active_before: int
    active_after: int
    new: int
    retained: int
    resurrected: int
    churned: int
    identities: bool  # after = new + retained + resurrected and before = retained + churned
    quick_ratio: Fraction | None  # (new + resurrected) / churned; None when churned is 0


def lifecycle_offered(
    basis: Basis, aggregation: Aggregation | None, headline: HeadlineKind
) -> bool:
    """True when the headline, basis and aggregation allow a lifecycle reading (else a blocker)."""
    return headline == "additive" and (basis, aggregation) in _OFFERED


def transitions(
    players: Players, first_seen: dict[str, date], windows: Windows
) -> tuple[Transition, Transition]:
    """The flows of the current window (W1) and of the base window (W0)."""
    before, base, current = (
        _active(players, window) for window in (windows.before, windows.base, windows.current)
    )
    return (
        _flows("W1", base, current, windows.current.first, first_seen),
        _flows("W0", before, base, windows.base.first, first_seen),
    )


def _active(players: Players, window: DateRange) -> frozenset[str]:
    """Each player active on any day of the window, once."""
    return frozenset().union(*(players.get(day, frozenset()) for day in window.dates()))


def _flows(
    win: Literal["W1", "W0"],
    earlier: frozenset[str],
    later: frozenset[str],
    first_day: date,
    first_seen: dict[str, date],
) -> Transition:
    """The flows from the earlier set to the later one, whose window opens on `first_day`: a
    player first seen from that day on is new, one first seen before it and not active in the
    earlier window is resurrected (also when first seen between the two windows)."""
    new = sum(1 for player in later if first_seen[player] >= first_day)
    retained = len(earlier & later)
    resurrected = sum(1 for player in later - earlier if first_seen[player] < first_day)
    churned = len(earlier - later)
    return Transition(
        win=win,
        active_before=len(earlier),
        active_after=len(later),
        new=new,
        retained=retained,
        resurrected=resurrected,
        churned=churned,
        identities=len(later) == new + retained + resurrected
        and len(earlier) == retained + churned,
        quick_ratio=Fraction(new + resurrected, churned) if churned else None,
    )
