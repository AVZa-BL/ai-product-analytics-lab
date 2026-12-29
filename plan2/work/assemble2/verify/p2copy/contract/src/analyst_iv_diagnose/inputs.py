"""The door: every file is checked and read before any model call; all or nothing.

The CSV roles arrive as tables; the typed reading of the header and the tables is the pipeline's.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

from analyst_iv_diagnose.ledger import Fact, InputRecord, Ledger
from analyst_iv_diagnose.readers.table import Table

Role = Literal["header", "brief", "breakdown", "retention", "changelog", "players"]
ROLES: Final[tuple[Role, ...]] = (
    "header",
    "brief",
    "breakdown",
    "retention",
    "changelog",
    "players",
)
# The reader of each role's file: the table the door applies, one entry per command-line flag.
READER_OF: Final[Mapping[Role, str]] = {
    "header": "text",
    "brief": "text|docx",
    "breakdown": "csv",
    "retention": "csv",
    "changelog": "csv",
    "players": "csv",
}


@dataclass(frozen=True, kw_only=True)
class Inputs:
    """Everything the door read."""

    records: tuple[InputRecord, ...]  # one per file, in ROLES order
    facts: tuple[Fact, ...]  # parsed: the brief's paragraphs and a Word table's cells
    ledger: Ledger  # build_ledger(facts): E1..Ek are the parsed entries
    tables: Mapping[Role, Table]  # the CSV roles
    texts: Mapping[Role, str]  # the decoded text of the header and of the brief, when given
    notes: tuple[str, ...]  # what was not read, in words (a picture of a Word brief)


def read_inputs(paths: Mapping[Role, str | Path]) -> Inputs:
    """Validate every path, read every file; raises analyst_iv.errors.InputError (exit 2)."""
    raise NotImplementedError
