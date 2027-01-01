"""Pins the search of an onset for a change of exactly 0, which the rest of the suite left
unpinned: it is searched as a rise, as the headline's relations read it."""

from __future__ import annotations

from datetime import date

from analyst_iv_diagnose.rank import series_range
from tests.test_rank import METRIC, WINDOWS, onset_result, weeks


def test_a_change_of_exactly_0_is_searched_as_a_rise():
    """The week sums to the base week's 700 (90 on a weekday, 125 on the weekend): only its
    weekend lies above the weeks before it, so a rise dates the onset and a fall finds none."""
    ranged = series_range(METRIC, "W1", "all", "additive", weeks((90, 125), *[100] * 6), WINDOWS)

    assert ranged.rank.current == 0
    assert ranged.onset == onset_result(date(2026, 11, 28), 2)
