"""Gaps in the D13 binding of the installs statement and of the frames (verify_binding)."""

from __future__ import annotations

import pytest

from tests.test_event_frames import FILTER, STATEMENT, binding, filter_frame, refused

# The statement of the whole (the `all` series): the relation of ev5 is held for iOS and `all` only.
TOTAL = STATEMENT.replace("iOS installs fell 49.40%", "All installs fell 31.48%")


@pytest.mark.parametrize("kind", ["coincides", "describes"])
def test_the_installs_clause_of_an_event_sentence_is_read_in_the_series_of_its_frames(
    kind: str,
) -> None:
    """A segment with no relation of the event reads the `all` series, in the filter only."""
    text = f"iOS 3.4 {filter_frame(installs=TOTAL)}."

    assert binding(text, cites=FILTER, kind=kind, segment="platform=Android") == []


def test_a_sentence_with_no_window_reads_its_installs_statement_in_W1() -> None:
    """The window of a sentence that declares none is W1."""
    found = binding(
        STATEMENT + ".", [], event=None, kind="describes", section="where", windows=None
    )

    assert found == []


def test_an_apposition_that_no_comma_closes_is_read_to_the_last_of_its_words() -> None:
    """With no second comma the apposition runs to the end, and its last word is read whole."""
    found = binding("iOS 3.4, a release.", cites=FILTER)

    assert refused(found, "D13 frame:")
    assert not refused(found, "D13 frame apposition")


@pytest.mark.parametrize(
    ("text", "excerpt"),
    [
        (
            "A release iOS 3.4 is dated 2026-11-19 and has scope platform=iOS.",
            "A release iOS 3.4 is dated 202",
        ),
        (
            "iOS 3.4 is dated 2026-11-19; iOS fell 12.07% in the whole of the window.",
            "iOS fell 12.07% in the whole o",
        ),
        (
            "iOS 3.4 is dated 2026-11-19 but has scope platform=iOS and then some.",
            " but has scope platform=iOS an",
        ),
    ],
    ids=["no name at the start", "no frame after a join", "no join after a frame"],
)
def test_the_line_that_refuses_a_frame_quotes_the_30_characters_where_it_fails(
    text: str, excerpt: str
) -> None:
    """The three lines of D13 frame quote the text from the point of failure, 30 characters."""
    assert len(excerpt) == 30

    found = binding(text)

    assert any(line.startswith("D13 frame:") and f"`{excerpt}`" in line for line in found)
