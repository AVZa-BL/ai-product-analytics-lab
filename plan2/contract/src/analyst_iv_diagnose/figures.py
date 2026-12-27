"""The number scanner of slice 1, copied with three edits: two exemptions and the counted nouns.

Every public name and signature is slice 1's. Slice 1 stays untouched; this is a separate copy.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from analyst_iv_diagnose.vocab import Unit


class NumberFormatError(ValueError):
    """A cell looks like a number but is in a format this tool does not read."""


@dataclass(frozen=True, kw_only=True)
class Figure:
    """One number exactly as written in a text, with what was written around it."""

    text: str
    start: int
    end: int
    value: float
    decimals: int
    unit: Unit | None
    hedge: str | None


@dataclass(frozen=True, kw_only=True)
class Stamp:
    """An ISO date or instant as written in a text."""

    text: str
    day: str
    moment: datetime | None

    def holds(self, stated: Stamp) -> bool:
        """True when this stamp, quoted from an entry, is what a sentence's stamp says."""
        raise NotImplementedError


def is_blank(char: str) -> bool:
    """True for a character that draws as nothing or as a blank."""
    raise NotImplementedError


def unescaped(text: str) -> str:
    """The text with its character references written out."""
    raise NotImplementedError


def readings(text: str) -> tuple[str, ...]:
    """What a blank character of the text may stand for: nothing, and a space when it holds one."""
    raise NotImplementedError


def scanned_text(text: str, blank: str | None = None) -> str:
    """The text as `scan` reads it: the offsets of its figures are in it."""
    raise NotImplementedError


def scan(text: str, blank: str | None = None) -> tuple[Figure, ...]:
    """The claimable numbers of a text; ids, versions and constants are not returned."""
    raise NotImplementedError


def scan_dates(text: str) -> tuple[Stamp, ...]:
    """The ISO dates and instants of a text, which `scan` leaves out of its figures."""
    raise NotImplementedError


def read_figure(text: str) -> tuple[float | None, Unit | None]:
    """Read a cell or figure string as (value, unit); NumberFormatError if unreadable."""
    raise NotImplementedError


def entry_figures(text: str, value: float | None, unit: Unit | None) -> tuple[Figure, ...]:
    """The figures a ledger entry may be quoted as: its value with unit, else its text's."""
    raise NotImplementedError


def agrees(sentence: Figure, source: Figure) -> bool:
    """True when the sentence figure equals the source at the sentence's decimals, unit and sign."""
    raise NotImplementedError


def spelled_quantities(text: str, blank: str | None = None) -> tuple[str, ...]:
    """Quantities written in words that code cannot check: a percent, a multiple, a counted noun."""
    raise NotImplementedError
