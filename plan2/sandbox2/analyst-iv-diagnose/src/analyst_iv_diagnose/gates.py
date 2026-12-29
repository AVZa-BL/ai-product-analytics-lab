"""What code decides may be said: checks, ranges, blockers, the premise state, the allowed
actions, the seven conditions and the `gate` entries.

Check states are read from the `check` entries of the ledger, never passed in.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Final, Literal, cast

from analyst_iv_diagnose import hypotheses
from analyst_iv_diagnose.computed_table import words_fact
from analyst_iv_diagnose.events import coverage
from analyst_iv_diagnose.header import Header, HeadlineKind
from analyst_iv_diagnose.hypotheses import CAUSE_TABLE, Fit, Rival, cause_kind_of, relation_of
from analyst_iv_diagnose.ledger import Entry, Fact, Ledger
from analyst_iv_diagnose.lifecycle import lifecycle_offered
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.parameters import (
    CONTRAST_MIN_DAYS,
    L_DAYS,
    N_MIN,
    P_MIN_ACT,
    P_REFERENCE,
    TOP_SEGMENTS,
)
from analyst_iv_diagnose.quality import (
    CHECK_NAMES,
    NO_PLAYERS_FILE,
    SHORT_NAMES,
    WITHHOLDS,
    Check,
    CheckName,
    CheckState,
)
from analyst_iv_diagnose.rank import Position
from analyst_iv_diagnose.readers.changelog import Event, Scope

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
# When each action is allowed.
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

# The reading rule of a reversal, as the blocker states it and as the tables print it.
REVERSAL_READING: Final[str] = (
    "the overall rate moves against the rate of every segment: read the splits as marginal"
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
        f"<dimension>: {REVERSAL_READING}",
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
# The words of `gate.state` that no condition gives, and the reasons of the conditions that code
# decides before the draft (the number of days is L).
STATE_RELATIONS: Final = "closed: relations are computed for additive headlines"
STATE_DAY_PAIR: Final = "closed: no onset on a day pair"
STATE_OPEN_TAIL: Final = "; a product action only after condition 7 is met"
_STATE_NO_TEST: Final = "closed: the cause kind {} has no product test (9.1)"
_STATE_NO_CAMPAIGN_TEST: Final = "closed: the campaign has no product test (9.1)"
_REASONS: Final[Mapping[int, str]] = {
    1: "a data check failed",
    2: "the move is not outside the usual range with the history an action needs",
    3: "the scope did not move with the net change",
}
_NOT_LOCATED: Final = "the onset is not located"
_NOT_BEFORE: Final = f"the event does not precede the onset within {L_DAYS} days"
_RIVAL_NOT_COMPUTED: Final = "acquisition: not computed"
_RIVAL_NOT_READ: Final = "acquisition: not read"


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
    line: str  # the line of the prompt: id, kind and state, in the words of code alone
    # What the printed gate line says of the event, which is the log's own words, and the words of
    # `gate.rival`; the line above holds none of the first three.
    kind: str = ""
    name: str = ""
    scope: str = ""
    rival: str = ""


@dataclass(frozen=True, kw_only=True)
class Gates:
    """Everything the model may and may not say, decided by code."""

    checks: tuple[Check, ...]  # rebuilt from the `check` entries, never passed in
    range: RangeView
    blockers: tuple[Blocker, ...]
    premise_state: Literal["none", "no brief", "read"]
    actions: tuple[Action, ...]  # the actions the gates allow this run
    events: tuple[EventGate, ...]  # one per logged event; () without a log


# What a `check.state` entry reads: `passed`, or the state, the reason and the input that would
# make it checkable. A reason may hold a line break (it quotes a cell of the table).
_CHECK_TEXT: Final = re.compile(
    r"passed|(failed|not_checkable): (.*); checkable with: (.*)", re.DOTALL
)


def compute_gates(
    ledger: Ledger, *, header: Header, events: tuple[Event, ...], has_brief: bool
) -> Gates:
    """Read every family but `gate` from the ledger; recomputed after any ledger edit."""
    checks = _checks(ledger)
    view, range_blockers = _range(ledger, header, has_log=bool(events))
    event_gates = _event_gates(ledger, header, events, checks, view)
    found = [
        *_check_blockers(checks),
        *range_blockers,
        *_dimension_blockers(ledger),
        *_retention_blockers(ledger),
        *_log_blockers(ledger, header, events),
        *_contrast_blockers(ledger, header, events),
        *_lifecycle_blockers(ledger, header, checks),
        *_new_players_blocker(event_gates),
        _blocker("time_of_year"),
    ]
    gates = Gates(
        checks=checks,
        range=view,
        # the codes in their order, the instances of one code in the order they were found
        blockers=tuple(sorted(found, key=lambda blocker: BLOCKER_CODES.index(blocker.code))),
        premise_state=_premise_state(ledger, has_brief),
        actions=(),  # read from the rest of the gates, below
        events=event_gates,
    )
    return replace(gates, actions=allowed_actions(gates))


def gate_facts(gates: Gates) -> tuple[Fact, ...]:
    """Three `gate` entries per event (state, rival, unread), appended with Ledger.extended."""
    return tuple(
        words_fact(make("gate", ev=gate.ev, stat=stat), text)
        for gate in gates.events
        for stat, text in (
            ("state", gate.state),
            ("rival", gate.rival),
            ("unread", ", ".join(gate.unread) or "nothing"),
        )
    )


def allowed_actions(gates: Gates) -> tuple[Action, ...]:
    """The actions the ranges, the checks and the event gates allow, in ACTIONS order."""
    allowed: set[Action] = {check.action for check in gates.checks if check.action}
    if any(check.state == "not_checkable" for check in gates.checks):
        allowed.add("provide_data")
    view = gates.range
    if view.p_min is not None:  # a range that no entry says (a withheld one) allows nothing more
        if view.p_min > P_REFERENCE:  # n below n_min gives a p_min of 1/4 or more: also here
            allowed.add("provide_data")
        held_back = any(check.withholds for check in gates.checks)
        if view.position in ("beyond_all", "cannot_be_judged") and not held_back:
            allowed.add("investigate")  # below n_min only a split of the series is typed
        failed = any(check.state == "failed" for check in gates.checks)
        if view.position == "within" and not failed:
            allowed.add("monitor")
    if offered_events(gates):
        allowed |= {"run_check", "product_action"}
    return tuple(action for action in ACTIONS if action in allowed)


def offered_events(gates: Gates) -> tuple[str, ...]:
    """The ids of the events whose `gate.state` is open."""
    return tuple(event.ev for event in gates.events if event.open)


def statement(gates: Gates) -> list[str]:
    """The gate statement of the prompt and of the report, from the one object."""
    view = gates.range
    if view.p_min is None:
        usual = "not read"
    else:
        usual = (
            f"{view.position}, n {view.n}, p_min {view.p_min:.4f}; base window {view.base_position}"
        )
    return [
        *(f"{SHORT_NAMES[check.name]}: {check.state}" for check in gates.checks),
        f"usual range: {usual}",
        f"blockers: {_listed(dict.fromkeys(b.code for b in blockers_printed(gates)))}",
        f"actions allowed: {_listed(gates.actions)}",
        f"events offered: {_listed(offered_events(gates))}",
        *(event.line for event in gates.events),
    ]


def _listed(words: Iterable[str]) -> str:
    return ", ".join(words) or "none"


def blockers_printed(gates: Gates) -> tuple[Blocker, ...]:
    """The blockers whose lines the final text must hold, in the order of BLOCKER_CODES."""
    return gates.blockers


def _checks(ledger: Ledger) -> tuple[Check, ...]:
    """The checks as the entries say them, in CHECK_NAMES order."""
    entries = {entry.location: entry for entry in ledger}
    checks = []
    for name in CHECK_NAMES:
        entry = entries.get(make("check", name=name, stat="state"))
        if entry is None:  # a gate that cannot see a check must not read as clear
            raise ValueError(f"the ledger has no entry for the check {name}")
        checks.append(_check_of(name, entry.text))
    return tuple(checks)


def _check_of(name: CheckName, text: str) -> Check:
    found = _CHECK_TEXT.fullmatch(text)
    if found is None:
        raise ValueError(
            f"the entry of the check {name} reads {text!r}: expected passed, or failed or"
            " not_checkable with a reason and the input that would make it checkable"
        )
    word, reason, needs = found.groups()
    if word is None:
        return Check(name=name, state="passed", reason="", needs="", withholds=(), action=None)
    state: CheckState = "failed" if word == "failed" else "not_checkable"
    failed = state == "failed"
    return Check(
        name=name,
        state=state,
        reason=reason,
        needs=needs,
        withholds=WITHHOLDS[name].families if failed else (),
        action=WITHHOLDS[name].action if failed else None,
    )


def _blocker(
    code: BlockerCode,
    where: str = "",
    fill: Mapping[str, str] | None = None,
    clears: str | None = None,
) -> Blocker:
    """The blocker of a code: its text with the placeholders filled, and the input that clears it
    (the table's, or the one given)."""
    text, clearing = TABLE_NOT_SHOWN[code]
    for placeholder, value in (fill or {}).items():
        text = text.replace(f"<{placeholder}>", value)
    return Blocker(code=code, text=text, clears=clears or clearing, where=where)


def _check_blockers(checks: tuple[Check, ...]) -> list[Blocker]:
    found = []
    for check in checks:
        fill = {"short name": SHORT_NAMES[check.name], "reason": check.reason}
        if check.state == "failed":
            found.append(_blocker("check_failed", check.name, fill))
        elif check.state == "not_checkable":
            found.append(_blocker("check_not_checkable", check.name, fill, clears=check.needs))
    return found


def _dimension_blockers(ledger: Ledger) -> list[Blocker]:
    """What the current window's split by each dimension says of its shares, its rows and its
    reversal. A dimension whose entries hold no text (a failed check withheld them) says nothing,
    and nor do the crossed cells of an additive table, which have no entry for the whole."""
    splits: dict[tuple[str, str | None], dict[tuple[str, str], Entry]] = {}
    for entry in ledger:
        if family_of(entry.location) != "split":
            continue
        keys = parse(entry.location).keys
        if keys["win"] == "W1":
            splits.setdefault((keys["dim"], keys.get("age")), {})[(keys["seg"], keys["stat"])] = (
                entry
            )
    found = []
    for (name, age), entries in splits.items():
        dim = name if age is None else f"{name} at D{age}"  # a retention split is told by its age
        fill = {"dimension": dim}
        reversal = entries.get(("all", "reversal"))
        if reversal is not None and reversal.text == "yes":
            found.append(_blocker("reversal", dim, fill))
        whole = entries.get(("all", "shares_withheld"))
        flag = whole.text if whole is not None else ""  # a ratio split has no shares
        if flag == "yes":
            found.append(_blocker("shares_withheld", dim, fill))
        elif flag:
            # the rest of the rows is no segment: it holds the rows that no segment of the top is
            shares = [
                entry
                for (seg, stat), entry in entries.items()
                if stat == "share_of_change" and seg != f"{dim}=(other)"
            ]
            if not any(entry.text for entry in shares):
                found.append(_blocker("no_segment_above_floor", dim, fill))
        beyond = entries.get(("all", "cuts"))  # none for the crossed cells; no text if withheld
        cuts = int(beyond.text) if beyond is not None and beyond.text else 0
        if cuts:
            values = TOP_SEGMENTS + cuts
            fill = {
                "dimension": dim,
                "v - top_segments": str(cuts),
                "v": str(values),
                "top_segments": str(TOP_SEGMENTS),
            }
            found.append(_blocker("segments_outside_top", dim, fill))
    return found


def _retention_blockers(ledger: Ledger) -> list[Blocker]:
    """What the retention entries say of their table: a range that cannot be judged (once, whatever
    the ages), the cells that are not yet observable or provisional (counted), and each dimension
    whose rows do not add to the all row. An entry that a failed check withheld says nothing, except
    the flag of the sum, which no check withholds."""
    unjudged = False
    unobserved = 0
    unsummed: list[str] = []
    for entry in ledger:
        family = family_of(entry.location)
        if family not in ("range", "retention"):
            continue
        keys = parse(entry.location).keys
        if family == "range":
            unjudged |= (
                "age" in keys
                and keys["win"] == "W1"
                and keys["stat"] == "position"
                and entry.text == "cannot_be_judged"  # a withheld entry has no text
            )
        elif keys["stat"] == "cell_state":
            unobserved += entry.text in ("not_yet_observable", "provisional")
        elif keys["stat"] == "segment_sum" and entry.text == "no":
            unsummed.append(keys["dim"])
    found = []
    if unjudged:
        found.append(_blocker("retention_no_history", fill={"n_min + 2": str(N_MIN + 2)}))
    if unobserved:
        found.append(_blocker("cells_not_observable", fill={"n": str(unobserved)}))
    found += [
        _blocker("segment_sum_failed", dim, {"dimension": dim}) for dim in dict.fromkeys(unsummed)
    ]
    return found


def _range(ledger: Ledger, header: Header, *, has_log: bool) -> tuple[RangeView, list[Blocker]]:
    """The headline's range as its entries say it, and the blockers that it gives. An entry that
    a failed check withheld says nothing: a ledger with no readable range of the total, which is
    also a run with no daily series, cannot judge it and has no blocker of its own. The range of
    a retention headline is the one at its first age; the other ranges of a run have an age too."""
    spec = header.retention
    age = str(spec.ages[0]) if header.headline == "retention" and spec is not None else None
    texts: dict[tuple[str, str], str] = {}
    for entry in ledger:
        if family_of(entry.location) == "range" and not entry.withheld:
            keys = parse(entry.location).keys
            if keys["metric"] == header.metric and keys["seg"] == "all" and keys.get("age") == age:
                texts[(keys["win"], keys["stat"])] = entry.text
    if ("W1", "position") not in texts:
        unread: Position = "cannot_be_judged"
        return RangeView(
            position=unread, n=0, p_min=None, base_position=unread, base_window_unusual=False
        ), []
    base = cast(Position, texts.get(("W0", "position"), "cannot_be_judged"))
    view = RangeView(
        position=cast(Position, texts[("W1", "position")]),
        n=int(texts[("W1", "n")]),
        p_min=Fraction(texts[("W1", "p_min")]),
        base_position=base,
        base_window_unusual=base == "beyond_all",
    )
    found = []
    if view.n < N_MIN:
        fill = {"n": str(view.n), "n_min": str(N_MIN)}
        found.append(_blocker("history_short", fill=fill))
    if view.n < int(texts[("W1", "five_percent_n")]):
        found.append(_blocker("five_percent_unreachable", fill={"n": str(view.n)}))
    if view.base_window_unusual:
        found.append(_blocker("base_window_unusual", fill={"n": texts[("W0", "n")]}))
    if view.position == "beyond_all" and not has_log:
        found.append(_blocker("no_change_log"))
    return view, found


def product_test_state(event: Event, fits: tuple[Fit, ...]) -> str | None:
    """The `gate.state` that closes an event for want of a product test, or None when it has one.

    A cause kind has one when the cause table lists a check that tests it. A campaign is offered
    none when its text holds a pause word or when its own prediction of new players fits."""
    cause = cause_kind_of(event)
    if not CAUSE_TABLE[cause].product_checks:
        return _STATE_NO_TEST.format(cause)
    own = [fit for fit in fits if fit.predicts == "new_players_move_with_movement"]
    if cause == "campaign" and (
        hypotheses.pauses(event) or any(fit.state == "fits" for fit in own)
    ):
        return _STATE_NO_CAMPAIGN_TEST
    return None


def _headline_kind(ledger: Ledger, header: Header) -> HeadlineKind:
    """What the headline is: a retention by its header, a rate by the change in points of its
    movement, else an additive count. Only an additive one has relations."""
    if header.headline == "retention":
        return "retention"
    for entry in ledger:
        if family_of(entry.location) != "movement":
            continue
        keys = parse(entry.location).keys
        if keys["metric"] == header.metric and keys["seg"] == "all" and keys["stat"] == "change_pp":
            return "ratio"
    return "additive"


def _event_gates(
    ledger: Ledger,
    header: Header,
    events: tuple[Event, ...],
    checks: tuple[Check, ...],
    view: RangeView,
) -> tuple[EventGate, ...]:
    """The gate of every logged event, read from the entries of the ledger and the other gates."""
    kind = _headline_kind(ledger, header)
    day_pair = header.basis == "day_vs_week_earlier"
    return tuple(
        _event_gate(ledger, event, events, checks, view, kind=kind, day_pair=day_pair)
        for event in events
    )


def _event_gate(
    ledger: Ledger,
    event: Event,
    events: tuple[Event, ...],
    checks: tuple[Check, ...],
    view: RangeView,
    *,
    kind: HeadlineKind,
    day_pair: bool,
) -> EventGate:
    failed = [check for check in checks if check.state == "failed"]
    related = relation_of(ledger, event.id)
    fits = hypotheses.fits_of_event(ledger, event, headline_kind=kind)
    if kind != "additive" or day_pair:
        rivals, rival = (), _RIVAL_NOT_COMPUTED
    elif failed:
        rivals, rival = (), _RIVAL_NOT_READ
    else:
        rivals = hypotheses.rivals(ledger, event, events)
        rival = _rival_words(rivals)
    # for each condition code decides: whether it holds, the reason if not, what it read
    decided = {
        1: _checks_read(checks, failed),
        2: _range_read(view),
        3: _scope_read(related),
        4: _onset_read(related),
        6: _fits_read(fits),
    }
    state = _state(event, fits, decided, kind=kind, day_pair=day_pair)
    conditions = [
        Condition(
            number=number,
            state="pass" if ok else "FAIL",
            text=f"not read ({state})" if reading is None else reading,
        )
        for number, (ok, _, reading) in sorted(decided.items())
    ]
    conditions.insert(
        4, Condition(number=5, state="sentence", text=_overlaps_read(related, rivals))
    )
    conditions.append(Condition(number=7, state="order", text=_order_read(event, rivals, rival)))
    return EventGate(
        ev=event.id,
        conditions=tuple(conditions),
        state=state,
        open=state == "open",
        rivals=rivals,
        fits=fits,
        unread=_unread(checks, fits) if rivals else (),  # nothing is read for a closed headline
        line=f"{event.id} ({event.kind}): gate.state {state}"
        + (STATE_OPEN_TAIL if state == "open" else ""),
        kind=event.kind,
        name=event.name,
        scope=event.scope.text(),
        rival=rival,
    )


def _state(
    event: Event,
    fits: tuple[Fit, ...],
    decided: Mapping[int, tuple[bool, str, str | None]],
    *,
    kind: HeadlineKind,
    day_pair: bool,
) -> str:
    """The first of these that applies: relations that the headline has not, a cause kind or a
    campaign with no product test, a day pair, the first of the conditions that fails, else open."""
    if kind != "additive":
        return STATE_RELATIONS
    if (closed := product_test_state(event, fits)) is not None:
        return closed
    if day_pair:
        return STATE_DAY_PAIR
    for number, (ok, reason, _) in sorted(decided.items()):
        if not ok:
            return f"closed at condition {number}: {reason}"
    return "open"


def _checks_read(checks: tuple[Check, ...], failed: list[Check]) -> tuple[bool, str, str | None]:
    if failed:
        return False, _REASONS[1], f"{_names(failed)} failed"
    unseen = [check for check in checks if check.state == "not_checkable"]
    return True, "", f"not checkable, to be named: {_names(unseen)}" if unseen else ""


def _names(checks: Iterable[Check]) -> str:
    return ", ".join(SHORT_NAMES[check.name] for check in checks)


def _range_read(view: RangeView) -> tuple[bool, str, str | None]:
    p_min = "not read" if view.p_min is None else f"{float(view.p_min):.4f}"
    asked = f"{float(P_MIN_ACT):g}"
    seen = f"{view.position}, n {view.n}, p_min {p_min}"
    needs = f"needs beyond_all, n of at least {N_MIN}, p_min of at most {asked}"
    if (
        view.position == "beyond_all"
        and view.n >= N_MIN
        and view.p_min is not None
        and view.p_min <= P_MIN_ACT
    ):
        base = "base_window_unusual" if view.base_window_unusual else "no base_window_unusual"
        return True, "", f"{seen} (at most {asked}); base window {view.base_position} ({base})"
    return False, _REASONS[2], f"{seen} ({needs})"


def _scope_read(related: Mapping[str, Entry]) -> tuple[bool, str, str | None]:
    moved = related.get("scope_moved")
    if moved is None or moved.withheld:  # no relation: the scope matches no cell of the table
        return False, hypotheses.SHARE_NOT_READ, None
    reading = f"scope_moved {moved.text}"
    share, base = related.get("scope_share"), related.get("scope_share_base")
    if share is not None and share.text and base is not None and base.text:
        reading += f": {share.text}% of the net change against {base.text}% of the base"
    return moved.text == "yes", _REASONS[3], reading


def _onset_read(related: Mapping[str, Entry]) -> tuple[bool, str, str | None]:
    onset = related.get("onset")
    if onset is None:  # no relation, so no onset was read
        return False, _NOT_LOCATED, None
    if not onset.text[:1].isdigit():  # `none` and `not_located` are no dates
        return False, _NOT_LOCATED, _NOT_LOCATED
    if related["in_window"].text != "yes":
        return False, _NOT_BEFORE, _NOT_BEFORE
    return True, "", f"onset {onset.text}, lag {related['lag_start'].text} days, in the window"


def _fits_read(fits: tuple[Fit, ...]) -> tuple[bool, str, str | None]:
    refused = [fit for fit in fits if fit.state == "does_not_fit"]
    shown = refused or fits
    reason = ", ".join(f"{fit.predicts} does_not_fit" for fit in refused)
    return not refused, reason, ";\n".join(hypotheses.fit_words(fit) for fit in shown)


def _overlaps_read(related: Mapping[str, Entry], rivals: tuple[Rival, ...]) -> str:
    near, in_scope = related.get("overlaps"), related.get("overlaps_in_scope")
    said = []
    if near is not None and near.text and in_scope is not None:
        said.append(
            f"{near.text} other events within {L_DAYS} days of the onset, "
            f"{in_scope.text} in its scope"
        )
    said.append("the log may be incomplete")
    if any(rival.fit.state == "fits" for rival in rivals):
        said.append("the installs statement")
    return ", ".join(said) + "; coverage caveat printed"


def rival_name(rival: Rival) -> str:
    """`acquisition`, or the id of an event of the log with its cause kind."""
    return rival.ev if rival.ev == "acquisition" else f"{rival.ev} ({rival.cause_kind})"


def _order_read(event: Event, rivals: tuple[Rival, ...], words: str) -> str:
    if not rivals:
        return f"rival {words}"
    clauses = []
    for rival in rivals:
        clause = f"rival {rival_name(rival)}: {hypotheses.fit_words(rival.fit)}"
        if rival.fit.state == "cannot_say":
            clause += ", which does not discharge it"
        if rival.fit.state != "does_not_fit":
            sources = _alternatives(rival.sources)
            clause += (
                f";\nneeds an investigate sentence for {event.scope.text()} with read_source "
                f"{sources} earlier in the report"
            )
        clauses.append(clause)
    return ";\n".join(clauses)


def _rival_words(rivals: tuple[Rival, ...]) -> str:
    """`gate.rival`: a clause for each rival, joined by ` / `."""
    return " / ".join(
        f"{rival_name(rival)}: {rival.predicts} {_state_words(rival.fit)}; "
        f"discharged only by a read_source of {_alternatives(rival.sources)}"
        for rival in rivals
    )


def _state_words(read: Fit) -> str:
    return f"{read.state} ({read.unread})" if read.state == "cannot_say" else read.state


def _alternatives(sources: tuple[str, ...]) -> str:
    """`a, b or c`."""
    return ", ".join(sources[:-1]) + " or " + sources[-1] if len(sources) > 1 else sources[0]


def _unread(checks: tuple[Check, ...], fits: tuple[Fit, ...]) -> tuple[str, ...]:
    """The not_checkable checks by their short names, then the unread phrases of the fits."""
    phrases = [fit.unread for fit in fits if fit.unread is not None]
    unseen = [SHORT_NAMES[check.name] for check in checks if check.state == "not_checkable"]
    return (*unseen, *dict.fromkeys(phrases))


def _lifecycle_blockers(ledger: Ledger, header: Header, checks: tuple[Check, ...]) -> list[Blocker]:
    """What the players file adds: a basis that offers no lifecycle (said only when a players file
    was read, that is, when the tie-out was not refused for want of one) and an identity of the
    flows that fails in an entry that was not withheld."""
    found = []
    tie_out = next((c for c in checks if c.name == "players_tie_out"), None)
    read = tie_out is not None and (tie_out.state, tie_out.reason) != (
        "not_checkable",
        NO_PLAYERS_FILE,
    )
    offered = lifecycle_offered(header.basis, header.aggregation, _headline_kind(ledger, header))
    if read and not offered:
        found.append(_blocker("lifecycle_basis"))
    if any(
        family_of(entry.location) == "lifecycle"
        and not entry.withheld
        and parse(entry.location).keys["stat"] == "identities"
        and entry.text == "no"
        for entry in ledger
    ):
        found.append(_blocker("identities_failed"))
    return found


def _new_players_blocker(gates: tuple[EventGate, ...]) -> list[Blocker]:
    """One blocker while the rival acquisition of any event has no new players to read: installs
    that moved by less than the move floor are read and are no blocker."""
    unread = any(
        rival.ev == "acquisition" and rival.fit.unread == hypotheses.NEW_PLAYERS_NOT_READ
        for gate in gates
        for rival in gate.rivals
    )
    return [_blocker("new_players_not_read")] if unread else []


def _contrast_blockers(ledger: Ledger, header: Header, events: tuple[Event, ...]) -> list[Blocker]:
    """One blocker for each logged event that has no contrast although a retention table was read
    and holds rows of its scope: the table has fewer than `contrast_min_days` comparable cohort
    days a side of its start. Only an additive headline has a contrast."""
    if _headline_kind(ledger, header) != "additive":
        return []
    held = {
        parse(entry.location).keys["ev"]
        for entry in ledger
        if family_of(entry.location) == "contrast"
    }
    fill = {"contrast_min_days": str(CONTRAST_MIN_DAYS)}
    return [
        _blocker("contrast_not_comparable", event.id, {"ev": event.id, **fill})
        for event in events
        if event.id not in held
        and hypotheses.contrast_unread(ledger, event.scope.text()) == hypotheses.TOO_FEW_DAYS
    ]


def _log_blockers(ledger: Ledger, header: Header, events: tuple[Event, ...]) -> list[Blocker]:
    """What a change log adds: its caveat always, the headline that has no relations, the series
    of its scopes whose onset is not located, the events with others near the onset and the
    experiment ramps in the candidate window. The relations and the ranges are read as their
    entries say them; an entry that a failed check withheld says nothing. A run with no log has
    none of these (its own blocker is `no_change_log`)."""
    if not events:
        return []
    covered = coverage(events)
    found = [
        _blocker(
            "log_coverage",
            fill={
                "N": str(covered.events_listed),
                "D1": f"{covered.first_date}",
                "D2": f"{covered.last_date}",
            },
        )
    ]
    related: dict[str, dict[str, str]] = {}  # event -> relation stat -> text
    onsets: dict[str, str] = {}  # series -> the onset of the current window
    additive = True
    for entry in ledger:
        family = family_of(entry.location)
        if family is None:  # an entry parsed from an input
            continue
        keys = parse(entry.location).keys
        if family == "movement" and keys["metric"] == header.metric and keys["seg"] == "all":
            additive = additive and keys["stat"] != "change_pp"
        elif entry.withheld or keys.get("win") != "W1":
            continue
        elif family == "relation":
            related.setdefault(keys["ev"], {})[keys["stat"]] = entry.text
        elif family == "range" and keys["metric"] == header.metric and keys["stat"] == "onset":
            onsets[keys["seg"]] = entry.text
    if header.basis == "day_vs_week_earlier" or header.headline == "retention" or not additive:
        found.append(_blocker("relations_not_computed"))
    seen: set[str] = set()
    for event in events:
        series = _series_of(event.scope)
        if onsets.get(series) == "not_located" and series not in seen:
            seen.add(series)
            words = "the total" if series == "all" else series
            found.append(_blocker("onset_not_located", series, {"series": words}))
    for event in events:
        read = related.get(event.id, {})
        if int(read.get("overlaps", "0")) > 0:
            fill = {
                "ev": event.id,
                "overlaps": read["overlaps"],
                "L": str(L_DAYS),
                "overlaps_in_scope": read["overlaps_in_scope"],
            }
            found.append(_blocker("overlaps", event.id, fill))
        if event.kind == "experiment_ramp" and read.get("in_window") == "yes":
            found.append(_blocker("experiment_ramp_overlaps", event.id, {"ev": event.id}))
    return found


def _series_of(scope: Scope) -> str:
    """The series an event is read on: its one `dimension=value`, else the total."""
    return scope.text() if len(scope.pairs) == 1 else "all"


def _premise_state(ledger: Ledger, has_brief: bool) -> Literal["none", "no brief", "read"]:
    if not has_brief:
        return "no brief"
    read = any(family_of(entry.location) == "premise" for entry in ledger)
    return "read" if read else "none"
