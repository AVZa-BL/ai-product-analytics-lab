"""Strict rows of a CSV: the typed table every CSV role arrives as."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class Table:
    """Every row of a CSV file, cleaned, in file order."""

    file: str
    header: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


def read_table(name: str, data: bytes) -> Table:
    """Read a CSV file's bytes; raises InputError naming the file and the fix."""
    raise NotImplementedError
