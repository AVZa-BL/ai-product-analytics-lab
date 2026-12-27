"""The evidence ledger of the diagnosis: numbered facts that every sentence has to cite.

analyst_iv's Entry and Ledger, with what the diagnosis reads added to the entry (`text`, `file`,
`location`, `withheld`) and what it needs of the ledger (immutable growth, withholding, the prompt
block, the JSON). `key` is the entry's location and `source` its file, so a diagnosis entry is also
an analyst_iv entry. Ids are E1, E2, ... in insertion order and never change, because replays and
golden files cite them.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field, replace
from typing import Any, Literal

import importlib.util
import os
import sys
from pathlib import Path

# PROTOTYPE ONLY: main's analyst_iv/ledger.py loaded under another name, because the heavy
# analyst_iv is the one on this sandbox's path. The real form is the two imports of final/ledger.py.
_spec = importlib.util.spec_from_file_location(
    "main_ledger",
    Path(os.environ.get("MAIN_LEDGER") or Path(__file__).resolve().parents[3] / "main/src/analyst_iv/ledger.py"),
)
_main = importlib.util.module_from_spec(_spec)
sys.modules["main_ledger"] = _main
_spec.loader.exec_module(_main)
_Entry, _Ledger = _main.Entry, _main.Ledger
MainEntry, MainLedger = _Entry, _Ledger

from analyst_iv_diagnose.vocab import TRUSTS, UNITS, Trust, Unit

_JSON_KEYS = ("id", "label", "text", "value", "unit", "file", "location", "trust", "withheld")


@dataclass(frozen=True, kw_only=True)
class Fact:
    """What a reader or a computation hands to the ledger; the ledger adds the id."""

    label: str  # what the source calls it (column header, "Conversion rate (control)"); may be ""
    text: str  # exactly what the source says, cleaned; for a computed entry, one number as printed
    file: str  # the input's base name, or "analyst-iv-diagnose" for a computed entry
    location: str  # "paragraph 7", "line 3", or a computed entry's location string (locations.py)
    trust: Trust
    value: float | None = None  # set when text is exactly one number; else None
    unit: Unit | None = None

    def __post_init__(self) -> None:
        # The verifier reads trust and unit by equality, so a typo would silently open or close a
        # rule. A fact is refused when it is made, not at the end of a run.
        where = f"fact {self.file}, {self.location!r}"
        if self.trust not in TRUSTS:
            raise ValueError(f"{where}: unknown trust {self.trust!r}, expected one of {TRUSTS}")
        if self.unit is not None and self.unit not in UNITS:
            raise ValueError(f"{where}: unknown unit {self.unit!r}, expected one of {UNITS}")
        if self.unit is not None and self.value is None:
            raise ValueError(f"{where}: unit {self.unit!r} without a value")
        # The report's JSON is written with allow_nan=False.
        if self.value is not None and not math.isfinite(self.value):
            raise ValueError(f"{where}: value {self.value!r} is not a finite number")


@dataclass(frozen=True, kw_only=True)
class Entry(_Entry):
    """analyst_iv's Entry (id, key, label, value, unit, source, trust) with the fields the
    diagnosis reads. `key` and `source` are set from `location` and `file`, never passed."""

    value: float | None  # analyst_iv: int | float | str | bool
    unit: Unit | None  # analyst_iv: str
    text: str
    file: str
    location: str
    # True after Ledger.withhold: the id, label, file, location and trust stay; text, value and
    # unit are blank (a failed data check, or a share under its floor)
    withheld: bool = False
    key: str = field(init=False)
    source: str = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "key", self.location)
        object.__setattr__(self, "source", self.file)


@dataclass(frozen=True, kw_only=True)
class InputRecord:
    """Which bytes were read: one per input file, in --inputs order."""

    file: str
    sha256: str
    bytes: int
    kind: Literal["csv", "docx", "text", "image"]


class Ledger(_Ledger):
    """Ordered entries that are never changed: `extended` and `withhold` return a new ledger."""

    def __init__(self, entries: Iterable[Entry] = ()) -> None:
        super().__init__()
        self._entries.extend(entries)
        for number, entry in enumerate(self._entries, start=1):
            if entry.id != f"E{number}":
                raise ValueError(
                    f"entry {number} has the id {entry.id!r}; ids are E1, E2, ... in order"
                )
        # A dict, not arithmetic on the id: a model may cite any string, however long.
        self._by_id = {entry.id: entry for entry in self._entries}

    def add(self, **_: Any) -> Entry:
        raise TypeError("a diagnosis ledger grows with extended(facts), not add()")

    def __contains__(self, entry_id: object) -> bool:
        return entry_id in self._by_id

    def get(self, entry_id: str) -> Entry | None:
        return self._by_id.get(entry_id)

    def extended(self, facts: Iterable[Fact]) -> Ledger:
        """Return a new ledger with the facts appended after the existing entries."""
        first = len(self._entries) + 1
        added = [Entry(id=f"E{n}", **asdict(fact)) for n, fact in enumerate(facts, start=first)]
        return Ledger((*self._entries, *added))

    def withhold(self, ids: Iterable[str]) -> Ledger:
        """Return a new ledger where these entries have no text, value or unit and `withheld`
        True. An id that is not in the ledger raises ValueError."""
        chosen = set(ids)
        unknown = sorted(chosen - self._by_id.keys())
        if unknown:
            raise ValueError(f"cannot withhold {', '.join(unknown)}: no such entry in the ledger")
        blank: dict[str, Any] = {"text": "", "value": None, "unit": None}
        return Ledger(
            replace(entry, withheld=True, **blank) if entry.id in chosen else entry
            for entry in self._entries
        )

    def render(self) -> str:
        """One prompt line per entry, `E12 [parsed] label: text (file, location)`, with the word
        WITHHELD in place of the text of a withheld entry. A line break in any field becomes a
        space, so a header, a cell or a location cannot add a line of its own."""
        return "\n".join(_line(entry) for entry in self._entries)

    def to_json(self) -> list[dict[str, Any]]:
        """The entries as JSON-ready dicts: the nine keys of _JSON_KEYS, not `key` and `source`."""
        return [{name: getattr(entry, name) for name in _JSON_KEYS} for entry in self._entries]


def build_ledger(facts: Iterable[Fact]) -> Ledger:
    """Number facts E1.. in the order given and return the ledger."""
    return Ledger().extended(facts)


def one_line(text: str) -> str:
    """Every break that str.splitlines knows, not only the newline, becomes a space."""
    return " ".join(text.splitlines())


def _line(entry: Entry) -> str:
    label = one_line(entry.label)
    shown = "WITHHELD" if entry.withheld else one_line(entry.text)
    where = f"{one_line(entry.file)}, {one_line(entry.location)}"
    return f"{entry.id} [{entry.trust}] {label + ': ' if label else ''}{shown} ({where})"
