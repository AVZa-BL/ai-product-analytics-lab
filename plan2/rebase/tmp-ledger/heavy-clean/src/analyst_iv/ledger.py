"""The evidence ledger: numbered facts that every sentence of a readout has to cite.

Readers and the Referee bridge hand over `Fact`s; the ledger numbers them E1, E2, ... in the order
given and never renumbers them, because replays and golden files cite ids. It imports only
`vocab`, so it and the number matcher are both leaves of the import graph.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass, replace
from typing import Any, Literal

from analyst_iv.vocab import TRUSTS, UNITS, Trust, Unit

ENTRY_ID = re.compile(r"E[1-9][0-9]*")
# The most facts that the inputs of one run may hold: what one table gives at most (100 rows of 30
# cells). The readers that make a fact for every paragraph stop at the one that is too many, and
# the door adds up what all the readers made.
MAX_FACTS = 3_000
_LABEL_EDGE = 30  # the characters kept at each end of a header or of a row's first cell that is cut
_LABEL_CHARS = 2 * _LABEL_EDGE + len("...")  # a text of up to this many characters is kept whole


def is_entry_id(text: str) -> bool:
    """True when the whole text is a ledger id such as E12 (not e12, E012 or E 12)."""
    return ENTRY_ID.fullmatch(text) is not None


@dataclass(frozen=True, kw_only=True)
class Fact:
    """What a reader or the bridge hands to the ledger; the ledger adds the id."""

    label: str  # what the source calls it (column header, "Conversion rate (control)"); may be ""
    text: str  # exactly what the source says, cleaned (no-break spaces made ordinary, trimmed)
    file: str  # the input's base name, or a COMPUTED_SOURCES string
    # The header text inside a CSV location is the sender's and may hold a line break or a quote,
    # so code recognises a table cell by the START of its location.
    location: str  # "C3 (row 3, column 'orders')", "paragraph 7", "table 1, row 2, column 3", ...
    trust: Trust
    value: float | None = None  # set when text is exactly one number; else None
    unit: Unit | None = None

    def __post_init__(self) -> None:
        # The verifier reads trust and unit by equality, so a typo would silently open or close
        # V3 and V4 (image numbers, supported reasons). A fact is refused when it is made, in
        # the test of the reader that made it, not at the end of a run.
        where = f"fact {self.file}, {self.location!r}"
        if self.trust not in TRUSTS:
            raise ValueError(f"{where}: unknown trust {self.trust!r}, expected one of {TRUSTS}")
        if self.unit is not None and self.unit not in UNITS:
            raise ValueError(f"{where}: unknown unit {self.unit!r}, expected one of {UNITS}")
        if self.unit is not None and self.value is None:
            raise ValueError(f"{where}: unit {self.unit!r} without a value")
        # The readout's JSON is written with allow_nan=False.
        if self.value is not None and not math.isfinite(self.value):
            raise ValueError(f"{where}: value {self.value!r} is not a finite number")


@dataclass(frozen=True, kw_only=True)
class Entry:
    """A ledger entry: a Fact with an id (E1, E2, ...)."""

    id: str
    label: str
    text: str
    value: float | None
    unit: Unit | None
    file: str
    location: str
    trust: Trust
    # True after Ledger.withhold: the sender's own figure, kept as an id with its label, file,
    # location and trust but with no text, value or unit (after a failed sample ratio check)
    withheld: bool = False


@dataclass(frozen=True, kw_only=True)
class InputRecord:
    """Which bytes were read: one per input file, in --inputs order."""

    file: str
    sha256: str
    bytes: int
    kind: Literal["csv", "docx", "text", "image"]


class Ledger:
    """Immutable, ordered entries. Ids are E1.. in insertion order and never change."""

    entries: tuple[Entry, ...]

    def __init__(self, entries: Iterable[Entry] = ()) -> None:
        self.entries = tuple(entries)
        for number, entry in enumerate(self.entries, start=1):
            if entry.id != f"E{number}":
                raise ValueError(
                    f"entry {number} has the id {entry.id!r}; ids are E1, E2, ... in order"
                )
        # A dict, not arithmetic on the id: a model may cite any string, however long.
        self._by_id: dict[str, Entry] = {entry.id: entry for entry in self.entries}

    def __len__(self) -> int:
        return len(self.entries)

    def __iter__(self) -> Iterator[Entry]:
        return iter(self.entries)

    def __contains__(self, entry_id: object) -> bool:
        return entry_id in self._by_id

    def get(self, entry_id: str) -> Entry | None:
        """Return the entry with this id, or None."""
        return self._by_id.get(entry_id)

    def extended(self, facts: Iterable[Fact]) -> Ledger:
        """Return a new ledger with the facts appended after the existing entries."""
        first = len(self.entries) + 1
        added = [Entry(id=f"E{n}", **asdict(fact)) for n, fact in enumerate(facts, start=first)]
        return Ledger((*self.entries, *added))

    def withhold(self, ids: Iterable[str]) -> Ledger:
        """Return a new ledger where these entries have no text, value or unit and `withheld` True.

        Ids, order, labels, files, locations and trust stay, so every id a replay cites still
        exists; an id that is not in the ledger raises ValueError.
        """
        chosen = set(ids)
        unknown = sorted(chosen - self._by_id.keys())
        if unknown:
            raise ValueError(f"cannot withhold {', '.join(unknown)}: no such entry in the ledger")
        blank: dict[str, Any] = {"text": "", "value": None, "unit": None}
        return Ledger(
            replace(entry, withheld=True, **blank) if entry.id in chosen else entry
            for entry in self.entries
        )

    def render(self) -> str:
        """Return one prompt line per entry, `E12 [parsed] label: text (file, location)`, without
        the label and its colon when there is none, and with the word WITHHELD in place of the
        text of a withheld entry. A line break in any field becomes a space, so a header, a region
        or a cell cannot add a line of its own."""
        return "\n".join(_line(entry) for entry in self.entries)

    def to_json(self) -> list[dict[str, Any]]:
        """Return the entries as JSON-ready dicts, with `withheld` after `trust`. A Fact cannot hold
        NaN; the report writes the JSON with ensure_ascii=True and allow_nan=False."""
        return [asdict(entry) for entry in self.entries]


def build_ledger(facts: Iterable[Fact]) -> Ledger:
    """Number facts E1.. in the order given and return the ledger."""
    return Ledger().extended(facts)


def place(entry: Entry) -> str:
    """Where an entry is, as a person is told: its file and its location, on one line. A figure
    read from a picture has its file only: its location is the region that the model which read the
    picture wrote, with no limit of length or content, and a question line prints no sentence of a
    model. The region stays in the ledger and in the JSON report."""
    where = entry.file if entry.trust == "read-from-image" else f"{entry.file}, {entry.location}"
    return " ".join(where.split())


def short_label(text: str) -> str:
    """The text as a label or a location repeats it: a text of up to 63 characters whole, a longer
    one as its first 30 characters, three dots and its last 30, so that the end of a long header,
    where '(units)' or '(successes)' stands, stays visible. A header is repeated in every cell of
    its column and the first cell of a row in every other cell of the row, so a long one would be
    copied many times; the cell's own text is never cut. Two texts that differ only in the middle
    that is cut out get one label."""
    if len(text) <= _LABEL_CHARS:
        return text
    return f"{text[:_LABEL_EDGE]}...{text[-_LABEL_EDGE:]}"


_SENTENCE_END = re.compile(r"(?<=[.!?;])\s+|\n+")


def sentences(text: str) -> list[str]:
    """The sentences of a paragraph: it is cut after . ! ? and ; (when white space follows, so a
    point inside a number cuts nothing) and at every line break."""
    return [part.strip() for part in _SENTENCE_END.split(text) if part.strip()]


def one_line(text: str) -> str:
    """Every break that str.splitlines knows, not only the newline, becomes a space.

    This is the one rule that keeps what a sender wrote from adding a line to a prompt block: the
    ledger's lines and the lines of problems and questions both use it."""
    return " ".join(text.splitlines())


def _line(entry: Entry) -> str:
    label = one_line(entry.label)
    shown = "WITHHELD" if entry.withheld else one_line(entry.text)
    where = f"{one_line(entry.file)}, {one_line(entry.location)}"
    return f"{entry.id} [{entry.trust}] {label + ': ' if label else ''}{shown} ({where})"
