"""Compose the six checks in order, drop what stays wrong, and run the draft with repairs."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from analyst_iv.proposers import Proposer

from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Dropped
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS, Attempt, AttemptLog


@dataclass(frozen=True, kw_only=True)
class DraftOutcome:
    """What the draft step produced."""

    kept: DraftReport
    dropped: tuple[Dropped, ...]
    log: AttemptLog


def verify(
    report: DraftReport, ledger: Ledger, gates: Gates, closed: ClosedSets
) -> tuple[Problem, ...]:
    """Sizes, then evidence, figures, binding, claims, gates and reasons, in that order."""
    raise NotImplementedError


def drop_failed(
    report: DraftReport, problems: tuple[Problem, ...]
) -> tuple[DraftReport, tuple[Dropped, ...]]:
    """Drop each sentence with a problem; repeat until the kept set is stable."""
    raise NotImplementedError


def run_draft(
    ledger: Ledger,
    gates: Gates,
    closed: ClosedSets,
    proposer: Proposer,
    *,
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> DraftOutcome:
    """Ask the model for the draft (task `draft`), repair it up to max_repairs times."""
    raise NotImplementedError
