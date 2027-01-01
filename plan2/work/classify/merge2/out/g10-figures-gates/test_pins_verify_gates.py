"""Behaviour of check_gates that the rest of the suite left unpinned: what a D1 sentence is told
when it cites a premise entry of the headline, the smallest p that a product action is told, and
which sentences are asked for a reason to ask for data. The helpers are those of test_verify_gates.
"""

from __future__ import annotations

from fractions import Fraction

import pytest

from analyst_iv_diagnose.parameters import P_MIN_ACT, P_REFERENCE
from tests.test_verify_gates import (
    D1,
    DIRECTION_AGREES,
    HYPOTHESIS,
    OWN_IOS,
    PRODUCT_ACTION,
    SIZE_AGREES,
    gates_of,
    said,
)


@pytest.mark.parametrize(
    ("section", "cite", "fragment"),
    [
        pytest.param(
            "premise",
            DIRECTION_AGREES,
            f"declares {D1}",
            id="the-direction-of-the-headline-in-a-sentence-of-another-metric",
        ),
        pytest.param(
            "recommendations",
            SIZE_AGREES,
            "only in the premise section",
            id="outside-the-premise-section-the-metric-is-not-asked",
        ),
    ],
)
def test_a_d1_sentence_that_cites_a_premise_entry_of_the_headline_is_told_its_one_fault(
    section: str, cite: str, fragment: str
) -> None:
    found = said([cite], gates=gates_of(), section=section, metric=D1)

    told = [line for line in found if line.startswith("D18")]
    assert len(told) == 1
    assert fragment in told[0]


def test_a_product_action_is_told_the_smallest_p_of_the_range() -> None:
    found = said([OWN_IOS], gates=gates_of(p_min=P_MIN_ACT + Fraction(1, 1000)), **PRODUCT_ACTION)

    told = [line for line in found if line.startswith("D8 product action")]
    assert len(told) == 1
    assert "p_min is 0.1010" in told[0]


def test_only_a_provide_data_sentence_needs_a_reason_to_ask_for_data() -> None:
    """A hypothesis on a long history with a small smallest p is not refused for it."""
    found = said([OWN_IOS], gates=gates_of(n=19, p_min=P_REFERENCE), **HYPOTHESIS)

    assert found == []
