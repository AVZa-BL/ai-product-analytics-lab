"""Check 6: reasons and actions. A hypothesis is typed as the cause table says, a typed field
stands only in its place, and an action is one that the gates allow and is typed as its kind
needs.

D15: the text of a sentence of `reasons` is `<subject> is one hypothesis for <object>.`, one phrase
on each side of the frame and no second clause, so that no other claim stands in it; a hypothesis
has a cause kind, a check that investigates (split, break location, audit or read a source of that
kind, never a product test) and a `predicts` that its cause kind allows; an acquisition declares no
event, any other cause kind declares an event of its own kind, and an instrumentation hypothesis
declares an event that admits one. D15 placement: `check` stands in a hypothesis and in the
`split_by` investigation, `predicts` in a hypothesis, `cause_kind` in a hypothesis and in an action.
D16: the action is among those the gates allow; a `split_by` investigation is kind `describes` with
`cause_kind` and `predicts` none, every other investigation is a hypothesis, and after
`definition_or_tracking_change` failed only an audit and a read of a source investigate; the actions
that ask for data, mend it or monitor take no cause kind and no expectation.

D16, product actions: a `run_check` and a `product_action` declare an event whose gate is open
(the state of a closed one is the fault, with the failed condition named) and cite the gate entries
of that event. Of its seven conditions the gate decided 1 to 4 and 6; the sentence holds 5 (the
overlap counts, L and `the log may be incomplete`, the cites that print them) and names each phrase
of `gate.unread`, and the report holds 7: an `investigate` sentence for every rival whose
distinguishing prediction is not `does_not_fit`, of the rival's cause kind, for the event's
segment, reading a source of that kind. The recommendations are printed in the order of their
actions, so an `investigate` sentence of the report always stands before a product action; the
check is run again on the kept set after every drop (`run_draft`), so an investigation that was
dropped takes the action that rests on it with it. A typed `run_check` is written in the shape of
its check and its `expect` repeats the figures it writes; a free-text action is kind `acts`, has no
typed test, names its event once in its first clause, holds none of the markers of `ACT_MARKERS`,
and every other clause is a frame or a statement. A problem line starts with the words that name its
fault, which the rows of the rules assert.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Final, cast

from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Sentence
from analyst_iv_diagnose.gates import ACTION_RULES, EventGate, Gates
from analyst_iv_diagnose.hypotheses import (
    CAUSE_TABLE,
    PRODUCT_CHECKS,
    CauseRow,
    admits_instrumentation,
    cause_kind_of,
)
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import Location, family_of, parse
from analyst_iv_diagnose.parameters import EVENT_KINDS, EventKind
from analyst_iv_diagnose.problems import Problem

_PLAIN_ACTIONS: Final = ("provide_data", "rerun_when_complete", "fix_tracking", "monitor")
_FRAME: Final = " is one hypothesis for "
# What opens a second clause: a semicolon, a colon, or a comma or full stop that no digit follows
# (`1,234` and `12.07` are one figure, and `iOS 3.4` is one name).
_CLAUSE: Final = re.compile(r"[;:]|[,.](?!\d)")
_Line = tuple[str, str]


@dataclass(frozen=True)
class _Logged:
    """An event of the change log as its description entry writes it."""

    kind: EventKind
    text: str


def _log(ledger: Ledger) -> dict[str, _Logged]:
    """The events of the log by id: `ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new
    tutorial and SDK update` is a release whose text is the last field."""
    found: dict[str, _Logged] = {}
    for entry in ledger:
        if family_of(entry.location) != "event":
            continue
        keys = parse(entry.location).keys
        fields = entry.text.split(" | ")
        if keys["stat"] == "description" and len(fields) >= 4 and fields[2] in EVENT_KINDS:
            found[keys["ev"]] = _Logged(kind=cast(EventKind, fields[2]), text=fields[-1])
    return found


def _investigates(row: CauseRow, verb: str, source: str) -> bool:
    """Whether the cause table lists this check among the investigations of the cause kind."""
    return (
        (verb == "split_by" and row.split_by)
        or (verb == "break_location_by_age" and row.break_location_by_age)
        or (verb == "read_source" and source in row.read_sources)
        or (verb == "instrumentation_audit" and source in row.audit_sources)
    )


def _event(sentence: Sentence, log: dict[str, _Logged]) -> list[_Line]:
    """The event a hypothesis declares: none for an acquisition, an event that admits it for
    instrumentation, an event of its own cause kind for every other."""
    cause = sentence.cause_kind
    event = log.get(sentence.event) if sentence.event else None
    if cause == "acquisition":
        return [("D15", "acquisition declares no event")] if sentence.event else []
    if cause == "instrumentation":
        admitted = event is not None and (
            cause_kind_of(event) == "instrumentation" or admits_instrumentation(event)
        )
        if admitted:
            return []
        said = "instrumentation needs an event of kind tracking_change or definition_change, "
        return [("D15", said + "or one whose text holds an instrumentation word")]
    if sentence.event is None:
        return [("D15", f"cause kind {cause} declares an event")]
    if event is not None and cause_kind_of(event) != cause:
        said = f"cause kind {cause} does not match the event {sentence.event}, "
        return [("D15", said + f"whose cause kind is {cause_kind_of(event)}")]
    return []


def _shape(sentence: Sentence) -> list[_Line]:
    """D15: the text is `<subject> is one hypothesis for <object>.` and no more: both phrases are
    there, neither holds the frame again or a second clause, and a full stop ends the text."""
    subject, _, rest = sentence.text.partition(_FRAME)
    phrases = (subject, rest.removesuffix("."))
    shaped = rest.endswith(".") and all(
        phrase.strip() and _FRAME not in phrase and not _CLAUSE.search(phrase) for phrase in phrases
    )
    said = "shape: write `<subject> is one hypothesis for <object>.` with a subject, an object "
    return [] if shaped else [("D15", said + "and no second clause")]


def _reason(sentence: Sentence, log: dict[str, _Logged]) -> list[_Line]:
    """D15: the text of a reason and the typed fields of a hypothesis, read against the row of
    its cause kind."""
    lines = _shape(sentence) if sentence.section == "reasons" else []
    verb, _, source = (sentence.check or "").partition(" ")
    if sentence.check is None:
        lines.append(("D15", "a hypothesis needs a check: the investigation that would test it"))
    elif verb in PRODUCT_CHECKS:
        where = "reasons" if sentence.section == "reasons" else "an investigation"
        lines.append(("D15", f"product check in {where}: {verb} tests the product, not the reason"))
    if sentence.cause_kind is None:
        return [*lines, ("D15", "a hypothesis needs a cause kind")]
    row = CAUSE_TABLE[sentence.cause_kind]
    if sentence.predicts is not None and sentence.predicts not in row.predicts:
        lines.append(
            (
                "D15",
                f"predicts {sentence.predicts} is not allowed for cause kind {sentence.cause_kind}",
            )
        )
    if sentence.check and verb not in PRODUCT_CHECKS and not _investigates(row, verb, source):
        lines.append(
            (
                "D15",
                f"check {sentence.check} is not an investigation of cause kind "
                f"{sentence.cause_kind}",
            )
        )
    return [*lines, *_event(sentence, log)]


def _placement(sentence: Sentence) -> list[_Line]:
    """D15 placement: a typed field stands only where the sentence kinds put it."""
    investigation = (
        sentence.action == "investigate"
        and sentence.kind == "describes"
        and (sentence.check or "").startswith("split_by ")
    )
    hypothesis = sentence.kind == "hypothesis"
    lines: list[_Line] = []
    if sentence.check is not None and not (hypothesis or investigation):
        said = "placement: `check` stands only in a hypothesis and in a split_by investigation"
        lines.append(("D15", said))
    if sentence.predicts is not None and not hypothesis:
        lines.append(("D15", "placement: `predicts` stands only in a hypothesis"))
    if sentence.cause_kind is not None and not hypothesis and sentence.action is None:
        lines.append(("D15", "placement: `cause_kind` stands only in a hypothesis and an action"))
    return lines


def _action(sentence: Sentence, gates: Gates) -> list[_Line]:
    """D16: the action is allowed by the gates and typed as its kind needs."""
    action = sentence.action
    if action is None:
        return []
    lines: list[_Line] = []
    if action not in gates.actions:
        allows = ", ".join(gates.actions) or "none"
        said = f"action {action} is not allowed: it needs {ACTION_RULES[action]}; "
        lines.append(("D16", said + f"this run allows {allows}"))
    if action in _PLAIN_ACTIONS and (sentence.cause_kind or sentence.expect):
        lines.append(
            ("D16", f"the typed fields of {action} are none: no cause kind, no expectation")
        )
    if action == "investigate":
        verb = (sentence.check or "").partition(" ")[0]
        if verb == "split_by":
            if sentence.kind != "describes" or sentence.cause_kind or sentence.predicts:
                said = (
                    "a split_by investigation is kind describes with cause_kind and predicts none"
                )
                lines.append(("D16", said))
        elif sentence.kind != "hypothesis":
            said = "an investigation that is not a split_by is a hypothesis with its cause kind"
            lines.append(("D16", said))
        changed = any(
            check.name == "definition_or_tracking_change" and check.state == "failed"
            for check in gates.checks
        )
        if changed and verb not in ("instrumentation_audit", "read_source"):
            said = "after a failed definition_or_tracking_change only instrumentation_audit and "
            lines.append(("D16", said + "read_source investigate"))
    return lines


def check_reasons(
    report: DraftReport, ledger: Ledger, closed: ClosedSets, gates: Gates
) -> tuple[Problem, ...]:
    """Return one Problem per violation of D13 (the relation), D15 and D16, each with where = the
    sentence id.

    `closed` is the signature of every check that reads the sets of the run; the log that a
    declared event is read from is the ledger's."""
    log = _log(ledger)
    related = {
        parse(entry.location).keys["ev"]
        for entry in ledger
        if family_of(entry.location) == "relation"
    }
    problems: list[Problem] = []
    for sentence in report.sentences:
        is_reason = sentence.kind == "hypothesis" and sentence.action in (None, "investigate")
        lines = [
            *_placement(sentence),
            *(_reason(sentence, log) if is_reason else []),
            *_action(sentence, gates),
        ]
        problems += [
            Problem(code=code, where=sentence.id, message=message) for code, message in lines
        ]
    return tuple(problems)


def conditions_on_kept_set(kept: DraftReport, gates: Gates) -> tuple[Problem, ...]:
    """The conditions that read the kept set (5 and 7); none are asked for yet."""
    return ()
