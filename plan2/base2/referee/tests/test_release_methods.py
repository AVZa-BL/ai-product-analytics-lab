"""The release review's statistics: reference values, boundaries and what must not move."""

import numpy as np
import pytest

from referee.release_methods import (
    BaselineError,
    LevelChange,
    MixReading,
    level_change,
    mix_components,
    mix_flags,
    outside_band,
    persistent,
    pre_trend,
    tolerance_reading,
    trend_flags,
    trend_threshold,
    weekday_baseline,
)


def week_values() -> np.ndarray:
    """Four weeks: weekday d of week j is 10 * (d + 1) + j, so the profile is 10 (d + 1) + 1.5."""
    return np.array([10 * (d + 1) + j for j in range(4) for d in range(7)], dtype=float)


# --- The baseline ---------------------------------------------------------------------------


def test_the_baseline_is_the_weekday_mean_and_a_residual_leaves_its_own_week_out() -> None:
    baseline = weekday_baseline(week_values(), first_weekday=0)

    assert baseline.profile.tolist() == [11.5, 21.5, 31.5, 41.5, 51.5, 61.5, 71.5]
    # Monday of week 0: 10 against the mean of weeks 1 to 3 (12), minus one
    assert baseline.residuals[0] == pytest.approx(10 / 12 - 1)
    assert baseline.residuals[7 * 3 + 6] == pytest.approx(73 / 71 - 1)  # Sunday of week 3
    assert baseline.spread == pytest.approx(baseline.residuals.std(ddof=1))
    assert baseline.weekly_means.tolist() == [40.0, 41.0, 42.0, 43.0]
    assert baseline.z == pytest.approx(1.959964, abs=1e-6)
    assert baseline.upper[0] == pytest.approx(11.5 * (1 + baseline.z * baseline.spread))


def test_a_window_that_starts_midweek_is_still_indexed_by_weekday() -> None:
    """The same numbers starting on a Thursday (3): the first value belongs to weekday 3."""
    baseline = weekday_baseline(week_values(), first_weekday=3)

    assert baseline.profile[3] == 11.5 and baseline.profile[2] == 71.5


@pytest.mark.parametrize(
    "values",
    [np.ones(21), np.ones(29), np.ones(7 * 4 + 1), np.zeros(28), -np.ones(28)],
    ids=["three weeks", "not whole weeks", "four weeks and a day", "zero level", "negative level"],
)
def test_a_window_that_cannot_give_a_baseline_is_refused(values: np.ndarray) -> None:
    with pytest.raises(BaselineError):
        weekday_baseline(values, 0)


def test_a_weekday_whose_other_weeks_are_zero_is_refused() -> None:
    """Dividing by the mean of the other weeks needs it positive."""
    values = week_values()
    values[7:] = values[7:] * 0 + np.tile([1, 1, 1, 1, 1, 1, 0], 3)
    values[:7] = [1, 1, 1, 1, 1, 1, 5]
    with pytest.raises(BaselineError):
        weekday_baseline(values, 0)


# --- The level change -----------------------------------------------------------------------


def test_a_constant_ratio_is_the_estimate_and_a_flat_series_has_no_interval() -> None:
    baseline = weekday_baseline(np.tile([10.0, 20, 30, 40, 50, 60, 70], 4), 0)
    post = np.array([12.0, 24, 36])  # 20% above on Monday to Wednesday

    change = level_change(baseline, post, np.array([0, 1, 2]))

    assert baseline.spread == 0.0
    assert change == LevelChange(
        estimate=pytest.approx(0.2), low=pytest.approx(0.2), high=pytest.approx(0.2), days=3
    )


def test_the_interval_is_seeded_and_the_same_inputs_give_the_same_numbers() -> None:
    rng = np.random.default_rng(3)
    pre = 100 * (1 + 0.05 * rng.standard_normal(56))
    baseline = weekday_baseline(pre, 0)
    post = 100 * (1 + 0.05 * rng.standard_normal(28)) * 0.9
    weekdays = (57 + np.arange(28)) % 7

    first = level_change(baseline, post, weekdays)

    assert first == level_change(baseline, post, weekdays)
    assert first.low < first.estimate < first.high
    assert level_change(baseline, post, weekdays, seed=7) != first  # the seed is what fixes it
    # a pinned reference: a change of numpy's generator or of the bootstrap's recipe moves these
    assert (first.estimate, first.low, first.high) == pytest.approx(
        (-0.105949, -0.123998, -0.087573), abs=1e-6
    )


