"""Gaps in the D13 frame lines that go back to the model (verify_binding._frames)."""

from __future__ import annotations

import pytest

from tests.test_event_frames import binding


@pytest.mark.parametrize(
    ("text", "line"),
    [
        ("iOS 3.4.", "D13 frame: no frame at all of D13 stands at ``;"),
        ("iOS 3.4 is dated 2026-11-19 and fell.", "D13 frame: no frame of D13 stands at `fell`;"),
        ("iOS 3.4 is dated 2026-11-19,", "D13 frame: `,` follows a frame, and only"),
    ],
    ids=["nothing after the name", "a word that is no frame", "a join that ends the sentence"],
)
def test_the_refusal_of_a_frame_says_what_stands_where_the_frame_fails(
    text: str, line: str
) -> None:
    """Which of the three D13 frame lines the model is given: the repair block carries it."""
    found = binding(text)

    assert [x for x in found if x.startswith("D13 frame:")][0].startswith(line), found
