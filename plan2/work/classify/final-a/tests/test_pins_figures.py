"""Pins edges of figures.py that the rest of the suite left unpinned: the window in which a hedge is
looked for, the longest cell read as a number, the unassigned code points after a range of blanks,
the decimals of a fraction no float holds and a figure whose scale no decimal holds."""

from __future__ import annotations

import math

import pytest

from analyst_iv_diagnose.figures import is_blank, read_figure, scan
from tests.test_figures import agree

HUGE = "1" + "0" * 400  # more than a float holds: infinite as a number


def test_a_hedge_41_characters_before_a_figure_is_not_its_hedge() -> None:
    """The hedge and the blanks after it fill 41 characters; 40 is as far as it is looked for."""
    assert [f.hedge for f in scan("about" + " " * 36 + "5%")] == [None]


def test_a_cell_of_81_digits_is_text_not_a_number() -> None:
    """80 characters is the longest cell read as a number (test_figures pins 80)."""
    assert read_figure("1" * 81) == (None, None)


@pytest.mark.parametrize(
    "code",
    [0xFF00, 0x1BCA4, 0xE1000],
    ids=["after-U+FEFF", "after-U+1BCA3", "after-U+E0FFF"],
)
def test_an_unassigned_code_point_after_a_range_of_blanks_is_no_blank(code) -> None:
    """test_figures leaves these out of its next-to-a-range rows; a range too long takes them."""
    assert is_blank(chr(code)) is False


@pytest.mark.parametrize(
    ("text", "nan"),
    [(f"{HUGE}/3", False), (f"{HUGE}/{HUGE}", True)],
    ids=["infinite-quotient", "nan-quotient"],
)
def test_a_fraction_that_no_float_holds_is_one_figure_without_decimals(text, nan) -> None:
    (figure,) = scan(text)
    assert (figure.text, figure.decimals, math.isnan(figure.value)) == (text, 0, nan)


def test_a_figure_that_overflows_the_decimal_scale_agrees_with_nothing() -> None:
    """0e1000000 is no figure that rounding can compare: it is refused as 1e999 is."""
    assert agree("0e1000000", "3.7", 3.7, None) is False
