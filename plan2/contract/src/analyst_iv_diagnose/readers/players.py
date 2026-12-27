"""The players file: `player_id,date,first_seen`, one row per player and active day."""

from __future__ import annotations

from datetime import date

from analyst_iv_diagnose.readers.table import Table

# One entry per active day: the set of players active that day.
Players = dict[date, frozenset[str]]


def read_players(table: Table) -> tuple[Players, dict[str, date]]:
    """Read the active set per day and each player's first_seen; raises InputError."""
    raise NotImplementedError
