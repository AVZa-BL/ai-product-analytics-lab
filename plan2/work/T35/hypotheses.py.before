"""The cause table, the fits and the rivals. Reads the entries of the ledger built so far.

Everything here reads every family but `gate`; the gate entries are made from what this returns.
A fit reads only the entries that are written: a prediction whose entries are not is `cannot_say`
with the phrase that names what was not read.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.header import HeadlineKind
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.parameters import L_DAYS, MOVE_FLOOR, SHARE_FLOOR, EventKind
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
SHARE_NOT_READ: Final = "the scope's share was not read"
RETENTION_NOT_READ: Final = "retention was not read"
NEW_PLAYERS_NOT_READ: Final = "new players were not read"
UNDER_MOVE_FLOOR: Final = "installs changed by less than the move floor"
# The seven phrases a cannot_say fit may carry; `none` has no phrase.
UNREAD_PHRASES: Final[tuple[str, ...]] = (
    SHARE_NOT_READ,
    RETENTION_NOT_READ,
    "the retention contrast has too few comparable cohort days",
    "the retention contrast does not exclude zero",
    "the scope is not a segment column of the retention table",
    NEW_PLAYERS_NOT_READ,
    UNDER_MOVE_FLOOR,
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
_PAUSE: Final = re.compile(r"\b(?:" + "|".join(PAUSE_WORDS) + r")\b", re.IGNORECASE)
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


def cause_kind_of(event: Event) -> CauseKind:
    """The one cause kind of a log event, from the event's kind."""
    return _CAUSE_OF_KIND[event.kind]


def admits_instrumentation(event: Event) -> bool:
    """True when the event's text holds an instrumentation word."""
    return _INSTRUMENTATION.search(event.text) is not None


def pauses(event: Event) -> bool:
    """True when the event's text holds a pause word."""
    return _PAUSE.search(event.text) is not None


def distinguishing(kind: CauseKind) -> tuple[Predicts, ...]:
    """The predictions of a cause kind that tell it from another: its own but the share of the
    segment, which any cause confined to the scope predicts, and `none`."""
    return tuple(
        predicts
        for predicts in CAUSE_TABLE[kind].predicts
        if predicts not in ("segment_holds_movement", "none")
    )


def relation_of(ledger: Ledger, ev: str) -> dict[str, Entry]:
    """The entries of the relation of one event in the current window, by statistic; none for an
    event that has no relation (a headline that is not additive, a day pair, a scope that matches
    no cell of the breakdown)."""
    found: dict[str, Entry] = {}
    for entry in ledger:
        if family_of(entry.location) != "relation":
            continue
        keys = parse(entry.location).keys
        if keys["ev"] == ev and keys["win"] == "W1":
            found[keys["stat"]] = entry
    return found


def fit_reading(read: Fit) -> str:
    """The state of a fit and, in brackets, what the entries read or the phrase that names what
    was not read."""
    return read.state + (f" ({read.detail})" if read.detail else "")


def fit_words(read: Fit) -> str:
    """A fit as the gate line and the named-cause row say it: the prediction, then its reading."""
    return f"{read.predicts} {fit_reading(read)}"


def fit(
    ledger: Ledger,
    predicts: Predicts,
    *,
    scope: str,
    event: str | None,
    headline_kind: HeadlineKind,
) -> Fit:
    """Read the entries a prediction names; one it cannot read is cannot_say with its phrase.

    `scope` is the segment as the split entries write it, `platform=iOS`. Only the shares are read
    so far, those of a segment and those of an event's relation: the retention contrast, the
    installs and the new players are not written, and what needs them is not read.
    """
    if predicts == "none":
        return _cannot_say(predicts, scope, None)
    # An event is read through its relation, which an additive headline alone has.
    if event is not None and headline_kind != "additive":
        return _cannot_say(predicts, scope, SHARE_NOT_READ)
    if predicts == "segment_holds_movement":
        if event is None:
            found, share, base = _split_of(ledger, scope), "share_of_change", "share_base"
            moved = True  # a segment has no scope_moved: its share is all there is to read
        else:
            found, share, base = relation_of(ledger, event), "scope_share", "scope_share_base"
            reading = found.get("scope_moved")
            moved = reading is not None and reading.text == "yes"
        return _read_share(
            scope, _published(found.get(share)), _published(found.get(base)), moved=moved
        )
    if predicts == "new_players_move_with_movement":
        return _read_new_players(ledger, scope)
    return _cannot_say(predicts, scope, _NOT_READ[predicts])


def fits_of_event(ledger: Ledger, event: Event, *, headline_kind: HeadlineKind) -> tuple[Fit, ...]:
    """The fit of every prediction the event's cause kind allows, but `none`, which is never read.

    The scope is the event's own. An event that has no relation entries has no share to read, and
    nothing of it is read."""
    return tuple(
        _fit_of(ledger, event, predicts, headline_kind)
        for predicts in CAUSE_TABLE[cause_kind_of(event)].predicts
        if predicts != "none"
    )


