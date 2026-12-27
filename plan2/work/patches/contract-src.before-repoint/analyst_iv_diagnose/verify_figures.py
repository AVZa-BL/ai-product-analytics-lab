"""Check 2: the figures and quotations of a sentence agree with the entries it cites."""

from __future__ import annotations

from analyst_iv.ledger import Ledger
from analyst_iv.problems import Problem

from analyst_iv_diagnose.draft import ClosedSets, DraftReport


def check_figures(report: DraftReport, ledger: Ledger, closed: ClosedSets) -> tuple[Problem, ...]:
    """Every figure is a cited entry's; names and period tokens are masked; hedges are refused."""
    raise NotImplementedError
