"""What code decides may be said: checks, ranges, blockers, the premise state, the allowed
actions, the seven conditions and the `gate` entries.

Check states are read from the `check` entries of the ledger, never passed in.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.hypotheses import Fit, Rival
from analyst_iv_diagnose.ledger import Fact, Ledger
from analyst_iv_diagnose.quality import Check
from analyst_iv_diagnose.rank import Position
from analyst_iv_diagnose.readers.changelog import Event

Action = Literal[
    "provide_data",
    "rerun_when_complete",
    "fix_tracking",
    "monitor",
    "investigate",
    "run_check",
    "product_action",
]
ACTIONS: Final[tuple[Action, ...]] = (
    "provide_data",
    "rerun_when_complete",
    "fix_tracking",
    "monitor",
    "investigate",
    "run_check",
    "product_action",
)
# When each action is allowed, as the words the contract uses.
ACTION_RULES: Final[Mapping[Action, str]] = {
    "provide_data": (
        "`n` below `n_min`, `p_min` above `p_reference`, or a not_checkable check that an input "
        "would clear"
    ),
    "rerun_when_complete": "`partial_window` failed",
    "fix_tracking": (
        "`rows_complete`, `parts_sum_to_total` or `players_tie_out` failed, or "
        "`definition_or_tracking_change` failed"
    ),
    "monitor": "the headline is `within` and no check failed",
    "investigate": (
        "no check that withholds failed; the headline is `beyond_all`; after "
        "`definition_or_tracking_change` failed, only `instrumentation_audit` and `read_source`; "
        "below `n_min`, only `split_by`"
    ),
    "run_check": "the seven conditions for the declared event",
    "product_action": (
        "the seven conditions for the declared event; the cause kind of the event has a product "
        "test"
    ),
}

BlockerCode = Literal[
    "check_failed",
    "check_not_checkable",
    "history_short",
    "five_percent_unreachable",
    "base_window_unusual",
    "reversal",
    "no_change_log",
    "relations_not_computed",
    "onset_not_located",
    "log_coverage",
    "overlaps",
    "experiment_ramp_overlaps",
    "new_players_not_read",
    "contrast_not_comparable",
    "cells_not_observable",
    "segment_sum_failed",
    "identities_failed",
    "shares_withheld",
    "no_segment_above_floor",
    "segments_outside_top",
    "lifecycle_basis",
    "time_of_year",
    "retention_no_history",
]
BLOCKER_CODES: Final[tuple[BlockerCode, ...]] = (
    "check_failed",
    "check_not_checkable",
    "history_short",
    "five_percent_unreachable",
    "base_window_unusual",
    "reversal",
    "no_change_log",
    "relations_not_computed",
    "onset_not_located",
    "log_coverage",
    "overlaps",
    "experiment_ramp_overlaps",
    "new_players_not_read",
    "contrast_not_comparable",
    "cells_not_observable",
    "segment_sum_failed",
    "identities_failed",
    "shares_withheld",
    "no_segment_above_floor",
    "segments_outside_top",
    "lifecycle_basis",
    "time_of_year",
    "retention_no_history",
)

# Each blocker code to (the text, with <placeholders> that code fills; the input that clears it).
TABLE_NOT_SHOWN: Final[Mapping[BlockerCode, tuple[str, str]]] = {
    "check_failed": (
        "the check <short name> failed: <reason>",
        "the corrected input",
    ),
    "check_not_checkable": (
        "the check <short name> could not be run: <reason>",
        "the input in the check's entry",
    ),
    "history_short": (
        "the headline has <n> earlier changes; fewer than <n_min> cannot be judged: history too "
        "short",
        "more earlier periods",
    ),
    "five_percent_unreachable": (
        "a 5% level needs 19 earlier changes and there are <n>",
        "19 earlier changes",
    ),
    "base_window_unusual": (
        "the base window is beyond all <n> earlier changes of its own",
        "a current window after the break: `--current` and `--base` moved by whole weeks "
        "(another base is out of version 1)",
    ),
    "reversal": (
        "<dimension>: the overall rate moves against the rate of every segment: "
        "read the splits as marginal",
        "none: a reading rule, the splits are marginal",
    ),
    "no_change_log": (
        "no change log was given and the headline is beyond all earlier changes",
        "`--changelog`",
    ),
    "relations_not_computed": (
        "a change log is given, but relations, the gate and product actions need an additive "
        "headline on 7-day windows",
        "none: relations, the gate and product actions need an additive headline on 7-day windows",
    ),
    "onset_not_located": (
        "the onset of <series> is not located: the move began on or just before the base "
        "window's first day",
        "`--current` and `--base` moved so that the base window starts before the fall",
    ),
    "log_coverage": (
        "The change log lists <N> events from <D1> to <D2>; it may be incomplete: a cause that "
        "is not logged cannot be found, and an event that precedes the movement is a filter "
        "result, not a finding.",
        "none: a standing caveat",
    ),
    "overlaps": (
        "<ev> has <overlaps> other events within <L> days of the onset, <overlaps_in_scope> in "
        "its scope",
        "none: the log's own completeness",
    ),
    "experiment_ramp_overlaps": (
        "<ev> (experiment_ramp) overlaps the onset",
        "its readout (`read_source experiment_readout`)",
    ),
    "new_players_not_read": (
        "new players were not read: the prediction new_players_move_with_movement is cannot_say",
        "a retention table (any cohort grain), or a players file on single-day windows",
    ),
    "contrast_not_comparable": (
        "<ev> has no retention contrast: fewer than <contrast_min_days> comparable cohort days "
        "a side",
        "retention cohorts for 7 days before and 7 days from the event's start, whole weeks",
    ),
    "cells_not_observable": (
        "<n> retention cells are not yet observable or provisional",
        "wait, or `retention.lag_days`",
    ),
    "segment_sum_failed": (
        "the rows of <dimension> do not add to the all row",
        "a corrected export",
    ),
    "identities_failed": (
        "a lifecycle identity fails",
        "a corrected players file",
    ),
    "shares_withheld": (
        "the shares of <dimension> are withheld: the net change is small against the gross "
        "movements",
        "none: a reading rule",
    ),
    "no_segment_above_floor": (
        "no segment of <dimension> reaches the share floor",
        'none: "no single segment accounts for the change"',
    ),
    "segments_outside_top": (
        "<dimension> has <v> values; <v - top_segments> are outside the top <top_segments>",
        "none: the printed table holds every row",
    ),
    "lifecycle_basis": (
        "lifecycle is not offered on this basis",
        "single-day windows or a weekly distinct headline",
    ),
    "time_of_year": (
        "time of year was not assessed",
        "not assessed: no annual seasonality or holiday model",
    ),
    "retention_no_history": (
        "the retention range cannot be judged: fewer than <n_min + 2> observable windows",
        "earlier cohorts at the declared age",
    ),
}

# The seven conditions of the gate, in order; the line printed for an event adds its readings.
CONDITION_TEXTS: Final[tuple[str, ...]] = (
    "No data check failed (a not_checkable one is named in the sentence, cited through "
    "`gate.unread`)",
    "The move is outside the usual range with the history an action needs",
    "The split concentrates in the event's scope",
    "The event precedes the onset within L days and the onset is located",
    "The overlapping events are stated, the coverage caveat is printed and, when the rival "
    "fits, the installs are stated",
    "None of the fits of every `predicts` that the event's cause kind allows is `does_not_fit`; "
    "each `cannot_say` but `none` is named in the sentence by its unread phrase",
    "No rival has a distinguishing prediction whose fit is not `does_not_fit`, unless an "
    "`investigate` sentence for that rival comes earlier in the report",
)


@dataclass(frozen=True, kw_only=True)
class Blocker:
    """Something code cannot read, with the input that would clear it."""

    code: BlockerCode
    text: str  # the template of TABLE_NOT_SHOWN with its placeholders filled
    clears: str  # "none: a reading rule" is a valid value
    where: str = ""  # the check, event, series or dimension it is about; "" for a standing one


@dataclass(frozen=True, kw_only=True)
class RangeView:
    """What the gates read of the headline's `range` entries."""

    position: Position
    n: int
    p_min: Fraction | None
    base_position: Position  # the base window's own rank
    base_window_unusual: bool


