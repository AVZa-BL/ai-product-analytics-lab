"""The edges of the direction rule (D6) of the words check that tests/test_claims_b.py leaves open:
zero and small figures, a figure that two entries hold with both signs, a figure no entry holds, a
`from` that no `to` follows, figures of equal size in `from A to B`, and a small change entry."""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.ledger import Ledger
from tests.rules_harness import fixture
from tests.test_claims_b import OWN_ANDROID, SHARE_IOS
from tests.test_verify_claims import OWN_IOS, put, refused, said

SHARE = "iOS {}; its share of the base total is 28.8%."


def edited(*edits: tuple[str, str, float]) -> Ledger:
    """The ledger of the case with these (location, text, value) entries rewritten."""
    ledger = fixture("case").ledger
    for location, text, value in edits:
        ledger = put(ledger, location, text, value)
    return ledger


@pytest.mark.parametrize(
    ("text", "cites", "edits", "is_refused"),
    [
        pytest.param("iOS declined 0%.", (OWN_IOS,), ((OWN_IOS, "0.00", 0.0),), False, id="0-fall"),
        pytest.param(
            "iOS declined 12.07%.",
            (OWN_IOS, OWN_ANDROID),
            ((OWN_ANDROID, "12.07", 12.07),),
            False,
            id="figure-held-with-both-signs",
        ),
        pytest.param("iOS declined 99.99%.", (OWN_IOS,), (), False, id="figure-no-entry-holds"),
        pytest.param("iOS rose +0%.", (OWN_IOS,), (), False, id="plus-zero-is-a-rise"),
        pytest.param("iOS fell +0%.", (OWN_IOS,), (), True, id="plus-zero-is-no-fall"),
        pytest.param("iOS fell from 5.0% and 12.07%.", (OWN_IOS,), (), False, id="from-no-to"),
        pytest.param("iOS fell from 12.07%.", (OWN_IOS,), (), False, id="from-one-figure"),
        pytest.param("iOS fell from 12.07% to 12.07%.", (OWN_IOS,), (), True, id="from-A-to-A"),
        pytest.param(
            SHARE.format("rose"),
            (OWN_IOS, SHARE_IOS),
            ((OWN_IOS, "0.50", 0.5),),
            False,
            id="change-of-half-a-point-is-a-rise",
        ),
        pytest.param(
            SHARE.format("fell"),
            (OWN_IOS, SHARE_IOS),
            ((OWN_IOS, "-0.50", -0.5),),
            False,
            id="change-of-minus-half-a-point-is-a-fall",
        ),
    ],
)
def test_a_direction_word_is_read_at_the_edges_of_its_figure_order_and_change(
    text: str, cites: tuple[str, ...], edits: tuple[tuple[str, str, float], ...], is_refused: bool
) -> None:
    """D6 at zero, at a figure held with both signs, at a lone `from` and at small changes."""
    found = said(text, cites, ledger=edited(*edits))

    assert refused(found, "D6 direction") is is_refused