def test_an_interval_widens_with_the_noise_of_the_baseline_and_narrows_with_more_days() -> None:
    rng = np.random.default_rng(5)

    def interval(noise: float, days: int) -> float:
        baseline = weekday_baseline(100 * (1 + noise * rng.standard_normal(56)), 0)
        change = level_change(baseline, np.full(days, 100.0), (57 + np.arange(days)) % 7)
        return change.high - change.low

    assert interval(0.15, 28) > 2 * interval(0.05, 28)
    assert interval(0.10, 7) > interval(0.10, 56)


def test_a_weekday_with_a_small_baseline_does_not_dominate_the_level_change() -> None:
    """The total of the post days over the total of their baselines, not the mean of daily ratios:
    a Sunday that is nearly always zero must not turn 0.2 against 0.1 into a change of +100%."""
    baseline = weekday_baseline(np.tile([10.0, 10, 10, 10, 10, 10, 0.1], 4) + 0.01, 0)
    post = np.array([10.0, 0.2])  # a Monday as usual and a Sunday twice its baseline
    change = level_change(baseline, post, np.array([0, 6]))

    assert change.estimate == pytest.approx((10 + 0.2) / (10.01 + 0.11) - 1)
    assert abs(change.estimate) < 0.02


def test_a_level_change_needs_a_day() -> None:
    with pytest.raises(ValueError, match="at least one post day"):
        level_change(weekday_baseline(np.ones(28), 0), np.array([]), np.array([], dtype=int))


# --- A tolerance, read as RES-004 reads one -------------------------------------------------


def change(estimate: float, low: float, high: float) -> LevelChange:
    return LevelChange(estimate=estimate, low=low, high=high, days=14)


@pytest.mark.parametrize(
    ("direction", "estimate", "low", "high", "expected"),
    [
        # the good direction is an increase: only a fall is harmful, and beyond means strictly
        ("increase", -0.07, -0.09, -0.055, ("shown", False)),
        ("increase", -0.06, -0.09, 0.01, ("possible", False)),
        ("increase", -0.05, -0.09, 0.0, (None, True)),  # on it is not beyond; the interval is
        ("increase", -0.04, -0.09, 0.0, (None, True)),  # within, though the data cannot rule out
        ("increase", -0.04, -0.045, 0.0, (None, False)),  # the interval stays inside
        ("increase", 0.20, 0.15, 0.25, (None, False)),  # a rise is not harmful
        ("increase", -0.0500001, -0.07, -0.0500001, ("shown", False)),
        ("increase", -0.05, -0.05, -0.05, (None, False)),  # nothing is beyond
        ("decrease", 0.07, 0.055, 0.09, ("shown", False)),
        ("decrease", 0.06, -0.01, 0.09, ("possible", False)),
        ("decrease", -0.20, -0.25, -0.15, (None, False)),
        ("none", -0.07, -0.09, -0.055, ("shown", False)),
        ("none", 0.07, 0.055, 0.09, ("shown", False)),
        ("none", 0.06, -0.01, 0.09, ("possible", False)),
        ("none", -0.06, -0.09, 0.01, ("possible", False)),
        ("none", 0.01, -0.02, 0.07, (None, True)),
        ("none", 0.01, -0.07, 0.02, (None, True)),
    ],
)
def test_a_tolerance_is_shown_possible_or_neither_on_the_harmful_side(
    direction: str, estimate: float, low: float, high: float, expected: tuple
) -> None:
    assert tolerance_reading(change(estimate, low, high), 0.05, direction) == expected


# --- Persistence ----------------------------------------------------------------------------


def test_days_outside_the_band_are_read_on_the_harmful_side_only() -> None:
    baseline = weekday_baseline(
        np.tile([10.0, 20, 30, 40, 50, 60, 70], 4) * np.repeat([0.9, 1.1, 1.0, 1.0], 7), 0
    )
    band_low, band_high = baseline.lower[0], baseline.upper[0]
    days = np.array([0, 0, 0, 0])
    values = np.array([band_low - 0.01, band_low, band_high, band_high + 0.01])

    assert outside_band(baseline, values, days, "increase").tolist() == [True, False, False, False]
    assert outside_band(baseline, values, days, "decrease").tolist() == [False, False, False, True]
    assert outside_band(baseline, values, days, "none").tolist() == [True, False, False, True]


