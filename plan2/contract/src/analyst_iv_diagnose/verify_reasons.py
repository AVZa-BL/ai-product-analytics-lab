"""Check 6: typed hypotheses and the two forms of a product action; conditions 5 and 7 are read
on the kept set."""

from __future__ import annotations

from typing import Final

from analyst_iv_diagnose.draft import ClosedSets, DraftReport
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem

# The words that open the clause naming what a free-text action is for.
ACT_MARKERS: Final[tuple[str, ...]] = (
    "that",
    "which",
    "whose",
    "who",
    "whom",
    "so that",
    "in order to",
    "make",
    "makes",
    "made",
    "making",
    "the problem",
    "the issue",
    "the culprit",
    "behind",
    "to undo",
    "to stop",
    "to restore",
    "to reverse",
    "to fix",
    "to prevent",
    "to recover",
    "to raise",
    "to improve",
    "to end",
    "to halt",
    "to avoid",
    "to protect",
    "to reclaim",
    "to bring back",
    "to get back",
    "to win back",
)


def check_reasons(
    report: DraftReport, ledger: Ledger, closed: ClosedSets, gates: Gates
) -> tuple[Problem, ...]:
    """Hypothesis shape, cause kind and check consistency, the seven conditions of an action."""
    raise NotImplementedError


def conditions_on_kept_set(report: DraftReport, gates: Gates) -> tuple[Problem, ...]:
    """Conditions 5 and 7 on the kept sentences: a dropped investigate no longer discharges."""
    raise NotImplementedError
