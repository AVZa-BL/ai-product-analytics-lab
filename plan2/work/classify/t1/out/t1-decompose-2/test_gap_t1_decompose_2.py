"""Gaps of decompose.py that the other tests leave open: a ratio segment that leaves with no
numerator, what a funnel's `denominators` hold, and a funnel day with nobody at the last step."""

from datetime import date, timedelta
from fractions import Fraction

from analyst_iv_diagnose.decompose import analyse, ratio_splits
from tests.test_decompose_ratio import WINDOWS as RATIO_WINDOWS
from tests.test_decompose_ratio import platforms
from tests.test_funnel import HEADER, LATER, NESTED, STEPS, WINDOWS, day_table, table

FIRST = date(2026, 11, 16)


def test_a_segment_that_leaves_with_a_zero_numerator_is_still_a_segment_of_the_split():
    # Y had 10 in the base denominator and no numerator, and is not in the current window at all.
    base, current = [("A", 10, 20), ("Y", 0, 10)], [("A", 15, 20)]

    (split,) = ratio_splits(platforms(base, current), RATIO_WINDOWS)

    assert [row.seg for row in split.rows] == ["platform=A", "platform=Y"]
    assert split.entry_exit == ("platform=Y",)
    assert (split.rate_effect_pp, split.mix_effect_pp) == (Fraction(5, 24), Fraction(5, 24))


def test_a_funnel_is_over_its_users_at_the_first_step_for_the_total_only_like_its_series():
    got = analyse(day_table(), WINDOWS, HEADER)

    # The table has a platform column and (total) rows; its parts are summed away.
    assert got.denominators.keys() == got.daily.keys() == {"all"}
    assert got.denominators["all"] == {FIRST + timedelta(days=n): Fraction(1000) for n in range(14)}


def test_a_funnel_day_with_no_row_at_the_last_step_has_the_rate_0():
    rows = [
        ((FIRST + timedelta(days=n)).isoformat(), step, users)
        for n in range(14)
        for step, users in zip(STEPS, NESTED if n < 7 else LATER, strict=True)
        if (n, step) != (2, "Purchase")
    ]

    got = analyse(table(rows), WINDOWS, HEADER)

    day = FIRST + timedelta(days=2)
    assert (got.daily["all"][day], got.denominators["all"][day]) == (0, 1000)
