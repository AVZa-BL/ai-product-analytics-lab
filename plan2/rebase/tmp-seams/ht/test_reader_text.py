"""Tests of the plain text and Markdown reader: one fact per paragraph, cleaned, never parsed."""

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.readers.text import read_text

NAME = "brief.md"

# A byte-order mark and blank lines in front, CRLF line endings, three blank lines between two
# paragraphs, a line of spaces between two others, a heading and a list that are not parsed.
MARKDOWN = (
    "\N{ZERO WIDTH NO-BREAK SPACE}\r\n\r\n# Offer page test\r\n\r\n"
    "We randomly assign visitors 50/50.\r\n\r\n\r\n\r\n"
    "- primary metric: orders within 7 days\r\n"
    "- guardrail: refunds\r\n"
    "  \r\n"
    "Control is the current page.\r\n\r\n"
)


@pytest.mark.parametrize(
    ("text", "paragraphs"),
    [
        pytest.param(
            MARKDOWN,
            [
                "# Offer page test",
                "We randomly assign visitors 50/50.",
                "- primary metric: orders within 7 days\n- guardrail: refunds",
                "Control is the current page.",
            ],
            id="markdown",
        ),
        pytest.param(
            "First paragraph.\r\rSecond paragraph.\r",
            ["First paragraph.", "Second paragraph."],
            id="lone-cr",
        ),
    ],
)
def test_a_text_gives_one_fact_per_paragraph_and_nothing_is_parsed(text, paragraphs):
    facts = read_text(NAME, text.encode())
    assert [f.text for f in facts] == paragraphs
    assert [(f.location, f.label, f.file, f.trust) for f in facts] == [
        (f"paragraph {number}", "", NAME, "parsed") for number in range(1, len(paragraphs) + 1)
    ]


def test_control_and_invisible_characters_are_removed_and_spaces_made_ordinary():
    dirty = (
        "Visible\x1b[31m red\x07\N{ZERO WIDTH SPACE}\N{RIGHT-TO-LEFT OVERRIDE} text"
        "\N{TAG LATIN SMALL LETTER I}\N{TAG LATIN SMALL LETTER G}"
        " and\N{NO-BREAK SPACE}more\N{NARROW NO-BREAK SPACE}text\twith a tab\nand a second line"
    )
    (fact,) = read_text(NAME, dirty.encode())
    assert fact.text == "Visible[31m red text and more text\twith a tab\nand a second line"


@pytest.mark.parametrize(
    ("data", "fragment"),
    [
        pytest.param(
            b"caf\xe9",
            "not valid UTF-8 (at byte offset 3); re-save it as UTF-8",
            id="not-utf-8",
        ),
        pytest.param(b"Some text\x00and more", "contains NUL characters", id="nul"),
        pytest.param(
            b" \r\n\t\n\xe2\x80\x8b\n\n\x07\n", "is empty", id="nothing-but-blanks-and-invisible"
        ),
        pytest.param(
            b"Intro\n\n1,5\n",
            "paragraph 2: '1,5' is a number in a format this tool does not read",
            id="a-paragraph-that-is-a-decimal-comma",
        ),
        # The facts are counted as they are made: the paragraph after the last one is never read.
        pytest.param(
            b"\n\n".join([b"Control."] * 3_001) + b"\n\n1,5\n",
            "holds more than 3,000 facts; the limit is 3,000; split it, or pass only the part"
            " that is about the test",
            id="one-paragraph-more-than-the-limit-of-facts",
        ),
    ],
)
def test_a_text_that_cannot_be_read_exactly_is_refused(data, fragment):
    with pytest.raises(InputError) as caught:
        read_text(NAME, data)
    assert str(caught.value).startswith(f"{NAME}:")
    assert fragment in str(caught.value)


@pytest.mark.parametrize(
    ("paragraph", "value", "unit"),
    [
        pytest.param("4.20%", 4.2, "percent", id="one-number"),
        pytest.param("Roughly 5% of players saw it.", None, None, id="prose"),
    ],
)
def test_a_paragraph_is_typed_like_a_cell(paragraph, value, unit):
    (fact,) = read_text(NAME, paragraph.encode())
    assert (fact.value, fact.unit) == (value, unit)
