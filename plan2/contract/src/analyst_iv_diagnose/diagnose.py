"""The pipeline: read, premise, compute, gates, draft, verify, report."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

from analyst_iv.proposers import Proposer

from analyst_iv_diagnose.computed_table import Computed
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.inputs import Inputs, Role
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.periods import Windows
from analyst_iv_diagnose.premise import PremiseQuotes
from analyst_iv_diagnose.problems import Question
from analyst_iv_diagnose.quality import Check
from analyst_iv_diagnose.readers.breakdown import Breakdown
from analyst_iv_diagnose.repair import Attempt
from analyst_iv_diagnose.report import Diagnosis, Status


@dataclass(frozen=True, kw_only=True)
class DiagnoseRequest:
    """What the command line asked for."""

    paths: Mapping[Role, str | Path]
    current: str | None  # --current and --base give the windows instead of the header keys
    base: str | None
    no_model: bool
    max_repairs: int


@dataclass(frozen=True, kw_only=True)
class DiagnoseResult:
    """The run's outcome; an input error, a bug or a model failure is raised, not returned."""

    status: Status
    diagnosis: Diagnosis
    questions: tuple[Question, ...]


@dataclass(frozen=True, kw_only=True)
class Prepared:
    """The first half of the pipeline: everything up to and including the gates, no model."""

    inputs: Inputs
    header: Header | None  # None when questions stop the run
    windows: Windows | None
    breakdown: Breakdown | None  # None for a retention headline
    checks: tuple[Check, ...]
    computed: Computed | None
    ledger: Ledger
    gates: Gates | None
    questions: tuple[Question, ...]


def prepare(request: DiagnoseRequest, premise: PremiseQuotes | None = None) -> Prepared:
    """Read, compute and gate without a model; the accepted premise quotes are read when given."""
    raise NotImplementedError


def run_diagnosis(
    request: DiagnoseRequest,
    proposer: Proposer | None = None,
    *,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> DiagnoseResult:
    """Run the whole pipeline; no proposer or no_model skips the premise and the draft."""
    raise NotImplementedError
