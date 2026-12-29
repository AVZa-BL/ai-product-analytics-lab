"""The report: Markdown and JSON from one Diagnosis, with the final-text check and atomic writes.

Adapted from the slice 1 report module: escaping, entry cuts, provenance, the attempts log and
the atomic write are the same; the sections and the keys are this slice's.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

from analyst_iv_diagnose.computed_table import Computed
from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Dropped
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.ledger import InputRecord, Ledger
from analyst_iv_diagnose.parameters import Parameter
from analyst_iv_diagnose.problems import Question
from analyst_iv_diagnose.repair import AttemptLog
from analyst_iv_diagnose.tables import escape_prose as escape_prose  # re-exported

Status = Literal["ok", "trimmed", "needs_answers"]
REPORT_VERSION: Final[int] = 1
OUTPUT_NAMES: Final[tuple[str, str]] = ("diagnosis.md", "diagnosis.json")


@dataclass(frozen=True, kw_only=True)
class Diagnosis:
    """Everything one run produced and the report prints."""

    header: Header | None  # None when a question stopped the run before the header was usable
    records: tuple[InputRecord, ...]
    ledger: Ledger
    computed: Computed | None  # the typed splits: the printed table holds rows beyond the top
    gates: Gates | None
    closed: ClosedSets | None
    kept: DraftReport | None
    dropped: tuple[Dropped, ...]
    questions: tuple[Question, ...]
    logs: tuple[AttemptLog, ...]  # the premise task, then the draft
    parameters: tuple[Parameter, ...]  # the rows the run used: the 14 values, then the six lists
    no_model: bool
    replay_origin: str | None = None  # "hand-written", or None for a live run


def render_markdown(diagnosis: Diagnosis) -> str:
    """The sections in order; a section is written only when it has something to put in it."""
    raise NotImplementedError


def render_json(diagnosis: Diagnosis) -> str:
    """The text of diagnosis.json: fixed key order, indent 2, no NaN, one final newline."""
    raise NotImplementedError


def missing_blockers(text: str, must_hold: tuple[str, ...]) -> tuple[str, ...]:
    """The printed lines (blockers, notices, gate lines) that the final text does not hold."""
    raise NotImplementedError


def write_outputs(
    diagnosis: Diagnosis, out_dir: str | Path, *, force: bool = False
) -> tuple[str, ...]:
    """Write both files under temporary names, then rename; returns OUTPUT_NAMES.

    Raises FileExistsError when the folder already holds results and force is false.
    """
    raise NotImplementedError
