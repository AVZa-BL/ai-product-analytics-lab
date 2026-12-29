"""Lifecycle flows: the players active before and after, as exact counts and fractions.

The case's day pair gives the figures the contract prints; small worlds written here give every
boundary (a first_seen on the day a window opens or the day before, a day outside the windows, a
player active on several days of a window) their own answer, worked out by hand.
"""

import itertools
from collections import defaultdict
from datetime import date
from fractions import Fraction

import pytest

from analyst_iv_diagnose.lifecycle import Transition, lifecycle_offered, transitions
from analyst_iv_diagnose.periods import Basis, Windows, build_windows, parse_period
from analyst_iv_diagnose.readers.players import Players, read_players
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

# The day pair: the base is a week before the current day, the window before it a week before that.
P, B, C = date(2026, 11, 15), date(2026, 11, 22), date(2026, 11, 29)

# A world maps a player to the day it was first seen and the days it is active.
World = dict[str, tuple[date, tuple[date, ...]]]

DAY_PAIR_WORLD: World = {
    "r1": (date(2026, 10, 1), (P, B, C)),
    "r2": (B, (B, C)),
    "r3": (date(2026, 10, 2), (B, C)),
    "c1": (date(2026, 10, 3), (P, B)),
    "c2": (date(2026, 11, 20), (B,)),
    "x1": (date(2026, 10, 4), (P,)),
    "x2": (date(2026, 10, 4), (P,)),
    "x3": (date(2026, 10, 4), (P,)),
    "n1": (C, (C,)),
    "n2": (C, (C,)),
    "s2": (date(2026, 11, 28), (C,)),
    "o": (date(2026, 10, 9), (date(2026, 11, 23),)),  # active on a day between the pair only
}
WEEKS_WORLD: World = {
    "a": (date(2026, 10, 1), tuple(date(2026, 11, d) for d in (17, 19, 23, 27))),
    "b": (date(2026, 10, 2), (date(2026, 11, 22),)),
    "c": (date(2026, 11, 23), (date(2026, 11, 23),)),
    "d": (date(2026, 10, 3), (date(2026, 11, 5), date(2026, 11, 28))),
    "e": (date(2026, 10, 4), (date(2026, 11, 15), date(2026, 11, 16))),
    "g": (date(2026, 10, 5), (date(2026, 11, 9),)),
    "y": (date(2026, 10, 6), (date(2026, 11, 30),)),  # active the day after the current week
}
NO_CHURN_WORLD: World = {
    "a": (date(2026, 10, 1), (P, B, C)),
    "x": (date(2026, 10, 2), (P,)),
    "n": (C, (C,)),
}
# `z` was first seen on the day of the later window yet is active the week before it.
INCONSISTENT_WORLD: World = {
    "a": (date(2026, 10, 1), (P, B, C)),
    "z": (C, (B, C)),
}


def windows_of(current: str, base: str, basis: Basis) -> Windows:
    found = build_windows(parse_period(current), parse_period(base), basis)
    assert found is not None
    return found


def built(world: World) -> tuple[Players, dict[str, date]]:
    active: defaultdict[date, set[str]] = defaultdict(set)
    for player, (_, days) in world.items():
        for day in days:
            active[day].add(player)
    return (
        {day: frozenset(ids) for day, ids in active.items()},
        {player: seen for player, (seen, _) in world.items()},
    )


def shape(t: Transition) -> tuple:
    return (
        t.win,
        t.active_before,
        t.active_after,
        t.new,
        t.retained,
        t.resurrected,
        t.churned,
        t.identities,
        t.quick_ratio,
    )