def rivals(ledger: Ledger, event: Event, events: tuple[Event, ...]) -> tuple[Rival, ...]:
    """The other causes of the movement in the candidate window of an event: acquisition first,
    which no log lists, then each other event of another cause kind that meets the days from L
    before the event's onset to the onset, in log order, once for each prediction that tells its
    cause kind from the event's. They are read for an additive headline."""
    own = cause_kind_of(event)
    found = [
        Rival(
            ev="acquisition",
            cause_kind="acquisition",
            predicts=predicts,
            fit=_fit_of(ledger, event, predicts, "additive", rival=True),
            sources=CAUSE_TABLE["acquisition"].read_sources,
        )
        for predicts in distinguishing("acquisition")
    ]
    try:
        onset = date.fromisoformat(relation_of(ledger, event.id)["onset"].text)
    except (KeyError, ValueError):  # no onset, or one that is not located
        return tuple(found)
    for other in events:
        kind = cause_kind_of(other)
        near = other.start <= onset and other.end >= onset - timedelta(days=L_DAYS)
        if other.id == event.id or kind == own or not near:
            continue
        found += [
            Rival(
                ev=other.id,
                cause_kind=kind,
                predicts=predicts,
                fit=_fit_of(ledger, other, predicts, "additive"),
                sources=CAUSE_TABLE[kind].read_sources,
            )
            for predicts in distinguishing(kind)
        ]
    return tuple(found)


def _fit_of(
    ledger: Ledger,
    event: Event,
    predicts: Predicts,
    headline_kind: HeadlineKind,
    *,
    rival: bool = False,
) -> Fit:
    """The fit of one prediction of an event; acquisition, as the rival of the event, is read in
    the event's scope and is no event of the log."""
    scope = event.scope.text()
    related = relation_of(ledger, event.id)
    moved = related.get("scope_moved")
    if not rival and (moved is None or moved.withheld):  # nothing of an event is read without it
        return _cannot_say(predicts, scope, SHARE_NOT_READ)
    return fit(
        ledger,
        predicts,
        scope=scope,
        event=None if rival else event.id,
        headline_kind=headline_kind,
    )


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


def _published(entry: Entry | None) -> Entry | None:
    """The entry when it has a text: a share under its floor, a change from no new players and an
    entry that a failed check withheld have none."""
    return entry if entry is not None and entry.text else None


def _read_share(scope: str, share: Entry | None, base: Entry | None, *, moved: bool) -> Fit:
    """A segment holds the movement when its share of the net change is above its share of the
    base, and for an event only when its scope moved with the net change (`moved`); it does not
    when it moved against the net change by at least the share floor."""
    if share is None:  # under the share floor, so withheld, or no such segment
        return _cannot_say("segment_holds_movement", scope, SHARE_NOT_READ)
    reads = tuple(entry.id for entry in (share, base) if entry is not None)
    percent = Fraction(share.text)
    if percent <= -SHARE_FLOOR * 100:  # the entries are in percent, the floor is a fraction
        state: FitState = "does_not_fit"
        detail = f"{scope} moved against the net change: {share.text}% of it"
    elif moved and base is not None and percent > Fraction(base.text):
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


# The entries the fit of the new players reads, by the name it gives them: the percent that is
# printed, the two counts it is made from, and the headline's own percent.
_NEW_PLAYERS: Final = {
    ("lifecycle", "new_change_pct"): "change",
    ("lifecycle", "new"): "new",
    ("lifecycle", "new_previous"): "previous",
    ("movement", "change_pct"): "moved",
}


def _read_new_players(ledger: Ledger, scope: str) -> Fit:
    """New players move with the movement when the new players of the current window changed, from
    the previous transition, by at least the move floor in the direction of the headline. The
    floor is decided on the two counts, which are exact, not on the percent printed from them,
    which is rounded: a fall of 9.996% is printed -10.00 and is under the floor. The players file
    has no segment, so only the whole is read."""
    predicts: Predicts = "new_players_move_with_movement"
    found: dict[str, Entry | None] = dict.fromkeys(_NEW_PLAYERS.values())
    for entry in ledger if scope == "all" else ():
        family = family_of(entry.location)
        if family not in ("lifecycle", "movement"):
            continue
        keys = parse(entry.location).keys
        if keys["win"] != "W1" or keys["seg"] != "all":
            continue
        if role := _NEW_PLAYERS.get((family, keys["stat"])):
            found[role] = _published(entry)
    change, new, previous, moved = found.values()
    if change is None or new is None or previous is None or moved is None:
        return _cannot_say(predicts, scope, NEW_PLAYERS_NOT_READ)
    reads = (change.id, new.id, previous.id, moved.id)
    difference = Fraction(new.text) - Fraction(previous.text)
    if abs(difference) < MOVE_FLOOR * Fraction(previous.text):
        return _cannot_say(predicts, scope, UNDER_MOVE_FLOOR, reads)
    return Fit(
        predicts=predicts,
        state="fits" if difference * Fraction(moved.text) > 0 else "does_not_fit",
        unread=None,
        reads=reads,
        scope=scope,
        detail=f"new players changed by {change.text}% against the previous transition",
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
