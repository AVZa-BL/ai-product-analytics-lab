"""The change log: events enter only through this file, numbered ev1.. in file order."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Final

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.parameters import CHANGE_LOG_MAX, EVENT_KINDS, EventKind
from analyst_iv_diagnose.periods import PeriodError, parse_day
from analyst_iv_diagnose.readers.table import Table

_MAX_PROBLEMS = 20  # a refusal keeps this many individual problems (InputError.problems)
_REQUIRED: Final = ("start", "kind", "scope", "text")
_COLUMNS: Final = ("start", "end", "kind", "scope", "rollout_share", "text")
_KINDS: Final[dict[str, EventKind]] = {kind: kind for kind in EVENT_KINDS}
_BAD_DATE = "is not an ISO date (2026-11-23)"
_BAD_SCOPE = "is not all or dimension=value pairs joined by ;"
_NO_NAME = "has no name; write the event's name, or <name>: <description>"
_HOLDS_BAR = "holds ' | ', which separates the parts of an event"


@dataclass(frozen=True, kw_only=True)
class Scope:
    """The part of the product an event touches."""

    pairs: tuple[tuple[str, str], ...]  # () is "all"; else (dimension, value) pairs that all hold

    def text(self) -> str:
        """`all`, `platform=iOS` or `platform=iOS;country=US`."""
        return ";".join(f"{name}={value}" for name, value in self.pairs) or "all"

    def intersects(self, other: Scope) -> bool:
        """True unless the scopes hold different values of one dimension."""
        mine = dict(self.pairs)
        return all(mine.get(name, value) == value for name, value in other.pairs)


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


def event_name(text: str) -> str:
    """The name of an event: its text before the first colon, trimmed, or the whole text when it
    has no colon. The reader, the tables and the verifiers all take it from here."""
    return text.partition(":")[0].strip()


def read_changelog(table: Table) -> tuple[Event, ...]:
    """Type the rows; raises InputError for a missing or unknown column, an unknown kind, a bad
    scope or date, an end before its start, a text with no name, a scope or a text that holds
    ` | `, or more than 30 events."""
    file, columns = table.file, table.header
    for name in _REQUIRED:
        if name not in columns:
            raise InputError(f"{file}: has no column named {name}")
    for name in columns:
        if name not in _COLUMNS:
            raise InputError(f"{file}: {name} is not one of {', '.join(_COLUMNS)}")
    if len(table.rows) > CHANGE_LOG_MAX:
        raise InputError(
            f"{file}: {len(table.rows)} events; the limit is {CHANGE_LOG_MAX};"
            " pass the part that is about the test"
        )
    events: list[Event] = []
    problems: list[str] = []
    found = 0
    for line, cells in enumerate(table.rows, start=2):
        record = dict(zip(columns, cells, strict=True))
        failures: list[tuple[str, str]] = []  # the column and what is wrong with its cell
        start = _day(record["start"], "start", failures)
        end_text = record.get("end", "")
        end = _day(end_text, "end", failures) if end_text else None
        if start and end and end < start:
            failures.append(("end", "ends before it starts"))
        kind = _KINDS.get(record["kind"])
        if kind is None:
            failures.append(("kind", f"is not one of the event kinds {', '.join(EVENT_KINDS)}"))
        scope, text = _one_line(record["scope"]), _one_line(record["text"])
        pairs = _pairs(scope)
        if pairs is None:
            failures.append(("scope", _BAD_SCOPE))
        elif _holds_bar(scope):
            failures.append(("scope", _HOLDS_BAR))
        name = event_name(text)
        if not name:
            failures.append(("text", _NO_NAME))
        elif _holds_bar(text):
            failures.append(("text", _HOLDS_BAR))
        for column, reason in failures:
            found += 1
            if found <= _MAX_PROBLEMS:
                shown = record[column] or "(empty)"
                problems.append(f"{file}: row {line}, column {column}: {shown} {reason}")
        if not failures:
            assert start is not None and kind is not None and pairs is not None
            events.append(
                Event(
                    id=f"ev{len(events) + 1}",
                    start=start,
                    end=end or start,
                    end_given=end is not None,
                    kind=kind,
                    scope=Scope(pairs=pairs),
                    rollout_share=record.get("rollout_share") or None,
                    text=text,
                    name=name,
                )
            )
    if found:
        first = problems[0]
        message = first if found == 1 else f"{file}: {found} cell(s) cannot be read; first: {first}"
        raise InputError(message, problems=problems)
    return tuple(events)


def _one_line(cell: str) -> str:
    """The cell with each run of white space, a line break of any kind among it, as one space, so
    that the ledger, the tables and the verifiers hold the words that the model is shown."""
    return " ".join(cell.split())


def _holds_bar(cell: str) -> bool:
    """Whether the cell would be cut where it is not, when the event is written as one line whose
    parts are joined by ` | `: it holds one, or it begins with `| ` or ends with ` |` and so makes
    one with the joint beside it."""
    return " | " in f" {cell} "


def _day(text: str, column: str, failures: list[tuple[str, str]]) -> date | None:
    """The day a cell holds, or None after noting the failure."""
    try:
        return parse_day(text)
    except PeriodError:
        failures.append((column, _BAD_DATE))
        return None


def _pairs(text: str) -> tuple[tuple[str, str], ...] | None:
    """`all` is no pair; else each `dimension=value` of the `;`-joined text, no dimension twice;
    None for any other text."""
    if text == "all":
        return ()
    pairs: list[tuple[str, str]] = []
    for part in text.split(";"):
        name, equals, value = part.partition("=")
        if not (equals and name and value):
            return None
        pairs.append((name, value))
    if len({name for name, _ in pairs}) < len(pairs):
        return None
    return tuple(pairs)
