"""The boundary of the direction rule (D6): a figure that touches its direction word."""

from __future__ import annotations

import pytest

from tests.test_verify_claims import OWN_IOS, refused, said


@pytest.mark.parametrize(
    ("text", "is_refused"),
    [
        ("iOS was -8%up.", True),  # the figure before the word ends where the word starts
        ("iOS rose$8.", False),  # the figure after the word starts where the word ends
    ],
    ids=["figure-touches-word-before", "figure-touches-word-after"],
)
def test_a_figure_that_touches_its_direction_word_is_read_beside_it(
    text: str, is_refused: bool
) -> None:
    """Without a space the figure is still the one beside the word: a sign that disagrees is
    refused, and a figure after the word keeps the word off the change entry (as `rose $8` does)."""
    assert refused(said(text, (OWN_IOS,)), "D6 direction") is is_refused
