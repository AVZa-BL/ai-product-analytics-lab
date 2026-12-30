# Origin: slice 1's mapping.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/mapping.py`, lines 25734 to 27053 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: MIN_QUOTE_CHARS, object_schema, TEXT_SCHEMA, _STRAIGHT, _EMPHASIS,
# _normalise.
# Adapted here: quote_in.
# Left out here: scrubbed, sentences_holding, 96 other definitions (the rest of slice 1's mapping
# stage: the model's map of the files of an experiment, with its schema, prompt, answer parser and
# checks, and the rules for randomisation, time, counts and metrics that those checks apply).
# New here: none.
"""The quote check: a quotation is a verbatim snippet of one paragraph, or it is nothing.

Spacing, case, Markdown emphasis, curly quotes and dashes, full-width digits and zero-width
characters are not differences; a snippet that begins or ends inside a word or a number is not
found. How short a quotation may be is the caller's rule (`MIN_QUOTE_CHARS`).
"""

import re
import unicodedata
from typing import Any

MIN_QUOTE_CHARS = 8  # a shorter quote would match anywhere ("5%", "random")


def object_schema(properties: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """A schema for an object with exactly these properties, all of them required."""
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


TEXT_SCHEMA: dict[str, Any] = {"type": "string"}

_STRAIGHT = str.maketrans(
    {
        "\N{LEFT SINGLE QUOTATION MARK}": "'",
        "\N{RIGHT SINGLE QUOTATION MARK}": "'",
        "\N{LEFT DOUBLE QUOTATION MARK}": '"',
        "\N{RIGHT DOUBLE QUOTATION MARK}": '"',
        **dict.fromkeys(
            "\N{HYPHEN}\N{NON-BREAKING HYPHEN}\N{FIGURE DASH}\N{EN DASH}\N{EM DASH}"
            "\N{HORIZONTAL BAR}\N{MINUS SIGN}",
            "-",
        ),
    }
)
# Markdown emphasis and code marks. An underscore inside a name (revenue_usd_7d) is not emphasis.
_EMPHASIS = re.compile(r"[*`]+|(?<![0-9A-Za-z])_+|_+(?![0-9A-Za-z])")


def _normalise(text: str) -> str:
    plain = unicodedata.normalize("NFKC", text).translate(_STRAIGHT)
    plain = "".join(char for char in plain if unicodedata.category(char) != "Cf")
    return " ".join(_EMPHASIS.sub("", plain).casefold().split())


def quote_in(haystack: str, quote: str) -> bool:
    """True when quote is a verbatim snippet of haystack after normalisation (NFKC, casefold,
    whitespace collapsed, Markdown emphasis and zero-width characters removed, curly quotes and
    dashes straightened) that begins and ends at word or number boundaries ("50" is not in "500"
    or in "50.5"). The minimum length of a quote is the caller's rule."""
    needle = _normalise(quote)
    if not needle:
        return False
    # No word character before or after it, and no digit and decimal point (50 is not in 50.5).
    pattern = r"(?<!\w)(?<![0-9][.,])" + re.escape(needle) + r"(?!\w)(?![.,][0-9])"
    return re.search(pattern, _normalise(haystack)) is not None
