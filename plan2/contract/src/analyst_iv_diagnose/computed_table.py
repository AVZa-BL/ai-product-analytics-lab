"""Typed results to `Fact`s, in the fixed order of the families, with withholding and top cuts.

The one place a result becomes an entry. Ids are assigned by the Ledger, never typed in code;
code finds an entry by its location.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from fractions import Fraction
from typing import Final

from analyst_iv_diagnose.cohorts import ContrastResult, InstallsResult, RetentionCell
from analyst_iv_diagnose.decompose import (
    AdditiveSplit,
    FunnelStep,
    Movement,
    RatioSplit,
    TotalEffects,
)
from analyst_iv_diagnose.events import Candidates, Coverage, Relation
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.ledger import Fact, Ledger
from analyst_iv_diagnose.lifecycle import Transition
from analyst_iv_diagnose.parameters import EntryClass
from analyst_iv_diagnose.periods import Windows
from analyst_iv_diagnose.premise import Premise
from analyst_iv_diagnose.quality import Check
from analyst_iv_diagnose.rank import SeriesRange
from analyst_iv_diagnose.readers.changelog import Event

FILE: Final[str] = "analyst-iv-diagnose"  # the `file` of every computed entry


@dataclass(frozen=True, kw_only=True)
class Computed:
    """Every typed result of one run. The fields of the later families default to empty."""

    header: Header
    windows: Windows
    checks: tuple[Check, ...]
    movements: tuple[Movement, ...] = ()  # the headline's, then the other metric's at each age
    additive: tuple[AdditiveSplit, ...] = ()
    ratio: tuple[RatioSplit, ...] = ()
    total_effects: TotalEffects | None = None
    funnel: tuple[FunnelStep, ...] = ()
    daily: Mapping[str, Mapping[date, Fraction]] = field(default_factory=dict)  # "all", "dim=value"
    # The range entry sets beyond the total's pair: the log's scopes, the retention totals.
    ranges: tuple[SeriesRange, ...] = ()
    premise: Premise | None = None
    events: tuple[Event, ...] = ()
    relations: tuple[Relation, ...] = ()
    candidates: tuple[Candidates, ...] = ()
    coverage: Coverage | None = None
    lifecycle: tuple[Transition, Transition] | None = None
    retention: tuple[RetentionCell, ...] = ()
    installs: tuple[InstallsResult, ...] = ()
    contrasts: tuple[ContrastResult, ...] = ()


def number_fact(location: str, klass: EntryClass, value: Fraction | int | float) -> Fact:
    """A fact whose text, value and unit are those of the class; rounded half up once, here."""
    raise NotImplementedError


def words_fact(location: str, text: str) -> Fact:
    """A fact of class `words`: a date, a phrase, `yes` or `no`."""
    raise NotImplementedError


def label_of(location: str, *, windows: Windows) -> str:
    """The label: metric, segment, window in words, age, event and stat with its unit."""
    raise NotImplementedError


def total_ranges(computed: Computed) -> tuple[SeriesRange, ...]:
    """The range of the total for the current and the base window, from its daily series."""
    raise NotImplementedError


def facts(computed: Computed) -> tuple[Fact, ...]:
    """Every family but `gate`, in the family order; the ranges of the total and the looks too."""
    raise NotImplementedError


def withheld_ids(ledger: Ledger, computed: Computed) -> tuple[str, ...]:
    """The ids of the entries a failed check or a share floor withholds."""
    raise NotImplementedError


def top_cut[T](rows: Sequence[T], top: int) -> tuple[tuple[T, ...], int]:
    """The largest `top` rows and how many fall into `(other)`; rows are ranked already."""
    raise NotImplementedError
