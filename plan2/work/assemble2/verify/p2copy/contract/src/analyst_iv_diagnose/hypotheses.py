"""The cause table, the fits and the rivals. Reads the entries of the ledger built so far.

Everything here reads every family but `gate`; the gate entries are made from what this returns.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final, Literal

from analyst_iv_diagnose.header import HeadlineKind
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.parameters import EventKind
from analyst_iv_diagnose.readers.changelog import Event

CauseKind = Literal[
    "release_content",
    "acquisition",
    "campaign",
    "holiday",
    "instrumentation",
    "other_external",
]
Predicts = Literal[
    "segment_holds_movement",
    "rate_moves_with_movement",
    "new_players_move_with_movement",
    "none",
]
FitState = Literal["fits", "same sign, size not read", "does_not_fit", "cannot_say"]

CAUSE_KINDS: Final[tuple[CauseKind, ...]] = (
    "release_content",
    "acquisition",
    "campaign",
    "holiday",
    "instrumentation",
    "other_external",
)
PREDICTS: Final[tuple[Predicts, ...]] = (
    "segment_holds_movement",
    "rate_moves_with_movement",
    "new_players_move_with_movement",
    "none",
)
FIT_STATES: Final[tuple[FitState, ...]] = (
    "fits",
    "same sign, size not read",
    "does_not_fit",
    "cannot_say",
)
# The product tests a run_check may name; the other checks are investigations.
PRODUCT_CHECKS: Final[tuple[str, ...]] = ("rollback", "pause", "holdout", "ramp", "experiment")
# The seven phrases a cannot_say fit may carry; `none` has no phrase.
UNREAD_PHRASES: Final[tuple[str, ...]] = (
    "the scope's share was not read",
    "retention was not read",
    "the retention contrast has too few comparable cohort days",
    "the retention contrast does not exclude zero",
    "the scope is not a segment column of the retention table",
    "new players were not read",
    "installs changed by less than the move floor",
)
# A campaign whose text holds one of these is offered no product test.
PAUSE_WORDS: Final[tuple[str, ...]] = (
    "pause",
    "paused",
    "stop",
    "stopped",
    "halt",
    "halted",
    "suspend",
    "suspended",
)
# The instrumentation class of the closed-world lemma table: an event whose text holds one also
# admits hypotheses of cause kind instrumentation.
INSTRUMENTATION_WORDS: Final[tuple[str, ...]] = (
    "SDK",
    "SDKs",
    "tracking change",
    "tracking changes",
    "logging",
    "bug",
    "bugs",
    "bot",
    "bots",
    "telemetry",
    "definition change",
    "definition changes",
)


@dataclass(frozen=True, kw_only=True)
class CauseRow:
    """One row of the cause table: what a cause kind may declare and test.

    A free-text action is allowed only where `product_checks` is not empty.
    """

    kind: CauseKind
    event_kinds: tuple[EventKind, ...]  # () for acquisition: outside the log
    predicts: tuple[Predicts, ...]
    split_by: bool  # `split_by <dimension>` is an allowed investigation
    read_sources: tuple[str, ...]
    audit_sources: tuple[str, ...]
    break_location_by_age: bool
    product_checks: Mapping[str, tuple[EventKind, ...]]  # check -> the event kinds it may test


CAUSE_TABLE: Final[Mapping[CauseKind, CauseRow]] = {
    "release_content": CauseRow(
        kind="release_content",
        event_kinds=("release", "experiment_ramp"),
        predicts=("segment_holds_movement", "rate_moves_with_movement", "none"),
        split_by=True,
        read_sources=("release_notes", "sdk_changelog"),
        audit_sources=(),
        break_location_by_age=True,
        product_checks={
            "rollback": ("release", "experiment_ramp"),
            "holdout": ("release", "experiment_ramp"),
            "ramp": ("release", "experiment_ramp"),
            "experiment": ("release", "experiment_ramp"),
            "pause": ("release",),
        },
    ),
    "acquisition": CauseRow(
        kind="acquisition",
        event_kinds=(),
        predicts=("new_players_move_with_movement", "segment_holds_movement", "none"),
        split_by=True,
        read_sources=("acquisition_calendar", "marketing_calendar", "store_listing_history"),
        audit_sources=(),
        break_location_by_age=True,
        product_checks={},
    ),
    "campaign": CauseRow(
        kind="campaign",
        event_kinds=("campaign",),
        predicts=("segment_holds_movement", "new_players_move_with_movement", "none"),
        split_by=True,
        read_sources=("marketing_calendar",),
        audit_sources=(),
        break_location_by_age=True,
        product_checks={"pause": ("campaign",)},  # only without a pause word and a fitting rival
    ),
    "holiday": CauseRow(
        kind="holiday",
        event_kinds=("holiday",),
        predicts=("segment_holds_movement", "none"),
        split_by=False,
        read_sources=("holiday_calendar",),
        audit_sources=(),
        break_location_by_age=True,
        product_checks={},
    ),
    "instrumentation": CauseRow(
        kind="instrumentation",
        event_kinds=("tracking_change", "definition_change"),
        predicts=("none",),
        split_by=False,
        read_sources=("tracking_plan", "sdk_changelog"),
        audit_sources=("sdk_changelog", "server_logs", "tracking_plan"),
        break_location_by_age=False,
        product_checks={},
    ),
    "other_external": CauseRow(
        kind="other_external",
        event_kinds=("incident",),
        predicts=("segment_holds_movement", "none"),
        split_by=True,
        read_sources=("incident_log", "experiment_readout"),
        audit_sources=(),
        break_location_by_age=True,
        product_checks={},
    ),
}


@dataclass(frozen=True, kw_only=True)
class Fit:
    """What code finds when it reads the entries a prediction names."""

    predicts: Predicts
    state: FitState
    unread: str | None  # one of UNREAD_PHRASES when the state is cannot_say, else None
    reads: tuple[str, ...]  # ledger ids the fit read
    scope: str  # the event's relation segment, else the declared segment
    detail: str  # the words printed in the fit line; every figure comes from the entries


@dataclass(frozen=True, kw_only=True)
class Rival:
    """Another cause that could account for the movement in the candidate window."""

    ev: str  # "acquisition" or the id of an event of another cause kind
    cause_kind: CauseKind
    predicts: Predicts  # the distinguishing prediction
    fit: Fit
    sources: tuple[str, ...]  # the read_sources that discharge it


def cause_kind_of(event: Event) -> CauseKind:
    """The one cause kind of a log event, from the event's kind."""
    raise NotImplementedError


def admits_instrumentation(event: Event) -> bool:
    """True when the event's text holds an instrumentation word."""
    raise NotImplementedError


def fit(
    ledger: Ledger,
    predicts: Predicts,
    *,
    scope: str,
    event: str | None,
    headline_kind: HeadlineKind,
) -> Fit:
    """Read the entries a prediction names; one it cannot read is cannot_say with its phrase."""
    raise NotImplementedError


def fits_of_event(ledger: Ledger, event: Event, *, headline_kind: HeadlineKind) -> tuple[Fit, ...]:
    """The fit of every prediction the event's cause kind allows."""
    raise NotImplementedError


def rivals(ledger: Ledger, event: Event, events: tuple[Event, ...]) -> tuple[Rival, ...]:
    """Acquisition first, then each other event of another cause kind in the candidate window."""
    raise NotImplementedError


def distinguishing(kind: CauseKind) -> tuple[Predicts, ...]:
    """The kind's predictions but segment_holds_movement and none."""
    raise NotImplementedError
