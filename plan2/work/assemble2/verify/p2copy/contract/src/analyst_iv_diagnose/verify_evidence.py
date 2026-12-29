"""Check 1: every cite is a real entry and what a section may cite (rule D1)."""

from __future__ import annotations

from analyst_iv_diagnose.draft import DraftReport
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem


def check_evidence(report: DraftReport, ledger: Ledger) -> tuple[Problem, ...]:
    """Cites exist once each, at most 16, unwithheld, fit the section; text caps; conclusions."""
    raise NotImplementedError
