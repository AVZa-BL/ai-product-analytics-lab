"""The cause table, the fits and the rivals. Reads the entries of the ledger built so far.

Everything here reads every family but `gate`; the gate entries are made from what this returns.
A fit reads only the entries that are written: a prediction whose entries are not is `cannot_say`
with the phrase that names what was not read.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from typing import Final, Literal, Protocol

from analyst_iv_diagnose.ledger import Entry, Ledger

from analyst_iv_diagnose.header import HeadlineKind
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.parameters import SHARE_FLOOR, EventKind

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
SHARE_NOT_READ: Final = "the scope's share was not read"
RETENTION_NOT_READ: Final = "retention was not read"
NEW_PLAYERS_NOT_READ: Final = "new players were not read"
# The seven phrases a cannot_say fit may carry; `none` has no phrase.
UNREAD_PHRASES: Final[tuple[str, ...]] = (
    SHARE_NOT_READ,
    RETENTION_NOT_READ,
    "the retention contrast has too few comparable cohort days",
    "the retention contrast does not exclude zero",
    "the scope is not a segment column of the retention table",
    NEW_PLAYERS_NOT_READ,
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
_CAUSE_OF_KIND: Final[Mapping[EventKind, CauseKind]] = {
    event_kind: row.kind for row in CAUSE_TABLE.values() for event_kind in row.event_kinds
}
# Each form as a whole word, in any letter case, with any white space between the words of one.
_INSTRUMENTATION: Final = re.compile(
    r"\b(?:" + "|".join(r"\s+".join(form.split()) for form in INSTRUMENTATION_WORDS) + r")\b",
    re.IGNORECASE,
)
# What a prediction reads as while the entries it needs are not written.
_NOT_READ: Final[Mapping[Predicts, str]] = {
    "segment_holds_movement": SHARE_NOT_READ,
    "rate_moves_with_movement": RETENTION_NOT_READ,
    "new_players_move_with_movement": NEW_PLAYERS_NOT_READ,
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


class _Event(Protocol):
    """What is read of a row of the change log, which no module reads yet."""

    @property
    def kind(self) -> EventKind: ...

    @property
    def text(self) -> str: ...


def cause_kind_of(event: _Event) -> CauseKind:
    """The one cause kind of a log event, from the event's kind."""
    return _CAUSE_OF_KIND[event.kind]


def admits_instrumentation(event: _Event) -> bool:
    """True when the event's text holds an instrumentation word."""
    return _INSTRUMENTATION.search(event.text) is not None


def fit(
    ledger: Ledger,
    predicts: Predicts,
    *,
    scope: str,
    event: str | None,
    headline_kind: HeadlineKind,
) -> Fit:
    """Read the entries a prediction names; one it cannot read is cannot_say with its phrase.

    `scope` is the segment as the split entries write it, `platform=iOS`. Only the shares of a
    segment are read so far: the relation of an event, the retention contrast, the installs and
    the new players are not written, and what needs them is not read.
    """
    if predicts == "none":
        return _cannot_say(predicts, scope, None)
    if event is None and predicts == "segment_holds_movement":
        return _share_of_segment(ledger, scope)
    # An event is read through its relation, which an additive headline alone has.
    if event is not None and headline_kind != "additive":
        return _cannot_say(predicts, scope, SHARE_NOT_READ)
    return _cannot_say(predicts, scope, _NOT_READ[predicts])


def _cannot_say(
    predicts: Predicts, scope: str, unread: str | None, reads: tuple[str, ...] = ()
) -> Fit:
    return Fit(
        predicts=predicts,
        state="cannot_say",
        unread=unread,
        reads=reads,
        scope=scope,
        detail=unread or "",
    )


def _share_of_segment(ledger: Ledger, scope: str) -> Fit:
    """A segment holds the movement when its share of the net change is above its share of the
    base; it does not when it moved against the net change by at least the share floor."""
    stats = _split_of(ledger, scope)
    share, base = stats.get("share_of_change"), stats.get("share_base")
    if share is None:  # under the share floor, so withheld, or no such segment
        return _cannot_say("segment_holds_movement", scope, SHARE_NOT_READ)
    reads = tuple(entry.id for entry in (share, base) if entry is not None)
    percent = Fraction(share.text)
    if percent <= -SHARE_FLOOR * 100:  # the entries are in percent, the floor is a fraction
        state: FitState = "does_not_fit"
        detail = f"{scope} moved against the net change: {share.text}% of it"
    elif base is not None and percent > Fraction(base.text):
        state = "same sign, size not read"
        detail = f"predicted by any cause confined to {scope}"
    else:  # a crossed cell has no share of the base
        return _cannot_say("segment_holds_movement", scope, SHARE_NOT_READ, reads)
    return Fit(
        predicts="segment_holds_movement",
        state=state,
        unread=None,
        reads=reads,
        scope=scope,
        detail=detail,
    )


def _split_of(ledger: Ledger, scope: str) -> dict[str, Entry]:
    """The published entries of the headline's own split of one segment in the current window,
    by statistic: the split of the base window and the split of a retention age are other series."""
    found: dict[str, Entry] = {}
    for entry in ledger:
        if family_of(entry.location) != "split" or entry.withheld:
            continue
        keys = parse(entry.location).keys
        if keys["win"] == "W1" and keys["seg"] == scope and "age" not in keys:
            found[keys["stat"]] = entry
    return found
