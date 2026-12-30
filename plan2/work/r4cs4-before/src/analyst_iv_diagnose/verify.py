# Origin: slice 1's verify.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/verify.py`, lines 31905 to 31991 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: drop_failed.
# Adapted here: DraftOutcome, verify, run_draft.
"""The verifier composed, and the draft step: ask, verify, repair, drop, verify again.

`verify` runs the size limits and the six checks on every sentence and joins what they find, so
one sentence that breaks several rules gets all their problems and the model can mend them in one
round. The order is the contract's: sizes, evidence, figures, binding, claims, gates, reasons.

`run_draft` asks for the draft through the repair loop, which sends the problems back at most
`max_repairs` times. What still fails after the last attempt is dropped, not repaired and not
softened, and listed with the rules it broke; the sentences that are left keep their ids, because a
reader of the report cites them. The kept report is then looked at again, because the rules do not
all judge a sentence alone: a conclusion may cite only what the body cites, and a product action
rests on an investigation of the kept set (its condition 7), which fails when the sentence it
rested on is gone. What fails then is dropped too, until nothing does. A problem that no sentence
can be dropped for means a bug, not a model fault.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from analyst_iv.proposers import Proposer

from analyst_iv_diagnose.draft import (
    ClosedSets,
    DraftReport,
    Dropped,
    build_request,
    check_sizes,
    parse_report,
)
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS, Attempt, AttemptLog, run_with_repairs
from analyst_iv_diagnose.verify_binding import check_binding
from analyst_iv_diagnose.verify_claims import check_claims
from analyst_iv_diagnose.verify_evidence import check_evidence
from analyst_iv_diagnose.verify_figures import check_figures
from analyst_iv_diagnose.verify_gates import check_gates
from analyst_iv_diagnose.verify_reasons import check_reasons


@dataclass(frozen=True, kw_only=True)
class DraftOutcome:
    kept: DraftReport  # sentences that passed every check, and every condition on the kept set
    dropped: tuple[Dropped, ...]  # what still failed after the repairs, with the rule codes
    log: AttemptLog


def verify(
    report: DraftReport, ledger: Ledger, gates: Gates, closed: ClosedSets
) -> tuple[Problem, ...]:
    """Run the size limits, then evidence, figures, binding, claims, gates and reasons; one
    Problem per violation."""
    return (
        *check_sizes(report),
        *check_evidence(report, ledger),
        *check_figures(report, ledger, closed),
        *check_binding(report, ledger, closed),
        *check_claims(report, ledger, closed, gates),
        *check_gates(report, ledger, gates),
        *check_reasons(report, ledger, closed, gates),
    )


def drop_failed(
    report: DraftReport, problems: tuple[Problem, ...]
) -> tuple[DraftReport, tuple[Dropped, ...]]:
    """Remove every sentence that has a problem; return what is left and what was dropped."""
    dropped = tuple(
        Dropped(sentence=sentence, problems=found)
        for sentence in report.sentences
        if (found := tuple(problem for problem in problems if problem.where == sentence.id))
    )
    return report.without({item.sentence.id for item in dropped}), dropped


def run_draft(
    ledger: Ledger,
    gates: Gates,
    closed: ClosedSets,
    proposer: Proposer,
    *,
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> DraftOutcome:
    """Draft through the repair loop, then drop what still fails and what that leaves unmet, round
    after round, until the kept set is clean. `closed` is what the parser reads the answer
    against."""
    result = run_with_repairs(
        build_request(ledger, gates, closed),
        proposer,
        parse=lambda text: parse_report(text, closed),
        check=lambda report: verify(report, ledger, gates, closed),
        max_repairs=max_repairs,
        on_attempt=on_attempt,
    )
    kept, dropped = result.parsed, ()
    while left := verify(kept, ledger, gates, closed):
        kept, more = drop_failed(kept, left)
        if not more:
            lines = "; ".join(problem.line() for problem in left)
            raise RuntimeError(f"the kept report still fails its checks, which is a bug: {lines}")
        dropped += more
    return DraftOutcome(kept=kept, dropped=dropped, log=result.log)
