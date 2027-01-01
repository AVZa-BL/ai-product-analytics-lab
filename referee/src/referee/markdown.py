"""Markdown for a value that came from a spec or an export, so that it shows as it is.

A title, an id or a segment value is a code span, or has a backslash before every mark that
starts an inline construct, and never starts a line: a line that began with a value could open a
heading, a list, a quote or a fence. Shared by the results memo and the release memo. Moved here,
unchanged, from `referee.report`.
"""

from __future__ import annotations

import re
from collections.abc import Sequence


def code(value: object) -> str:
    """A value from a spec or an export as a markdown code span, so that it is shown as it is
    and can open no heading, list, quote, fence or inline construct. The span is fenced with
    one more backtick than the longest run inside the value, and padded with a space when the
    value starts or ends with a backtick or has a space at both ends, as CommonMark asks."""
    text = str(value)
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * (longest + 1)
    # a span that starts or ends with a backtick, or has a space at both ends, loses a character
    # when it is read back, unless it is padded
    framed = text.startswith("`") or text.endswith("`") or (text[:1] == text[-1:] == " ")
    pad = " " if framed and text.strip(" ") else ""
    return f"{fence}{pad}{text}{pad}{fence}"


_MARKS = re.compile(r"[\\`*\[\]<>|&~]|(?<![A-Za-z0-9])_|_(?![A-Za-z0-9])")


def text(value: object) -> str:
    """A value from a spec or an export written into a table cell or a sentence: each mark that
    starts an inline construct (a link, an image, a tag, emphasis, a code span, a cell edge)
    has a backslash before it, so that the value is shown as it is. An underscore is marked
    only at the edge of a word, where it can open emphasis; `variant_b` stays as it is."""
    return _MARKS.sub(lambda mark: "\\" + mark.group(0), str(value))


def table(header: Sequence[str], rows: Sequence[Sequence[object]]) -> list[str]:
    # a cell is escaped, not put in a code span: a pipe inside a code span still ends the cell
    lines = ["| " + " | ".join(text(cell) for cell in header) + " |"]
    lines.append("|" + " --- |" * len(header))
    lines += ["| " + " | ".join(text(cell) for cell in row) + " |" for row in rows]
    return lines


def paragraphs(*texts: str) -> list[str]:
    """Each text as one markdown paragraph on a line of its own, a blank line between them.

    The memo is not wrapped, and a value from a spec or an export never starts a line: a line
    that began with a value could open a heading, a list or a fence.
    """
    lines: list[str] = []
    for text in texts:
        if lines:
            lines.append("")
        lines.append(text)
    return lines


def items(texts: Sequence[str]) -> list[str]:
    return [f"- {text}" for text in texts]