@dataclass(frozen=True, kw_only=True)
class Condition:
    """One of the seven conditions for one event."""

    number: int  # 1..7
    state: Literal["pass", "FAIL", "sentence", "order"]  # 5 is a sentence, 7 an order property
    text: str  # the reading printed after the state


@dataclass(frozen=True, kw_only=True)
class EventGate:
    """The gate of one logged event."""

    ev: str
    conditions: tuple[Condition, ...]  # 1..7
    state: str  # the words of `gate.state`
    open: bool  # conditions 1 to 4 and 6 hold and the cause kind has a product test
    rivals: tuple[Rival, ...]
    fits: tuple[Fit, ...]
    unread: tuple[str, ...]  # the not_checkable checks by short name, then the unread phrases
    line: str  # the gate line as printed before the draft


@dataclass(frozen=True, kw_only=True)
class Gates:
    """Everything the model may and may not say, decided by code."""

    checks: tuple[Check, ...]  # rebuilt from the `check` entries, never passed in
    range: RangeView
    blockers: tuple[Blocker, ...]
    premise_state: Literal["none", "no brief", "read"]
    actions: tuple[Action, ...]  # the actions the gates allow this run
    events: tuple[EventGate, ...]  # one per logged event; () without a log


def compute_gates(
    ledger: Ledger, *, header: Header, events: tuple[Event, ...], has_brief: bool
) -> Gates:
    """Read every family but `gate` from the ledger; recomputed after any ledger edit."""
    raise NotImplementedError


def gate_facts(gates: Gates) -> tuple[Fact, ...]:
    """Three `gate` entries per event (state, rival, unread), appended with Ledger.extended."""
    raise NotImplementedError


def allowed_actions(gates: Gates) -> tuple[Action, ...]:
    """The actions the ranges, the checks and the event gates allow, in ACTIONS order."""
    raise NotImplementedError


def offered_events(gates: Gates) -> tuple[str, ...]:
    """The ids of the events whose `gate.state` is open."""
    raise NotImplementedError


def statement(gates: Gates) -> list[str]:
    """The gate statement of the prompt and of the report, from the one object."""
    raise NotImplementedError


def blockers_printed(gates: Gates) -> tuple[Blocker, ...]:
    """The blockers whose lines the final text must hold, in the order of BLOCKER_CODES."""
    raise NotImplementedError
