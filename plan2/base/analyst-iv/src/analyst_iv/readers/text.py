"""Plain text and Markdown: one fact per paragraph (blank-line separated).

Markdown is not parsed: a heading, a list or a table stays in the text of its paragraph as the
sender wrote it, so a quote of the paragraph is a quote of the file. That holds for text that a
renderer would hide (an HTML comment, a link-reference comment, a span with display:none): it is
read like any other paragraph and can become a quote, which the readout prints for a person to
read. The two helpers below say what a reader keeps of a string, and the CSV reader uses them too:
`decode_text` refuses what is not text, `clean_text` removes what nobody should see.
"""

from __future__ import annotations

import re
import unicodedata

from analyst_iv.errors import InputError
from analyst_iv.figures import NumberFormatError, read_figure
from analyst_iv.ledger import MAX_FACTS, Fact

_NO_BREAK_SPACES = str.maketrans({"\N{NO-BREAK SPACE}": " ", "\N{NARROW NO-BREAK SPACE}": " "})
# A blank line: a line break, then nothing but white space, then another line break.
_BLANK_LINE = re.compile(r"\n\s*\n")


def decode_text(name: str, data: bytes) -> str:
    """Return the bytes as text (a byte-order mark is dropped); refuse what is not readable text.

    Refused: bytes that are not UTF-8 and a NUL character (a binary file). Nothing is repaired:
    the sender fixes the file. A reader refuses a file with nothing left in it after cleaning.
    """
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise InputError(
            f"{name}: not valid UTF-8 (at byte offset {error.start}); re-save it as UTF-8"
        ) from error
    if "\x00" in text:
        raise InputError(f"{name}: contains NUL characters; it is not a text file")
    return text


def clean_text(text: str) -> str:
    """Return what a reader keeps of a string: no-break spaces made ordinary, control characters
    and invisible format characters removed, the ends trimmed.

    Removed are the Unicode categories Cc and Cf, except tab and line feed: escape sequences, zero
    width and right-to-left marks, and the tag characters that can write text nobody sees. Nothing
    that is written with a visible glyph is changed (no normalisation: the source's digits stay).
    """
    spaced = text.translate(_NO_BREAK_SPACES)
    kept = (c for c in spaced if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Cf"))
    return "".join(kept).strip()


def read_text(name: str, data: bytes) -> tuple[Fact, ...]:
    """Return one fact per paragraph ("paragraph N"); InputError for not UTF-8, NUL, empty.

    A paragraph is typed like a cell (a paragraph that is one number has a value and a unit), and a
    paragraph that is only a number in a format this tool does not read, such as 1,5, is refused
    with its place. The facts are counted as they are made, and the read stops at the one that is
    more than the inputs may hold: a file of millions of paragraphs is not read to its end to be
    refused.
    """
    text = decode_text(name, data).replace("\r\n", "\n").replace("\r", "\n")
    facts: list[Fact] = []
    for piece in _BLANK_LINE.split(text):
        if not (paragraph := clean_text(piece)):
            continue
        number = len(facts) + 1
        try:
            value, unit = read_figure(paragraph)
        except NumberFormatError as error:
            raise InputError(f"{name}: paragraph {number}: {error}") from error
        facts.append(
            Fact(
                label="",
                text=paragraph,
                file=name,
                location=f"paragraph {number}",
                trust="parsed",
                value=value,
                unit=unit,
            )
        )
        if len(facts) > MAX_FACTS:
            raise InputError(
                f"{name}: holds more than {MAX_FACTS:,} facts; the limit is {MAX_FACTS:,};"
                " split it, or pass only the part that is about the test"
            )
    if not facts:
        raise InputError(f"{name}: is empty")
    return tuple(facts)