def test_the_flows_of_the_day_pair_of_the_case_and_of_the_pair_before_it():
    data = file_set("day_pair")["players"].read_bytes()
    players, first_seen = read_players(read_table("players.csv", data))
    windows = windows_of("2026-11-29", "2026-11-22", "day_vs_week_earlier")
    w1, w0 = transitions(players, first_seen, windows)
    # Both identities hold: 5,201 = 601 + 408 + 4,192 and 5,997 = 408 + 5,589; and for the pair
    # before it, 5,997 = 965 + 481 + 4,551 and 6,017 = 481 + 5,536.
    assert [shape(w1), shape(w0)] == [
        ("W1", 5997, 5201, 601, 408, 4192, 5589, True, Fraction(4793, 5589)),
        ("W0", 6017, 5997, 965, 481, 4551, 5536, True, Fraction(5516, 5536)),
    ]
    # The figures the contract's sentences print: quick ratios 0.86 and 1.00, new players -37.72%.
    assert round(float(w1.quick_ratio), 2) == 0.86
    assert round(float(w0.quick_ratio), 2) == 1.00
    assert round(float(Fraction(w1.new - w0.new, w0.new) * 100), 2) == -37.72


@pytest.mark.parametrize(
    ("world", "windows", "expected"),
    [
        pytest.param(
            DAY_PAIR_WORLD,
            windows_of("2026-11-29", "2026-11-22", "day_vs_week_earlier"),
            [
                ("W1", 5, 6, 2, 3, 1, 2, True, Fraction(3, 2)),
                ("W0", 5, 5, 1, 2, 2, 3, True, Fraction(1)),
            ],
            id="day-pair-a-first-seen-on-the-day-is-new-and-the-day-before-is-resurrected",
        ),
        pytest.param(
            WEEKS_WORLD,
            windows_of("2026-W48", "2026-W47", "week_over_week"),
            [
                ("W1", 3, 3, 1, 1, 1, 2, True, Fraction(1)),
                ("W0", 2, 3, 0, 1, 2, 1, True, Fraction(2)),
            ],
            id="weeks-a-player-active-on-several-days-counts-once",
        ),
        pytest.param(
            NO_CHURN_WORLD,
            windows_of("2026-11-29", "2026-11-22", "day_vs_week_earlier"),
            [
                ("W1", 1, 2, 1, 1, 0, 0, True, None),
                ("W0", 2, 1, 0, 1, 0, 1, True, Fraction(0)),
            ],
            id="no-churn-has-no-quick-ratio-and-no-inflow-has-a-quick-ratio-of-zero",
        ),
        pytest.param(
            INCONSISTENT_WORLD,
            windows_of("2026-11-29", "2026-11-22", "day_vs_week_earlier"),
            [
                ("W1", 2, 2, 1, 2, 0, 0, False, None),
                ("W0", 1, 2, 1, 1, 0, 0, True, None),
            ],
            id="a-first-seen-after-an-active-day-fails-the-identity-of-that-transition-only",
        ),
    ],
)
def test_the_flows_of_two_transitions_on_hand_built_players(world, windows, expected):
    got = transitions(*built(world), windows)
    assert [shape(t) for t in got] == expected
    # An exact fraction, never a float: 3/2 equals 1.5, so the type is asserted as well.
    assert all(t.quick_ratio is None or isinstance(t.quick_ratio, Fraction) for t in got)


# A lifecycle reading is offered for three readings only.
OFFERED = {
    ("day_vs_week_earlier", "sum", "additive"),
    ("day_vs_week_earlier", "mean", "additive"),
    ("week_over_week", "as_given", "additive"),
}


@pytest.mark.parametrize(
    ("basis", "aggregation", "headline"),
    itertools.product(
        ("week_over_week", "day_vs_week_earlier"),
        ("sum", "mean", "as_given", None),
        ("additive", "ratio", "funnel", "retention"),
    ),
)
def test_lifecycle_is_offered_for_daily_players_on_days_and_weekly_distinct_ones_on_weeks(
    basis, aggregation, headline
):
    assert lifecycle_offered(basis, aggregation, headline) == (
        (basis, aggregation, headline) in OFFERED
    )
