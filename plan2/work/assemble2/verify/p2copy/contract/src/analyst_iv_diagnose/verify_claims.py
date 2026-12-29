"""Check 4: the words of a sentence.

The engine reads a sentence as a person reads it: look-alike letters and hidden characters are
folded, registered phrases are removed, then the word classes are searched. The word forms are
data; the classes are named here.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final

from analyst_iv_diagnose.draft import ClosedSets, DraftReport
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem


@dataclass(frozen=True, kw_only=True)
class WordClass:
    """One class of words and the rules it serves."""

    rules: tuple[str, ...]  # the rule ids that refuse its words
    forms: tuple[str, ...]  # the word forms, as data; filled from the contract's lists


def _empty(*rules: str) -> WordClass:
    return WordClass(rules=rules, forms=())


# The 17 classes, in the order of the contract. Their forms are filled where each task adds them.
WORD_CLASSES: Final[Mapping[str, WordClass]] = {
    "causal": _empty("D14"),
    "confidence": _empty("D14"),
    "quantifier": _empty("D6"),
    "counterfactual": _empty("D6"),
    "equivalence": _empty("D6"),
    "noise": _empty("D8"),
    "range_phrases": _empty("D8"),
    "time": _empty("D6"),
    "forecast": _empty("D6"),
    "verdict": _empty("D14", "D15"),
    "direction": _empty("D6"),
    "share_coincidence": _empty("D9", "D13"),
    "singling_out": _empty("D13"),
    "closed_world": _empty("D12"),
    "mix_and_rate": _empty("D10"),
    "retention_lifecycle": _empty("D19"),
    "premise_agreement": _empty("D18"),
}


def check_claims(
    report: DraftReport, ledger: Ledger, closed: ClosedSets, gates: Gates
) -> tuple[Problem, ...]:
    """Search each sentence for the word classes that apply to its kind, section and cites."""
    raise NotImplementedError
