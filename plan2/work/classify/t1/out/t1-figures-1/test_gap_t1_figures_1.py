"""Edges of three constants of figures.py that no other test reaches: the window in which a hedge
is looked for, the longest cell that is read as a number, and the unassigned code points that sit
next to a range of blank characters."""

import unicodedata

import pytest

from analyst_iv_diagnose.figures import is_blank, read_figure, scan
from tests.blanks import RANGES


@pytest.mark.parametrize(("gap", "hedge"), [(35, "about"), (36, None)])
def test_a_hedge_is_looked_for_in_the_40_characters_before_a_figure(gap, hedge) -> None:
    """The hedge and the blanks after it fill the 40 characters before the figure, or one more."""
    assert [f.hedge for f in scan("about" + " " * gap + "5%")] == [hedge]


def test_a_cell_of_81_digits_is_text_not_a_number() -> None:
    """80 characters is the longest cell read as a number (test_figures pins 80, this pins 81)."""
    assert read_figure("1" * 81) == (None, None)


@pytest.mark.parametrize(
    "code",
    sorted(
        {
            code
            for low, high in RANGES
            for code in (low - 1, high + 1)
            if unicodedata.category(chr(code)) == "Cn"
        }
    ),
    ids=lambda code: f"U+{code:04X}",
)
def test_an_unassigned_code_point_next_to_a_range_of_blanks_is_no_blank(code) -> None:
    """test_figures leaves these out of its next-to-a-range rows; a range one too long takes them."""
    assert is_blank(chr(code)) is False
