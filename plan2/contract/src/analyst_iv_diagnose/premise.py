"""The premise task: request, schema, quote check, premise entries.

The only model call before the draft; none without a brief. The model returns quotations, never
judgements: code finds each verbatim and reads them against the computed entries.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Final

from analyst_iv.proposers import Proposer, Request

from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.quotes import TEXT_SCHEMA
from analyst_iv_diagnose.repair import Attempt, AttemptLog

PREMISE_FIELDS: Final[tuple[str, ...]] = (
    "size_quote",
    "direction_quote",
    "segment_quote",
    "cause_quote",
    "other_metric_quote",
)
# What quotes.object_schema gives for these fields, written out so the stub imports.
PREMISE_SCHEMA: Final[dict[str, Any]] = {
    "type": "object",
    "properties": dict.fromkeys(PREMISE_FIELDS, TEXT_SCHEMA),
    "required": list(PREMISE_FIELDS),
    "additionalProperties": False,
}


@dataclass(frozen=True, kw_only=True)
class PremiseQuotes:
    """The accepted quotations; a quote not found verbatim in one brief paragraph becomes ''."""

    size: str
    direction: str
    segment: str
    cause: str
    other_metric: str
    paragraph_of: dict[str, int]  # field -> the number of the brief paragraph that holds it


@dataclass(frozen=True, kw_only=True)
class Premise:
    """One entry set of the `premise` family."""

    size_brief: str  # words
    size_agrees: str  # "yes: ...", "no: ..." or "not_stated"
    direction_agrees: str
    cause_text: str
    cause_event: str  # an event id or "none"
    other_metric_text: str
    other_metric_agrees: str  # "yes: ...", "no: ..." or "not_computable"
    segment: str | None  # the one dimension value named as a whole word; None when none or several


def premise_request(brief: Ledger, *, metric: str) -> Request:
    """The request for the model's task `map`: the fenced brief paragraphs and the schema."""
    raise NotImplementedError


def accept_quotes(answer: str, brief: tuple[Entry, ...]) -> PremiseQuotes:
    """Keep each quote found verbatim in one brief paragraph; raises repair.AnswerError."""
    raise NotImplementedError


def read_premise(
    quotes: PremiseQuotes,
    *,
    metric: str,
    change_pct: str,
    change: str,
    segments: tuple[str, ...],
    events: tuple[tuple[str, str], ...],
    retention_metric: str | None,
    retention_change_pp: float | None,
) -> Premise:
    """Read the quotations against the computed headline, segments, events and retention."""
    raise NotImplementedError


def run_premise(
    brief: Ledger,
    proposer: Proposer,
    *,
    metric: str,
    max_repairs: int,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> tuple[PremiseQuotes, AttemptLog]:
    """Call the model once (with repairs) and return the accepted quotes and the attempts."""
    raise NotImplementedError
