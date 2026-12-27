"""Check 3: binding. The typed fields, the kinds and the cited locations agree with each other."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Final

from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Kind
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem

# The typed fields each kind may fill; every other restricted field must be `none`.
KIND_RULES: Final[Mapping[Kind, tuple[str, ...]]] = {
    "describes": (
        "check",
        "action",
    ),  # check only `split_by <dimension>`; action in recommendations
    "accounts": (),
    "coincides": (),
    "hypothesis": ("cause_kind", "predicts", "check", "expect", "action"),
    "acts": ("cause_kind", "action"),  # action product_action only
}


def check_binding(report: DraftReport, ledger: Ledger, closed: ClosedSets) -> tuple[Problem, ...]:
    """Kinds, fields, cited locations and event frames; every cited location is parsed."""
    raise NotImplementedError