@pytest.mark.parametrize(
    ("outside", "expected"),
    [
        ([1, 1, 1, 1, 1, 0, 0], True),  # 5 of 7
        ([0, 1, 1, 1, 1, 0, 0], False),  # 4 of 7
        ([1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0], False),  # the last 7 only
        ([0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1], True),
        ([1, 1, 1, 1, 1, 1], False),  # fewer than n readable days
    ],
)
def test_five_of_the_last_seven_readable_days_is_persistence(outside: list, expected: bool) -> None:
    assert persistent(np.array(outside, dtype=bool)) is expected


def test_the_persistence_window_is_a_parameter_not_a_constant() -> None:
    flags = np.array([1, 1, 1, 1, 0, 0, 0], dtype=bool)
    assert persistent(flags, 4, 7) and not persistent(flags, 5, 7)


# --- The trend ------------------------------------------------------------------------------


def trending(per_week: float, noise: float = 0.0, seed: int = 0) -> tuple:
    rng = np.random.default_rng(seed)
    days = np.arange(56 + 1 + 28)
    values = 100 * (1 + per_week * days / 7) * (1 + noise * rng.standard_normal(len(days)))
    baseline = weekday_baseline(values[:56], 0)
    post = values[57:]
    return baseline, post, (57 + np.arange(28)) % 7, np.arange(28)


def test_a_straight_trend_is_found_extrapolated_and_taken_out_of_the_level_change() -> None:
    baseline, post, weekdays, offsets = trending(0.01)

    trend = pre_trend(baseline, post, weekdays, offsets)

    assert trend.per_week == pytest.approx(0.01 / (1 + 0.01 * 3.5 * 1), rel=0.05)  # of the mean
    assert trend.p_value < 1e-10
    # from the middle of the pre window (day 27.5) to the middle of the post days (day 70.5)
    assert trend.extrapolated == pytest.approx(trend.per_week * (70.5 - 27.5) / 7, rel=1e-6)
    flat = level_change(baseline, post, weekdays).estimate
    assert flat > 0.05  # the flat baseline reads six weeks of trend as a release
    assert trend.adjusted_estimate == pytest.approx(0.0, abs=0.02)


def test_a_series_that_never_changes_has_a_p_value_of_one_not_nan() -> None:
    baseline = weekday_baseline(np.ones(56), 0)

    trend = pre_trend(baseline, np.ones(7), np.arange(7), np.arange(7))

    assert (trend.per_week, trend.p_value, trend.adjusted_estimate) == (0.0, 1.0, 0.0)


def test_a_flat_series_has_no_trend_and_the_adjusted_level_is_the_flat_one() -> None:
    baseline, post, weekdays, offsets = trending(0.0, noise=0.05, seed=2)

    trend = pre_trend(baseline, post, weekdays, offsets)

    assert not trend_flags(trend, trend_threshold([]))
    assert abs(trend.adjusted_estimate - level_change(baseline, post, weekdays).estimate) < 0.03


@pytest.mark.parametrize(
    ("tolerances", "expected"),
    [([], 0.02), ([0.05], 0.025), ([0.05, 0.03, 0.10], 0.015)],
)
def test_the_threshold_is_half_the_smallest_tolerance_or_the_floor(
    tolerances: list, expected: float
) -> None:
    assert trend_threshold(tolerances) == expected


def test_a_trend_is_flagged_only_when_it_is_significant_and_large() -> None:
    baseline, post, weekdays, offsets = trending(0.01)
    trend = pre_trend(baseline, post, weekdays, offsets)

    assert trend_flags(trend, 0.05) and not trend_flags(trend, 0.50)  # large enough, or not
    noisy = pre_trend(*trending(0.01, noise=0.6, seed=4))
    assert noisy.p_value > 0.05 and not trend_flags(noisy, 0.001)  # large, but not significant


# --- The mix --------------------------------------------------------------------------------


def test_the_two_components_add_up_to_the_change_and_use_the_pre_weights() -> None:
    # segment A: 100 -> 300 players at rates 0.5 and 0.6; segment B: 300 -> 100 at 0.1 and 0.2
    reading = mix_components(
        np.array([50.0, 30.0]),
        np.array([100.0, 300.0]),
        np.array([180.0, 20.0]),
        np.array([300.0, 100.0]),
    )

    assert reading.pre_rate == pytest.approx(80 / 400)
    assert reading.post_rate == pytest.approx(200 / 400)
    assert reading.standardised == pytest.approx(0.25 * 0.6 + 0.75 * 0.2)  # pre weights 1:3
    assert reading.mix == pytest.approx(0.5 - 0.3)
    assert reading.within == pytest.approx(0.3 - 0.2)
    assert reading.mix + reading.within == pytest.approx(reading.post_rate - reading.pre_rate)
    assert reading.covered == 1.0


