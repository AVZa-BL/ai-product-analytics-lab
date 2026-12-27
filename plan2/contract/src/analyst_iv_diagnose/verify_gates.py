"""Check 5: the gates as the model must keep them: the actions it may name, the premise state.

The printed blocker lines and the notice beside a free-text action are tested on the final text
by report.missing_blockers, not here.
"""

from __future__ import annotations

from analyst_iv_diagnose.draft import DraftReport
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem


def check_gates(report: DraftReport, ledger: Ledger, gates: Gates) -> tuple[Problem, ...]:
    """Actions allowed by the gates, a monitor only when within, the premise agreement."""
    raise NotImplementedError
