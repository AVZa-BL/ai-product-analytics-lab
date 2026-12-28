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

from analyst_iv_diagnose.events import coverage
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.hypotheses import Fit, Rival
from analyst_iv_diagnose.ledger import Entry, Fact, Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.parameters import L_DAYS, N_MIN, P_REFERENCE, TOP_SEGMENTS
from analyst_iv_diagnose.quality import (
    CHECK_NAMES,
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
    found = [
        *_check_blockers(checks),
        *range_blockers,
        *_dimension_blockers(ledger),
        *_log_blockers(ledger, header, events),
        _blocker("time_of_year"),
    ]
    gates = Gates(
        checks=checks,
        range=view,
        # the codes in their order, the instances of one code in the order they were found
        blockers=tuple(sorted(found, key=lambda blocker: BLOCKER_CODES.index(blocker.code))),
        premise_state=_premise_state(ledger, has_brief),
        actions=(),  # read from the rest of the gates, below
        events=tuple(_unread_gate(event) for event in events),
    )
    return replace(gates, actions=allowed_actions(gates))


def gate_facts(gates: Gates) -> tuple[Fact, ...]:
    """Three `gate` entries per event (state, rival, unread), appended with Ledger.extended."""
    return ()  # no event has a gate yet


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
    splits: dict[str, dict[tuple[str, str], Entry]] = {}
    for entry in ledger:
        if family_of(entry.location) != "split":
            continue
        keys = parse(entry.location).keys
        if keys["win"] == "W1":
            splits.setdefault(keys["dim"], {})[(keys["seg"], keys["stat"])] = entry
    found = []
    for dim, entries in splits.items():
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


def _range(ledger: Ledger, header: Header, *, has_log: bool) -> tuple[RangeView, list[Blocker]]:
    """The headline's range as its entries say it, and the blockers that it gives. An entry that
    a failed check withheld says nothing: a ledger with no readable range of the total, which is
    also a run with no daily series, cannot judge it and has no blocker of its own."""
    texts: dict[tuple[str, str], str] = {}
    for entry in ledger:
        if family_of(entry.location) == "range" and not entry.withheld:
            keys = parse(entry.location).keys
            if keys["metric"] == header.metric and keys["seg"] == "all":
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


def _unread_gate(event: Event) -> EventGate:
    """The gate of a logged event before its conditions are read: it lists the event, which the
    closed sets of the draft need, and offers nothing."""
    return EventGate(
        ev=event.id,
        conditions=(),
        state="not read",
        open=False,
        rivals=(),
        fits=(),
        unread=(),
        line=f"{event.id}: the gate is not read",
    )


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
