"""Gaps of the number matcher that no test pinned: a blank that is none, a fraction that no float
holds, and a figure whose scale no decimal can hold."""

import math

import pytest

from analyst_iv_diagnose.figures import is_blank, scan
from tests.test_figures import agree

HUGE = "1" + "0" * 400  # more than a float holds: infinite as a number


def test_the_code_point_after_the_tags_block_is_no_blank() -> None:
    """The default-ignorable range ends at U+E0FFF; the next, unassigned code point draws something."""
    assert is_blank("\U000e1000") is False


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
