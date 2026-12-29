"""Lifecycle accounting of the players active in a window: flows of two transitions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.header import Aggregation, HeadlineKind
from analyst_iv_diagnose.periods import Basis, Windows
from analyst_iv_diagnose.readers.players import Players

METRIC: Final[str] = "Active players in the window"  # the `metric` of every `lifecycle` entry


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
    raise NotImplementedError


def transitions(
    players: Players, first_seen: dict[str, date], windows: Windows
) -> tuple[Transition, Transition]:
    """The flows of the current window (W1) and of the base window (W0)."""
    raise NotImplementedError
