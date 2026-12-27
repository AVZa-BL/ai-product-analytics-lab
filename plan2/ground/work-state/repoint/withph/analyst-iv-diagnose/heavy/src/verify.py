"""The verifier composed, and the draft step: ask, verify, repair, drop, verify again.

`verify` runs the three rule modules on every sentence and joins what they find, so one sentence
that breaks three rules gets three problems and the model can mend all of them in one round: V1, V3
and V4 (evidence), then V2 and V6 (figures), then V5 and V7 (claims). V8 is not a sentence rule:
the report renders every Referee finding itself and checks its final text (report.py).

`run_draft` asks for the draft through the repair loop, which sends the problems back at most
`max_repairs` times. What still fails after the last attempt is dropped, not repaired and not
softened, and listed with the rules it broke; the sentences that are left keep their ids, because a
reader of the report cites them. The kept report is verified again before it is handed on: the
rules judge each sentence alone, so dropping cannot create a problem, and a problem found anyway
means a bug, not a model fault.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from analyst_iv.proposers import Proposer

from analyst_iv_diagnose.draft import DraftReport, Dropped, build_request, check_sizes, parse_report
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS, Attempt, AttemptLog, run_with_repairs
from analyst_iv_diagnose.verify_claims import check_claims
from analyst_iv_diagnose.verify_evidence import check_evidence
from analyst_iv_diagnose.verify_figures import check_figures


@dataclass(frozen=True, kw_only=True)
class DraftOutcome:
    kept: DraftReport  # sentences that passed every rule of V1 to V7
    dropped: tuple[Dropped, ...]  # what still failed after the repairs, with the rule codes
    log: AttemptLog


def verify(
    report: DraftReport, ledger: Ledger, gates: Gates, arms: tuple[str, ...] = ()
) -> tuple[Problem, ...]:
    """Run the size limits, V1, V3, V4 (evidence), V2, V6 (figures), V5, V7, V9 (claims); one
    Problem per violation. `arms` are the names of the two arms of a per-arm summary."""
    return (
        *check_sizes(report),
        *check_evidence(report, ledger),
        *check_figures(report, ledger, arms),
        *check_claims(report, ledger, gates),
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
    proposer: Proposer,
    *,
    arms: tuple[str, ...] = (),
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> DraftOutcome:
    """Draft through the repair loop, drop what still fails, and check the kept report is clean.
    `arms` are the names of the two arms of a per-arm summary, which its ledger does not hold."""
    result = run_with_repairs(
        build_request(ledger, gates),
        proposer,
        parse=parse_report,
        check=lambda report: verify(report, ledger, gates, arms),
        max_repairs=max_repairs,
        on_attempt=on_attempt,
    )
    kept, dropped = drop_failed(result.parsed, result.problems)
    if left := verify(kept, ledger, gates, arms):
        lines = "; ".join(problem.line() for problem in left)
        raise RuntimeError(f"the kept report still fails its checks, which is a bug: {lines}")
    return DraftOutcome(kept=kept, dropped=dropped, log=result.log)
