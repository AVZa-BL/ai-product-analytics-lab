"""The change log: events enter only through this file, numbered ev1.. in file order."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from analyst_iv_diagnose.parameters import EventKind
from analyst_iv_diagnose.readers.table import Table


@dataclass(frozen=True, kw_only=True)
class Scope:
    """The part of the product an event touches."""

    pairs: tuple[tuple[str, str], ...]  # () is "all"; else (dimension, value) pairs that all hold

    def text(self) -> str:
        """`all`, `platform=iOS` or `platform=iOS;country=US`."""
        raise NotImplementedError

    def intersects(self, other: Scope) -> bool:
        """True unless the scopes hold different values of one dimension."""
        raise NotImplementedError


@dataclass(frozen=True, kw_only=True)
class Event:
    """One row of the change log."""

    id: str  # "ev1".. in file order
    start: date
    end: date  # equals start for a point event
    end_given: bool  # the `end` entry exists only when the log gives it
    kind: EventKind
    scope: Scope
    rollout_share: str | None  # printed only
    text: str  # "<name>: <description>" or the name alone
    name: str  # the text before its first colon, else the whole text


def read_changelog(table: Table) -> tuple[Event, ...]:
    """Type the rows; raises InputError for an unknown kind, a bad date or more than 30 events."""
    raise NotImplementedError