def test_a_segment_with_no_post_players_is_left_out_and_the_weights_renormalised() -> None:
    reading = mix_components(
        np.array([10.0, 30.0, 5.0]),
        np.array([100.0, 200.0, 100.0]),
        np.array([20.0, 0.0, 10.0]),
        np.array([100.0, 0.0, 100.0]),
    )

    assert reading.covered == pytest.approx(0.5)
    assert reading.standardised == pytest.approx((0.25 * 0.2 + 0.25 * 0.1) / 0.5)


@pytest.mark.parametrize(
    ("pre", "post"),
    [([0.0, 0.0], [5.0, 5.0]), ([5.0, 5.0], [0.0, 0.0]), ([5.0, 0.0], [0.0, 5.0])],
)
def test_a_window_without_players_has_no_mix(pre: list, post: list) -> None:
    assert mix_components(np.zeros(2), np.array(pre), np.zeros(2), np.array(post)) is None


@pytest.mark.parametrize(
    ("mix", "within", "pre_rate", "expected"),
    [
        (-0.01, 0.0, 0.5, True),  # 2% of 0.5 is 0.01: at least, in size
        (0.0099, 0.0, 0.5, False),
        (0.003, 0.05, 0.15, True),  # larger within, but the mix is a material 2% of the rate
        (0.0029, 0.0001, 0.15, False),  # larger than the within, but both are noise-sized
        (0.0, 0.0, 0.5, False),  # nothing moved: no mix
        (0.0, 0.0, 0.0, False),  # nor from a rate of zero
        (0.001, 0.0, 0.0, True),
    ],
)
def test_the_mix_threshold_is_two_percent_of_the_pre_rate_whatever_the_within_component(
    mix: float, within: float, pre_rate: float, expected: bool
) -> None:
    reading = MixReading(
        pre_rate=pre_rate, post_rate=0.0, standardised=0.0, mix=mix, within=within, covered=1.0
    )
    assert mix_flags(reading) is expected


@pytest.mark.parametrize(
    ("series", "cell"),
    [
        ((8, 28, 0.18, 0.14, 0.15), (8, 28, 25, 0, 15)),
        ((8, 28, 0.05, 0.45, 0.15), (8, 28, 0, 6, 15)),
        ((8, 28, 0.0, 0.2, 0.08), (8, 28, 0, 3, 5)),
        ((8, 28, 0.2, 0.0, 0.25), (8, 28, 25, 0, 40)),
        ((12, 14, 0.12, 0.5, 0.3), (12, 14, 10, 6, 40)),
        ((4, 28, 0.2, 0.1, 0.09), (4, 28, 25, 0, 15)),
        ((8, 14, 0.17, 0.05, 0.5), (8, 14, 10, 0, 40)),
        ((8, 28, 0.15, 0.4, 0.1), (8, 28, 10, 3, 15)),
    ],
)
def test_the_nearest_cell_is_the_nearest_on_each_axis_of_the_grid(
    series: tuple, cell: tuple
) -> None:
    """Pinned choices between neighbouring cells of the studies' grid. The grid is a full
    product, so
    the nearest cell is the nearest on each axis and the weights of the three distances (0.25, 0.3,
    the log scale) cannot change the choice: mutants of those weights are equivalent (searched over
    2,000 random series for one that differs: none)."""
    from referee.release_methods import nearest_cell

    got = nearest_cell(*series)
    assert (
        got["weeks"],
        got["horizon"],
        got["seasonality_pct"],
        got["ar_tenths"],
        got["noise_pct"],
    ) == cell


@pytest.mark.parametrize(
    ("direction", "estimate", "low", "high", "expected"),
    [
        ("none", 0.05, 0.0, 0.2, (None, True)),  # the point is on the tolerance: not beyond
        ("none", -0.05, -0.2, 0.0, (None, True)),
        ("none", 0.1, 0.05, 0.2, ("possible", False)),  # the low end on it: not the whole interval
        ("none", -0.1, -0.2, -0.05, ("possible", False)),
        ("increase", -0.1, -0.2, -0.05, ("possible", False)),  # the high end on it
        ("decrease", 0.1, 0.05, 0.2, ("possible", False)),
    ],
)
def test_a_tolerance_equal_to_an_end_of_the_interval_is_not_beyond(
    direction, estimate, low, high, expected
) -> None:
    from referee.release_methods import LevelChange, tolerance_reading

    got = tolerance_reading(
        LevelChange(estimate=estimate, low=low, high=high, days=14), 0.05, direction
    )
    assert got == expected
