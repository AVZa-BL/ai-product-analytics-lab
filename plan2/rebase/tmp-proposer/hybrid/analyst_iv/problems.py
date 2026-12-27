"""The records that say what is wrong with a model answer, what must be asked, and what was
registered.

Plain data, built by the checkers and read by the repair loop and the report. A `Problem` is
something the model can be told and may fix; a `Question` is something only the analyst can
answer, and nothing is guessed in its place. Both write themselves as one line: what a sender
wrote can sit inside their text (a cell, a quote, a model's note), and a line break in it would
otherwise make a line of its own in the block of problems that goes back to the model.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from analyst_iv.ledger import one_line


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


@dataclass(frozen=True, kw_only=True)
class Registered:
    """A value the mapping registered in the spec, with the words it came from."""

    path: str  # "arms[0].allocation"
    value: str  # the value as registered, e.g. "1/3" or "0.5"
    kind: Literal["document", "inferred"]
    cites: tuple[str, ...]  # ledger ids; empty only for "inferred"
    quote: str  # the snippet of a cited entry that writes the value; "" for "inferred"
