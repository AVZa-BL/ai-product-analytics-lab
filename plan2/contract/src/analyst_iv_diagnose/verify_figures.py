"""Check 2: the figures and quotations of a sentence agree with the entries it cites."""

from __future__ import annotations

from analyst_iv_diagnose.draft import ClosedSets, DraftReport
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem


def check_figures(report: DraftReport, ledger: Ledger, closed: ClosedSets) -> tuple[Problem, ...]:
    """Every figure is a cited entry's; names and period tokens are masked; hedges are refused."""
    raise NotImplementedError
