"""Gaps of the gates check that a mutation run found: what a sentence of another metric or outside
the premise section is told about a premise entry, the smallest p that a product action is told,
and the sentences that the reasons to ask for data are not asked of.

The helpers are those of tests/test_verify_gates.py.
"""

from __future__ import annotations

from fractions import Fraction

import pytest

from analyst_iv_diagnose.parameters import P_MIN_ACT, P_REFERENCE
from tests.rules_harness import fixture, id_of
from tests.test_verify_gates import (
    D1,
    DIRECTION_AGREES,
    HYPOTHESIS,
    METRIC,
    OWN_IOS,
    PRODUCT_ACTION,
    SIZE_AGREES,
    gates_of,
    said,
)


@pytest.mark.parametrize(
    ("section", "cite", "line"),
    [
        pytest.param(
            "premise",
            DIRECTION_AGREES,
            "D18 premise entry of another metric: {cite} "
            f"(the sentence declares {D1}; the headline is {METRIC})",
            id="the-direction-of-the-headline-in-a-sentence-of-another-metric",
        ),
        pytest.param(
            "recommendations",
            SIZE_AGREES,
            "D18 premise entries are cited only in the premise section: {cite}",
            id="outside-the-premise-section-the-metric-is-not-asked",
        ),
    ],
)
def test_a_d1_sentence_that_cites_a_premise_entry_of_the_headline_is_told_its_one_fault(
    section: str, cite: str, line: str
) -> None:
    """The D18 lines of a D1 sentence that cites the brief's size or direction of the headline."""
    found = said([cite], gates=gates_of(), section=section, metric=D1)

    expected = line.format(cite=id_of(fixture("case").ledger, cite))
    assert [text for text in found if text.startswith("D18")] == [expected]


def test_a_product_action_is_told_the_smallest_p_of_the_range() -> None:
    """The D8 line of a product action writes the smallest p to four places."""
    found = said([OWN_IOS], gates=gates_of(p_min=P_MIN_ACT + Fraction(1, 1000)), **PRODUCT_ACTION)

    assert "D8 product action needs p_min <= p_min_act (0.1): p_min is 0.1010" in found


def test_only_a_provide_data_sentence_needs_a_reason_to_ask_for_data() -> None:
    """A hypothesis on a long history with a small smallest p is not refused for it."""
    found = said([OWN_IOS], gates=gates_of(n=19, p_min=P_REFERENCE), **HYPOTHESIS)

    assert found == []
