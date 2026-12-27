"""Contribution and shares (additive), ratio split, effects, reversal, Shapley engine, funnel.

Every result is an exact Fraction; nothing is rounded here.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Literal

from analyst_iv_diagnose.header import Aggregation, Header, HeadlineKind
from analyst_iv_diagnose.parameters import GROSS_FLOOR, SHARE_FLOOR
from analyst_iv_diagnose.periods import Windows
from analyst_iv_diagnose.readers.breakdown import Breakdown


@dataclass(frozen=True, kw_only=True)
class AdditiveRow:
    """One segment of an additive split."""

    seg: str  # "platform=iOS", "(other)" or a crossed cell "platform=iOS;country=US"
    base: Fraction
    current: Fraction
    change: Fraction
    own_change_pct: Fraction | None  # None when base is 0
    contribution_pp: Fraction  # change / total base
    share_of_change: Fraction | None  # None = withheld under share_floor or gross_floor
    share_base: Fraction
    share_current: Fraction
    rank: int  # by absolute change, ties by name


@dataclass(frozen=True, kw_only=True)
class AdditiveSplit:
    """The split of an additive headline by one dimension, or by the crossed cells."""

    dim: str  # a dimension, or "(crossed)"
    rows: tuple[AdditiveRow, ...]  # every row (the printed table); entries only for the top ones
    residual: Fraction | None  # the (total) row's change minus the parts'; only with a (total) row
    cuts: int  # number of segments beyond `top`, which the ledger folds into (other)
    shares_withheld: bool  # gross_floor withholds the shares of the whole dimension


@dataclass(frozen=True, kw_only=True)
class RatioRow:
    """One segment of a ratio split."""

    seg: str
    numerator_base: Fraction
    numerator_current: Fraction
    denominator_base: Fraction
    denominator_current: Fraction
    rate_base: Fraction
    rate_current: Fraction
    rate_change_pp: Fraction
    rate_term_pp: Fraction
    share_base: Fraction  # of the denominator
    share_current: Fraction
    rank: int  # by absolute rate term


@dataclass(frozen=True, kw_only=True)
class RatioSplit:
    """The split of a ratio headline by one dimension, or by the crossed cells."""

    dim: str  # a dimension or "(crossed)"
    rows: tuple[RatioRow, ...]
    rate_effect_pp: Fraction
    mix_effect_pp: Fraction
    reversal: bool  # the overall rate moves against every segment's rate
    entry_exit: tuple[str, ...]  # segments present in one window only
    age: int | None = None  # the retention age, set by the caller of a retention split


@dataclass(frozen=True, kw_only=True)
class TotalEffects:
    """What the numerator and what the denominator contributed to a ratio's change."""

    numerator_effect_pp: Fraction
    denominator_effect_pp: Fraction


@dataclass(frozen=True, kw_only=True)
class FunnelStep:
    """One conversion step of a funnel headline."""

    step: str
    rate_base: Fraction
    rate_current: Fraction
    contribution_pp: Fraction  # exact Shapley value over the subsets of the other steps


@dataclass(frozen=True, kw_only=True)
class Movement:
    """One entry set of the `movement` family."""

    metric: str
    kind: HeadlineKind
    age: int | None  # the retention age; None otherwise
    base: Fraction
    current: Fraction
    change: Fraction | None  # additive only
    change_pct: Fraction | None  # additive only
    change_pp: Fraction | None  # ratio, funnel and retention


@dataclass(frozen=True, kw_only=True)
class Analysis:
    """The typed results of one run on the breakdown."""

    movement: Movement
    additive: tuple[AdditiveSplit, ...]  # dimensions in column order, then (crossed); () if not
    ratio: tuple[RatioSplit, ...]  # likewise for a ratio headline
    effects: TotalEffects | None  # ratio headline only
    funnel: tuple[FunnelStep, ...]  # funnel headline only
    daily: Mapping[str, Mapping[date, Fraction]]  # headline by day: "all" and each "dim=value"


def additive_splits(
    data: Breakdown,
    windows: Windows,
    *,
    aggregation: Aggregation,
    top: int,
    share_floor: Fraction = SHARE_FLOOR,
    gross_floor: Fraction = GROSS_FLOOR,
) -> tuple[AdditiveSplit, ...]:
    """Split an additive headline by each dimension in column order, then by the crossed cells."""
    raise NotImplementedError


def ratio_splits(data: Breakdown, windows: Windows) -> tuple[RatioSplit, ...]:
    """Split a ratio headline by each dimension and by the crossed cells."""
    raise NotImplementedError


def total_effects(
    numerators: tuple[Fraction, Fraction], denominators: tuple[Fraction, Fraction]
) -> TotalEffects:
    """The numerator and the denominator effects from (base, current) pairs."""
    raise NotImplementedError


def two_factor_split(
    weights: tuple[Fraction, Fraction], rates: tuple[Fraction, Fraction]
) -> tuple[Fraction, Fraction]:
    """Return (rate effect, mix effect) from (base, current) weights and rates, average weights."""
    raise NotImplementedError


def shapley(base: tuple[Fraction, ...], current: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    """Exact Shapley values of the step rates of a product; they add up to the change."""
    raise NotImplementedError


def funnel(data: Breakdown, windows: Windows, steps: tuple[str, ...]) -> tuple[FunnelStep, ...]:
    """The contribution of each conversion step to the end-to-end change (at most 6 steps)."""
    raise NotImplementedError


def window_value(
    data: Breakdown,
    windows: Windows,
    *,
    aggregation: Aggregation | None,
    which: Literal["W1", "W0"],
    seg: str = "all",
) -> Fraction:
    """The value of one segment ("all" or "dim=value") over the current or the base window."""
    raise NotImplementedError


def movement(
    data: Breakdown, windows: Windows, *, metric: str, aggregation: Aggregation | None
) -> Movement:
    """The headline's base, current and change over the two windows."""
    raise NotImplementedError


def analyse(data: Breakdown, windows: Windows, header: Header) -> Analysis:
    """Run the arithmetic of the headline's kind: movement, splits, effects, funnel, series."""
    raise NotImplementedError
