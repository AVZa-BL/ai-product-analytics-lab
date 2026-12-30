# Origin: slice 1's problems.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/problems.py`, lines 6588 to 6646 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: Problem, Question, QuestionKind.
# Left out here: Registered (no module of slice 2 reads it).
"""The records that say what is wrong with a model answer and what must be asked.

Plain data, built by the checkers and read by the repair loop and the report. A `Problem` is
something the model can be told and may fix; a `Question` is something only the analyst can
answer, and nothing is guessed in its place. Both write themselves as one line: what a sender
wrote can sit inside their text (a cell, a quote, a model's note), and a line break in it would
otherwise make a line of its own in the block of problems that goes back to the model.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from analyst_iv_diagnose.ledger import one_line


@dataclass(frozen=True, kw_only=True)
class Problem:
    """One thing wrong with an answer: a rule code, where, and why."""

    code: str  # "V1".."V7", "V9", "SCHEMA", "MAP", "SPEC", "DATA", "IMAGE", "COUNTS"
    where: str  # a sentence id ("S3"), a spec path ("design.alpha"), or "answer"
    message: str
    repairable: bool = True  # False: asking the model again cannot fix it

    def line(self) -> str:
        """Return the feedback line "[V2] S3: message"."""
        return one_line(f"[{self.code}] {self.where}: {self.message}")


QuestionKind = Literal[
    "missing", "ambiguous", "omitted", "image_only", "inferred", "data", "unresolved"
]


@dataclass(frozen=True, kw_only=True)
class Question:
    """Something the analyst must answer before a readout can be written. Nothing is guessed."""

    kind: QuestionKind
    path: str  # spec path, "data.<table>.<column>", "data.exported_at_utc" or "counts[.<part>]"
    text: str  # what is missing and what to ask (for data: what to ask the data owner)

    def line(self) -> str:
        """Return the question as one line "path: text"."""
        return one_line(f"{self.path}: {self.text}")
