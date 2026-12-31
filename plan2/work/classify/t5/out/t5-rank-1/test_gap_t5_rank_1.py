"""Gaps of the usual range found by mutation: a change of exactly 0, and the records it returns."""

from dataclasses import FrozenInstanceError, fields
from fractions import Fraction

import pytest

from analyst_iv_diagnose.periods import DateRange
from analyst_iv_diagnose.rank import count_looks, rank_changes, series_range
from tests.test_rank import LAST, METRIC, MONDAY, WINDOWS, onset_result, weeks

F = Fraction


def test_a_change_of_exactly_0_is_searched_as_a_rise():
    """The current week sums to the base week's 700 but ends on a spike: its onset is a rise's."""
    daily = weeks(*[100] * 7)
    for day in DateRange(first=MONDAY, last=LAST).dates():
        daily[day] = F(95)
    daily[LAST] = F(130)

    ranged = series_range(METRIC, "W1", "all", "additive", daily, WINDOWS)

    assert ranged.rank.current == 0
    assert ranged.onset == onset_result(LAST, 1)


@pytest.mark.parametrize(
    "record",
    [
        pytest.param(rank_changes(F(1), ()), id="rank"),
        pytest.param(onset_result("none", None), id="onset"),
        pytest.param(count_looks((True,), (False,), ()), id="looks"),
        pytest.param(
            series_range(METRIC, "W1", "all", "additive", weeks(*[100] * 7), WINDOWS),
            id="series-range",
        ),
    ],
)
def test_a_record_of_the_usual_range_cannot_be_changed(record):
    with pytest.raises(FrozenInstanceError):
        setattr(record, fields(record)[0].name, None)
