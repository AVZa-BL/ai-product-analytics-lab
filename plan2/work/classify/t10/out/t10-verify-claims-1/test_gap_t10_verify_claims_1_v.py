"""Gap of the words check (check 4) that the first pass judged to be prose: the advice of a D9 or
D13 problem line, which the repair loop sends to the model (fence.feedback_block)."""

from __future__ import annotations

import pytest

from tests.test_verify_claims import said


@pytest.mark.parametrize(
    ("word", "start", "names_the_frames"),
    [
        ("accounts for", "D9 share word in kind describes", False),
        ("coincides with", "D13 frame word in kind describes", True),
    ],
    ids=["a share word", "a coincidence word"],
)
def test_only_the_line_of_a_coincidence_word_tells_the_model_of_the_frames_of_d13(
    word: str, start: str, names_the_frames: bool
) -> None:
    """A coincidence word may stand in a frame of D13, so its line says it is refused `outside the
    frames of D13`; a share word has no frame, and its line must not say so."""
    found = said(f"iOS {word} -8.59 pp of the -7.99% change.")

    line = next(line for line in found if line.startswith(start))

    assert ("outside the frames of D13" in line) is names_the_frames
