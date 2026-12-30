# Origin: slice 1's readers/text.py as its plan tree wrote it (commit d9a6907; not on main): the
# block `analyst-iv/src/analyst_iv/readers/text.py`, lines 7378 to 7469 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: _NO_BREAK_SPACES, _BLANK_LINE, clean_text.
# Adapted here: decode_text, read_text (a paragraph is not typed with a value and a unit, and the
# facts are not counted here).
"""Plain text and Markdown: one fact per paragraph (blank-line separated).

Markdown is not parsed: a heading, a list or a table stays in the text of its paragraph as the
sender wrote it, so a quote of the paragraph is a quote of the file. That holds for text that a
renderer would hide (an HTML comment, a span with display:none): it is read like any other
paragraph and can become a quote, which the report prints for a person to read. The two helpers
below say what a reader keeps of a string, and the table reader uses them too: `decode_text`
refuses what is not text, `clean_text` removes what nobody should see.
"""

from __future__ import annotations

import re
import unicodedata

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.ledger import Fact

_NO_BREAK_SPACES = str.maketrans({"\N{NO-BREAK SPACE}": " ", "\N{NARROW NO-BREAK SPACE}": " "})
# A blank line: a line break, then nothing but white space, then another line break.
_BLANK_LINE = re.compile(r"\n\s*\n")


def decode_text(name: str, data: bytes) -> str:
    """Return the bytes as text (a byte-order mark is dropped); refuse what is not readable text.

    Refused: bytes that are not UTF-8 and a NUL character (a binary file). Nothing is repaired:
    the sender fixes the file.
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
    """Return one fact per paragraph ("paragraph N"); InputError for not UTF-8, NUL, empty."""
    text = decode_text(name, data).replace("\r\n", "\n").replace("\r", "\n")
    paragraphs = [clean_text(piece) for piece in _BLANK_LINE.split(text)]
    facts = tuple(
        Fact(
            label="",
            text=paragraph,
            file=name,
            location=f"paragraph {number}",
            trust="parsed",
        )
        for number, paragraph in enumerate((p for p in paragraphs if p), start=1)
    )
    if not facts:
        raise InputError(f"{name}: is empty")
    return facts
