"""The quote check that the premise rests on: a quotation is a verbatim snippet of one paragraph, or
it is nothing.

Spacing, case, Markdown emphasis, curly quotes and dashes, full-width digits and zero-width
characters are not differences; a snippet that begins inside a word or a number is not found
("layers" is not in "players" and "4" is not in "iOS 3.4"), nor is one that ends before the rest of
a number ("lost 1" is not in "lost 1,200 players"). Nothing here needs a network, a key or a model.
"""

import pytest

from analyst_iv_diagnose.quotes import quote_in

QUOTES = [
    pytest.param(
        "The  **Daily active** players\nfell 8%",
        "the daily active players fell 8%",
        True,
        id="case-space-and-emphasis",
    ),
    pytest.param("the _daily_ players fell", "the daily players fell", True, id="underscores"),
    pytest.param(
        "players\N{RIGHT SINGLE QUOTATION MARK} \N{LEFT DOUBLE QUOTATION MARK}old"
        "\N{RIGHT DOUBLE QUOTATION MARK} tutorial \N{EN DASH} DAU fell \N{MINUS SIGN}8%",
        'players\' "old" tutorial - DAU fell -8%',
        True,
        id="curly-quotes-and-dashes",
    ),
    pytest.param("DAU fell \N{FULLWIDTH DIGIT EIGHT}%", "DAU fell 8%", True, id="full-width-digit"),
    pytest.param("play\N{ZERO WIDTH SPACE}ers fell 8%", "players fell 8%", True, id="zero-width"),
    pytest.param("players fell 8%", "layers fell 8%", False, id="begins-inside-a-word"),
    pytest.param("lost 1,200 players", "lost 1", False, id="before-a-thousands-comma"),
    pytest.param("iOS 3.4 shipped", "4 shipped", False, id="after-a-decimal-point"),
    pytest.param("lost 1,200 players", "200 players", False, id="after-a-thousands-comma"),
    pytest.param("fell 8%, iOS", " ** ", False, id="nothing-left-after-normalising"),
]


@pytest.mark.parametrize(("haystack", "quote", "found"), QUOTES)
def test_a_quote_is_a_verbatim_snippet_after_normalising(
    haystack: str, quote: str, found: bool
) -> None:
    assert quote_in(haystack, quote) is found
