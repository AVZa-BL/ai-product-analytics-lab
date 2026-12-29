"""The run header: closed keys, each once; a missing needed key is a Question (exit 5)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from typing import Final, Literal

from analyst_iv_diagnose.ledger import Fact
from analyst_iv_diagnose.periods import Basis, DateRange
from analyst_iv_diagnose.problems import Question

Aggregation = Literal["sum", "mean", "as_given"]
HeadlineKind = Literal["additive", "ratio", "funnel", "retention"]

HEADER_KEYS: Final[tuple[str, ...]] = (
    "metric",
    "headline",
    "definition",
    "current",
    "base",
    "basis",
    "aggregation",
    "as_of",
    "data_through",
    "time_zone",
    "funnel_steps",
    "retention.metric",
    "retention.kind",
    "retention.return_event",
    "retention.anchor_event",
    "retention.denominator",
    "retention.window_model",
    "retention.lag_days",
    "retention.ages",
    "players.active",
    "players.first_seen",
)


@dataclass(frozen=True, kw_only=True)
class RetentionSpec:
    """The `retention.*` keys: what a retained player is."""

    metric: str
    kind: str  # "on" | "on_or_after" | "bracket a-b"
    return_event: str
    anchor_event: str
    denominator: Literal["all_installs", "opened", "first_event"]
    window_model: Literal["calendar", "24h"]
    lag_days: int  # 0 when the key is absent
    ages: tuple[int, ...]  # (1, 7, 30) when the key is absent; the first is the headline age


@dataclass(frozen=True, kw_only=True)
class PlayersSpec:
    """The `players.*` keys: what active and first_seen mean."""

    active: str
    first_seen: str


@dataclass(frozen=True, kw_only=True)
class Header:
    """Everything the run must know before it reads a table."""

    metric: str
    headline: Literal["breakdown", "retention"]
    definition: str
    current: DateRange
    base: DateRange
    basis: Basis
    aggregation: Aggregation | None  # needed for an additive breakdown
    as_of: date
    data_through: str | None  # ISO timestamp text in `time_zone`
    time_zone: str  # a label: nothing is converted
    funnel_steps: tuple[str, ...]
    retention: RetentionSpec | None  # None without any `retention.*` key
    players: PlayersSpec | None  # None without any `players.*` key
    source: str  # where it came from, printed in the Mapping block


@dataclass(frozen=True, kw_only=True)
class HeaderRead:
    """What reading the header text gave: a header, or the questions that stop the run."""

    header: Header | None  # None when any question remains
    questions: tuple[Question, ...]  # one per gap, kind "missing" or "ambiguous"
    facts: tuple[Fact, ...]  # one parsed fact per header line, located by the file's own line


def read_header(text: str, *, source: str, flags: Mapping[str, str]) -> HeaderRead:
    """Read `key: value` lines; flags holds `current` and `base`; InputError for a refusal."""
    raise NotImplementedError


def leading_header(brief_text: str) -> tuple[str, str]:
    """Split a Markdown or text brief into its leading `key: value` lines and the rest."""
    raise NotImplementedError
