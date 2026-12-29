"""The typed sentence of fourteen fields, per-section caps, the closed sets and the draft prompt.

Adapted from the slice 1 draft module; the names other code reads (DraftReport, Dropped,
MAX_PROBLEM_LINES, Sentence, first_lines, more_lines) keep their meaning.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Final, Literal

from analyst_iv.proposers import Request

from analyst_iv_diagnose.gates import Action, Gates
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.hypotheses import CauseKind, Predicts
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.parameters import Section
from analyst_iv_diagnose.problems import Problem

SECTIONS: Final[tuple[Section, ...]] = (
    "premise",
    "what_moved",
    "range",
    "where",
    "coincides",
    "reasons",
    "conclusions",
    "recommendations",
)
Kind = Literal["describes", "accounts", "coincides", "hypothesis", "acts"]
KINDS: Final[tuple[Kind, ...]] = ("describes", "accounts", "coincides", "hypothesis", "acts")
MAX_PROBLEM_LINES: Final[int] = 20  # the lines one rule may give for one sentence


@dataclass(frozen=True, kw_only=True)
class SectionRule:
    """What a section holds: the kinds it allows and the families its sentences may cite."""

    kinds: tuple[Kind, ...]
    may_cite: tuple[str, ...] | None  # family names; None is any computed family


SECTION_RULES: Final[Mapping[Section, SectionRule]] = {
    "premise": SectionRule(
        kinds=("describes",),
        may_cite=("premise", "movement", "split", "event", "retention", "parsed"),
    ),
    "what_moved": SectionRule(
        kinds=("describes",), may_cite=("movement", "window", "check", "retention")
    ),
    "range": SectionRule(
        kinds=("describes",),
        may_cite=("range", "looks", "check", "movement", "window", "parameters", "retention"),
    ),
    "where": SectionRule(
        kinds=("describes", "accounts"),
        may_cite=(
            "split",
            "funnel",
            "retention",
            "installs",
            "lifecycle",
            "movement",
            "window",
            "looks",
            "check",
        ),
    ),
    "coincides": SectionRule(
        kinds=("coincides", "describes"),
        may_cite=(
            "event",
            "relation",
            "candidates",
            "coverage",
            "range",
            "movement",
            "window",
            "contrast",
            "retention",
            "installs",
            "parameters",
        ),
    ),
    "reasons": SectionRule(kinds=("hypothesis",), may_cite=None),
    "conclusions": SectionRule(kinds=("describes", "accounts", "coincides"), may_cite=None),
    "recommendations": SectionRule(kinds=("describes", "hypothesis", "acts"), may_cite=None),
}


@dataclass(frozen=True, kw_only=True)
class Expect:
    """What a run_check expects to see; `none` marks an unused field."""

    metric: str
    segment: str
    relation: Literal["inside_range", "outside_range", "none"]
    within_days: Literal["7", "14", "28", "none"]
    share_percent: Literal["5", "10", "20", "none"]
    duration_weeks: Literal["1", "2", "4", "none"]


@dataclass(frozen=True, kw_only=True)
class Sentence:
    """One typed sentence; the parser maps a field's `none` to None."""

    id: str  # "S1".. assigned by the parser, never by the model
    section: Section
    text: str
    cites: tuple[str, ...]
    kind: Kind
    metric: str | None
    windows: Literal["W1", "W0"] | None
    segment: str | None
    event: str | None
    age: int | None
    cause_kind: CauseKind | None
    predicts: Predicts | None
    check: str | None  # a hypothesis's check, or the `split_by <dimension>` of an investigation
    expect: Expect | None  # a run_check only
    action: Action | None  # recommendations only


@dataclass(frozen=True, kw_only=True)
class DraftReport:
    """The parsed draft: sentences in the order the model wrote them."""

    sentences: tuple[Sentence, ...]

    def in_section(self, section: Section) -> tuple[Sentence, ...]:
        """The sentences of one section, in order."""
        raise NotImplementedError

    def without(self, ids: Collection[str]) -> DraftReport:
        """A report without the sentences with these ids."""
        raise NotImplementedError


@dataclass(frozen=True, kw_only=True)
class Dropped:
    """A sentence that stayed wrong after the last repair, with its problems."""

    sentence: Sentence
    problems: tuple[Problem, ...]


@dataclass(frozen=True, kw_only=True)
class ClosedSets:
    """The values a draft may use, built per run and printed in the Mapping block."""

    sections: tuple[Section, ...]  # without `premise` when there is no brief
    metrics: tuple[str, ...]
    segments: tuple[str, ...]  # `all`, the top segments, `(other)`, log scopes, top crossed cells
    events: tuple[str, ...]  # ev1..
    offered_events: tuple[str, ...]  # the events whose gate.state is open
    ages: tuple[int, ...]
    dimensions: tuple[str, ...]  # for `split_by <dimension>`
    read_sources: tuple[str, ...]
    audit_sources: tuple[str, ...]
    actions: tuple[Action, ...]  # the actions the gates allow this run


def closed_sets(ledger: Ledger, header: Header, gates: Gates, *, has_brief: bool) -> ClosedSets:
    """Build the closed sets of a run from the ledger, the header and the gates."""
    raise NotImplementedError


def draft_schema(closed: ClosedSets) -> dict[str, Any]:
    """The JSON schema of the draft: 14 required properties, one enum per closed set."""
    raise NotImplementedError


def parse_report(text: str, closed: ClosedSets) -> DraftReport:
    """Parse the model's JSON; raises repair.AnswerError listing every violation found."""
    raise NotImplementedError


def check_sizes(report: DraftReport) -> tuple[Problem, ...]:
    """Sentences beyond the cap of their section, as SCHEMA problems; the other caps are D1."""
    raise NotImplementedError


def first_lines(lines: Sequence[str]) -> list[str]:
    """The first MAX_PROBLEM_LINES lines of a rule for a sentence, then a line counting the rest."""
    raise NotImplementedError


def more_lines(count: int) -> str:
    """The last line of a rule that had more to say than MAX_PROBLEM_LINES lines."""
    raise NotImplementedError


def build_request(ledger: Ledger, gates: Gates, closed: ClosedSets) -> Request:
    """The request for the model's task `draft`: prompt, fenced ledger, gates, sets, schema."""
    raise NotImplementedError
