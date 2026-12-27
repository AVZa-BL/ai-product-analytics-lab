"""The quote helpers of slice 1's mapping module: a quotation is found verbatim or not at all."""

from __future__ import annotations

import re
from typing import Any, Final

MIN_QUOTE_CHARS: Final[int] = 8
TEXT_SCHEMA: Final[dict[str, Any]] = {"type": "string"}
_STRAIGHT: Final[dict[int, str]] = {
    0x2018: "'",
    0x2019: "'",
    0x201C: '"',
    0x201D: '"',
    **dict.fromkeys((0x2010, 0x2011, 0x2012, 0x2013, 0x2014, 0x2015, 0x2212), "-"),
}
_EMPHASIS: Final[re.Pattern[str]] = re.compile(r"[*`]+|(?<![0-9A-Za-z])_+|_+(?![0-9A-Za-z])")


def object_schema(properties: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """A schema for an object with exactly these properties, all of them required."""
    raise NotImplementedError


def _normalise(text: str) -> str:
    """The text in NFKC, without Markdown marks or invisible characters, casefolded, spaced."""
    raise NotImplementedError


def quote_in(haystack: str, quote: str) -> bool:
    """True when the quote is a verbatim snippet of the haystack after normalisation."""
    raise NotImplementedError
