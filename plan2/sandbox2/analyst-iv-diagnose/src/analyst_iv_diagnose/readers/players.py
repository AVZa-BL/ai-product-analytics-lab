"""The players file: `player_id,date,first_seen`, one row per player and active day."""

from __future__ import annotations

from datetime import date
from typing import Final

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.periods import PeriodError, parse_day
from analyst_iv_diagnose.readers.table import Table

# One entry per active day: the set of players active that day.
Players = dict[date, frozenset[str]]

_MAX_PROBLEMS = 20  # a refusal keeps this many individual problems (InputError.problems)
_COLUMNS: Final = ("player_id", "date", "first_seen")
_BAD_DATE = "is not an ISO date (2026-11-23)"


def read_players(table: Table) -> tuple[Players, dict[str, date]]:
    """Read the active set per day and each player's first_seen; raises InputError for a missing
    or another column, an empty player_id, a date that is not ISO, a player twice on one date, or
    a player with two first_seen dates."""
    file, columns = table.file, table.header
    for name in _COLUMNS:
        if name not in columns:
            raise InputError(f"{file}: has no column named {name}")
    for name in columns:
        if name not in _COLUMNS:
            raise InputError(f"{file}: {name} is not one of {', '.join(_COLUMNS)}")
    id_at, date_at, seen_at = (columns.index(name) for name in _COLUMNS)
    days: dict[str, date | None] = {}  # the file repeats a few dates over and over: parse each once

    def day(text: str) -> date | None:
        if text not in days:
            try:
                days[text] = parse_day(text)
            except PeriodError:
                days[text] = None
        return days[text]

    active: dict[date, set[str]] = {}
    first_seen: dict[str, date] = {}
    problems: list[str] = []
    found = 0

    def note(line: int, column: str, shown: str, reason: str) -> None:
        nonlocal found
        found += 1
        if found <= _MAX_PROBLEMS:
            problems.append(f"{file}: row {line}, column {column}: {shown or '(empty)'} {reason}")

    for line, cells in enumerate(table.rows, start=2):
        player = cells[id_at]
        when, seen = day(cells[date_at]), day(cells[seen_at])
        if not player:
            note(line, "player_id", player, "is not a player id; a row names a player")
        if when is None:
            note(line, "date", cells[date_at], _BAD_DATE)
        if seen is None:
            note(line, "first_seen", cells[seen_at], _BAD_DATE)
        if not player or when is None or seen is None:
            continue
        known = first_seen.setdefault(player, seen)
        ids = active.setdefault(when, set())
        if known != seen:
            reason = f"is not {known.isoformat()}, the first_seen of {player} in an earlier row"
            note(line, "first_seen", cells[seen_at], reason)
        elif player in ids:
            note(line, "player_id", player, "is listed twice on the same date")
        ids.add(player)
    if found:
        first = problems[0]
        message = first if found == 1 else f"{file}: {found} cell(s) cannot be read; first: {first}"
        raise InputError(message, problems=problems)
    return {when: frozenset(ids) for when, ids in active.items()}, first_seen
