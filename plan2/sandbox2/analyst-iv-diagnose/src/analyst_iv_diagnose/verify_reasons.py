"""Check 6: reasons and actions. A hypothesis is typed as the cause table says, a typed field
stands only in its place, and an action is one that the gates allow and is typed as its kind
needs.

D15: the text of a sentence of `reasons` is `<subject> is one hypothesis for <object>.`, one phrase
on each side of the frame and no second clause, so that no other claim stands in it; a hypothesis
has a cause kind, a check that investigates (split, break location, audit or read a source of that
kind, never a product test) and a `predicts` that its cause kind allows; an acquisition declares no
event, any other cause kind declares an event of its own kind, and an instrumentation hypothesis
declares an event that admits one; a reason has no frame of the lag (it has no frame at all). D15
placement: `check` stands in a hypothesis and in the `split_by` investigation, `predicts` in a
hypothesis, `cause_kind` in a hypothesis and in an action.
D16: the action is among those the gates allow; a `split_by` investigation is kind `describes` with
`cause_kind` and `predicts` none, every other investigation is a hypothesis, and after
`definition_or_tracking_change` failed only an audit and a read of a source investigate; the actions
that ask for data, mend it or monitor take no cause kind and no expectation. The text of an
`investigate` sentence, in any section, is its frame and an observation: `Read the <source> for
<segment>: <observation>` (the source of its own check, its own segment), or `Split the change by
<dimension>: <observation>`, so that no product action stands in a sentence that no gate reads.

D16, product actions: a `run_check` and a `product_action` declare an event whose gate is open
(the state of a closed one is the fault, with the failed condition named) and cite the gate entries
of that event. Of its seven conditions the gate decided 1 to 4 and 6; the sentence holds 5 (the
overlap counts, L and `the log may be incomplete`, the cites that print them) and names each phrase
of `gate.unread`, each in a clause after the first (the first clause of a free-text action is free),
and the report holds 7: an `investigate` sentence in the frame above for every rival whose
distinguishing prediction is not `does_not_fit`, of the rival's cause kind, for the event's
segment, reading a source of that kind. The recommendations are printed in the order of their
actions, so an `investigate` sentence of the report always stands before a product action; the
check is run again on the kept set after every drop (`run_draft`), so an investigation that was
dropped takes the action that rests on it with it. A typed `run_check` tests an event kind that the
cause table offers its check, is written in the shape of its check, with the new players of its
segment as its scope and only frames and statements after its first `;`, and its `expect` repeats
the figures it writes, holds its own metric and segment and the relation of its check, and is
`none` in every field that no line reads; a free-text action is kind `acts`, has no typed test,
names its event once in its first clause, holds none of the markers of `ACT_MARKERS` (looked for as
the words of check 4 are, in every reading of the text, but in the event's name, which is the
log's), and every other clause is one frame or one statement in its whole shape: F3, which cites
`relation.lag_start` and is read as a sentence about the event is, the overlap counts, `the log may
be incomplete`, the installs clause that the ledger allows (the statement, `the daily installs of
the scope were not read` or `the installs of the scope were not read`, as the filter of D13 has
it), or what could not be checked. A problem line starts with the words that name its fault,
which the rows of the rules assert.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Final, cast

from analyst_iv_diagnose.draft import ACT_MARKERS, ClosedSets, DraftReport, Expect, Sentence
from analyst_iv_diagnose.gates import ACTION_RULES, EventGate, Gates
from analyst_iv_diagnose.hypotheses import (
    CAUSE_TABLE,
    PRODUCT_CHECKS,
    UNREAD_PHRASES,
    CauseRow,
    admits_instrumentation,
    cause_kind_of,
)
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import Location, family_of, parse
from analyst_iv_diagnose.parameters import EVENT_KINDS, EventKind
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.quality import SHORT_NAMES
from analyst_iv_diagnose.verify_binding import INSTALLS, LAG_WORDS, lag_frame, squeezed
from analyst_iv_diagnose.verify_claims import _pattern, _readings

_PLAIN_ACTIONS: Final = ("provide_data", "rerun_when_complete", "fix_tracking", "monitor")
_PRODUCT_ACTIONS: Final = ("run_check", "product_action")
_SHARED_TESTS: Final = ("holdout", "ramp", "experiment")  # the checks that hold a share out
_FIGURES: Final = ("within_days", "share_percent", "duration_weeks")  # the figures of an `expect`
_MARKERS: Final = tuple((marker, _pattern((marker,))) for marker in ACT_MARKERS)
# The statements of an action, each a whole clause: the counts (the one template that the clause
# is checked against and is told to be written as), the log and what could not be checked.
_COUNTS: Final = "other listed events within {} days of the onset: {}, {} of them in its scope"
_COUNTS_SHAPE: Final = re.compile(_COUNTS.replace("{}", "[0-9]+"))
_INCOMPLETE: Final = "the log may be incomplete"
_UNCHECKED: Final = "could not be checked"
# The two clauses of the installs that read nothing, by what the ledger holds of the scope's
# installs (the statement itself is the third: D13's filter reads the same three).
_NOT_READ: Final = {
    "daily": "the daily installs of the scope were not read",
    "none": "the installs of the scope were not read",
}
# What that statement names: a check by its short name, or a phrase that says what was not read.
_NAMES: Final = tuple(sorted((*SHORT_NAMES.values(), *UNREAD_PHRASES), key=len, reverse=True))
_GLUE: Final = re.compile(r"(?:[\s,]|\band\b)*")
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
    subject, _, rest = sentence.text.strip().partition(_FRAME)
    phrases = (subject, rest.removesuffix("."))
    shaped = rest.endswith(".") and all(
        phrase.strip() and _FRAME not in phrase and not _CLAUSE.search(phrase) for phrase in phrases
    )
    said = "shape: write `<subject> is one hypothesis for <object>.` with a subject, an object "
    return [] if shaped else [("D15", said + "and no second clause")]


def _label(segment: str | None) -> str:
    """How a frame names a segment: its values (`iOS` for `platform=iOS`, `iOS US` for a crossed
    cell) and `the total` for `all`."""
    values = [pair.partition("=")[2] for pair in (segment or "all").split(";") if "=" in pair]
    return " ".join(values) or "the total"


def _investigation(sentence: Sentence) -> list[_Line]:
    """D16: the text of an `investigate` sentence is `Read the <source> for <segment>:
    <observation>` (the source of its own check, with its underscores as spaces, and its own
    segment) or, for a `split_by` investigation, `Split the change by <dimension>: <observation>`,
    with something after the colon. A check that is none, or no investigation, is refused on its
    own account."""
    verb, _, source = (sentence.check or "").partition(" ")
    if verb == "split_by":
        head = f"Split the change by {source}"
    elif sentence.check is None or verb in PRODUCT_CHECKS:
        return []
    else:
        head = f"Read the {(source or verb).replace('_', ' ')} for {_label(sentence.segment)}"
    text = squeezed(sentence.text)
    if text.startswith(f"{head}: "):
        return []
    return [("D16", f"investigation shape: write `{head}: <observation>`")]


def _reason(sentence: Sentence, log: dict[str, _Logged]) -> list[_Line]:
    """D15: the text of a reason and the typed fields of a hypothesis, read against the row of
    its cause kind."""
    lines = _shape(sentence) if sentence.section == "reasons" else []
    if sentence.section == "reasons" and LAG_WORDS.search(squeezed(sentence.text)):
        said = "frame in a reason: a reason has no frame; `precedes the onset of` and `is dated on "
        lines.append(("D15", said + "the onset day of` stand in a sentence about an event"))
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


def _cited(sentence: Sentence, ledger: Ledger) -> list[tuple[Location, str]]:
    """The location and the text of each entry that the sentence cites, but the entries of the
    brief, which have no place in the grammar."""
    entries = (ledger.get(cite) for cite in sentence.distinct_cites)
    return [
        (parse(entry.location), entry.text)
        for entry in entries
        if entry is not None and family_of(entry.location) is not None
    ]


def _stands(cited: list[tuple[Location, str]], kind: str, stat: str, **keys: str) -> str | None:
    """The text of the cited entry of this kind, statistic and keys, or None when none is cited."""
    for location, text in cited:
        if location.kind == kind and location.keys["stat"] == stat:
            if all(location.keys.get(key) == value for key, value in keys.items()):
                return text
    return None


def _relation(
    sentence: Sentence, cited: list[tuple[Location, str]], related: set[str]
) -> list[_Line]:
    """D13: a sentence that declares an event cites an entry of the event's relation, when the
    ledger holds one."""
    event = sentence.event
    if event is None or event not in related:
        return []
    if any(location.kind == "relation" and location.keys["ev"] == event for location, _ in cited):
        return []
    return [("D13", f"the event's relation is not cited: cite an entry of the relation of {event}")]


def _scope(segment: str | None) -> str:
    """The players that a share is held out of: `new iOS players` for the segment `platform=iOS`
    and `new players` for the segment `all`."""
    values = [pair.partition("=")[2] for pair in (segment or "").split(";") if "=" in pair]
    return " ".join(("new", *values, "players"))


def _unchecked(clause: str) -> bool:
    """`<what>, <what> and <what> could not be checked`, then perhaps `, and <phrase>`: the clause
    is names (of checks, or the phrases of what was not read), `could not be checked` once, and
    commas and `and`, and nothing else."""
    rest, named = clause, 0
    for phrase in _NAMES:
        rest, found = re.subn(rf"(?<!\w){re.escape(phrase)}(?!\w)", " ", rest)
        named += found
    return (
        named > 0
        and rest.count(_UNCHECKED) == 1
        and _GLUE.fullmatch(rest.replace(_UNCHECKED, " ")) is not None
    )


def _installs_allowed(gate: EventGate, ledger: Ledger) -> str:
    """The clause of the installs that the ledger allows for the scope of the event, as the filter
    of D13 reads it: `statement` where the days of the series are read (an entry of its first day
    on a side), `daily` where only its weeks are, `none` where the ledger holds no entry of it."""
    held = [parse(e.location).keys for e in ledger if family_of(e.location) == "installs"]
    stats = {keys["stat"] for keys in held if keys["seg"] == gate.scope}
    if stats & {"first_day_below_base", "first_day_above_base"}:
        return "statement"
    return "daily" if stats else "none"


def _statements(
    clauses: list[str],
    sentence: Sentence,
    gate: EventGate,
    ledger: Ledger,
    cited: list[tuple[Location, str]],
    label: str,
) -> list[_Line]:
    """D16: every clause after the first part of an action is one frame or one statement, in its
    whole shape. F3 is read as a sentence about the event is (and the lag is cited); the others are
    the counts of the other listed events, `the log may be incomplete`, the installs clause that the
    ledger allows and what could not be checked (`_holds` sees that every phrase of `gate.unread`
    is named)."""
    installs = f"{gate.scope.partition('=')[2]} installs "
    not_read = _NOT_READ.get(_installs_allowed(gate, ledger))
    lines: list[_Line] = []
    for clause in clauses:
        text = squeezed(clause).removesuffix(".")
        lag = lag_frame(sentence, ledger, gate.ev, text)
        if lag is not None:
            lines += lag
            if _stands(cited, "relation", "lag_start", ev=gate.ev) is None:
                said = f"{label}: the lag is not cited: cite relation.lag_start of {gate.ev}"
                lines.append(("D16", said))
        elif not (
            _COUNTS_SHAPE.fullmatch(text)
            or text == _INCOMPLETE
            or (text.startswith(installs) and INSTALLS.fullmatch(text))
            or text == not_read
            or _unchecked(text)
        ):
            lines.append(("D16", f"{label}: a clause that is no frame or statement: {clause!r}"))
    return lines


def _run_check(
    sentence: Sentence,
    check: str,
    expect: Expect,
    gate: EventGate,
    ledger: Ledger,
    cited: list[tuple[Location, str]],
) -> list[_Line]:
    """D16: a typed `run_check` is written `Run a <check> of <event name> for <share>% of <scope>
    for <weeks> weeks` (a check that holds a share out; the scope is the new players of the
    sentence's segment) or `Run a <check> of <event name> and read the move within <days> days`,
    then `;` and its statements, each a frame or a statement. Its `expect` repeats the figures it
    writes, holds the sentence's own metric and segment and the relation of its check, and is
    `none` in every figure that no line reads."""
    text = sentence.text
    head = f"Run a {check} of {gate.name}"
    if check in _SHARED_TESTS:
        scope = _scope(sentence.segment)
        form = f"{head} for <share>% of {scope} for <weeks> weeks"
        shape = rf"{re.escape(head)} for (\d+)% of {re.escape(scope)} for (\d+) weeks"
        read, relation = ("share_percent", "duration_weeks"), "none"
    else:
        form = f"{head} and read the move within <days> days"
        shape = rf"{re.escape(head)} and read the move within (\d+) days"
        read, relation = ("within_days",), "inside_range"
    found = re.match(rf"{shape}(?=;|\Z)", text)
    if not found:
        return [("D16", f"shape: write `{form}`, then `;` and its statements")]
    wanted = {
        "metric": sentence.metric or "none",
        "segment": sentence.segment or "none",
        "relation": relation,
        **{field: "none" for field in _FIGURES if field not in read},
    }
    written, expected = found.groups(), tuple(getattr(expect, field) for field in read)
    lines: list[_Line] = []
    if written != expected:
        lines.append(("D16", f"expect figure: the sentence writes {written}, expect {expected}"))
    lines += [
        ("D16", f"expect {field}: it holds {getattr(expect, field)}, write {value}")
        for field, value in wanted.items()
        if getattr(expect, field) != value
    ]
    clauses = [clause.strip() for clause in text[found.end() :].split(";")[1:]]
    return [*lines, *_statements(clauses, sentence, gate, ledger, cited, "typed test")]


def _holds(
    sentence: Sentence, gate: EventGate, cited: list[tuple[Location, str]], ledger: Ledger
) -> list[_Line]:
    """Conditions 5 and 6, which the sentence holds: the cites that print the overlap counts, L and
    the caveat, and, each as a clause after the first (the first clause of a free-text action is
    free, and would say anything), the counts and `the log may be incomplete`, the installs clause
    that the ledger allows when a rival fits, and every phrase of `gate.unread` in the clause that
    says what could not be checked."""
    overlaps = _stands(cited, "relation", "overlaps", ev=gate.ev)
    in_scope = _stands(cited, "relation", "overlaps_in_scope", ev=gate.ev)
    days = _stands(cited, "parameters", "value", name="L")
    clauses = [squeezed(clause).removesuffix(".") for clause in sentence.text.split(";")[1:]]
    lines: list[_Line] = []
    if None in (overlaps, in_scope, days) or _stands(cited, "coverage", "caveat") is None:
        said = "condition 5: cite relation.overlaps and relation.overlaps_in_scope of the event, "
        lines.append(("D16", said + "parameters.L and coverage.caveat"))
    else:
        counts = _COUNTS.format(days, overlaps, in_scope)
        if counts not in clauses:
            lines.append(("D16", f"condition 5: state `{counts}`"))
    if _INCOMPLETE not in clauses:
        lines.append(("D16", f"condition 5: say that {_INCOMPLETE}"))
    if any(rival.fit.state == "fits" for rival in gate.rivals):
        segment = gate.scope.partition("=")[2]
        not_read = _NOT_READ.get(_installs_allowed(gate, ledger))
        if not any(
            clause == not_read
            or (clause.startswith(f"{segment} installs ") and INSTALLS.fullmatch(clause))
            for clause in clauses
        ):
            written = f"{segment} installs ..." if not_read is None else not_read
            lines.append(("D16", f"installs statement: a rival fits, so write `{written}`"))
    unchecked = [clause for clause in clauses if _unchecked(clause)]
    lines += [
        ("D16", f"condition 6: name `{phrase}` as not checked, in the words of gate.unread")
        for phrase in gate.unread
        if not any(phrase in clause for clause in unchecked)
    ]
    return lines


def _order(gate: EventGate, report: DraftReport) -> list[_Line]:
    """Condition 7: for every rival whose distinguishing prediction is not `does_not_fit`, an
    `investigate` sentence of the rival's cause kind, for the event's segment, that reads a source
    registered for that kind, in the frame of an investigation (a `split_by` cannot, nor another
    segment's investigation, nor a sentence that is no `Read the <source> for <segment>:`)."""
    lines: list[_Line] = []
    for rival in gate.rivals:
        if rival.fit.state == "does_not_fit":
            continue
        reads = [f"read_source {source}" for source in rival.sources]
        discharged = any(
            other.action == "investigate"
            and other.cause_kind == rival.cause_kind
            and other.segment == gate.scope
            and other.check in reads
            and not _investigation(other)
            for other in report.sentences
        )
        if not discharged:
            said = f"condition 7: an investigate sentence of cause kind {rival.cause_kind} for "
            lines.append(("D16", said + f"{gate.scope} that reads {' or '.join(rival.sources)}"))
    return lines


def _free_text(
    sentence: Sentence, gate: EventGate, ledger: Ledger, cited: list[tuple[Location, str]]
) -> list[_Line]:
    """D16, free text: no typed test; the first clause names the event once, no clause holds a
    marker of what the action is for, and every other clause is a frame or a statement."""
    lines: list[_Line] = []
    if sentence.check or sentence.predicts or sentence.expect:
        lines.append(("D16", "free text: check, predicts and expect are none"))
    first, *rest = (clause.strip() for clause in sentence.text.split(";"))
    if first.count(gate.name) != 1:
        lines.append(("D16", f"free text: the first clause names the event once, as {gate.name}"))
    plains = _readings(sentence.text.replace(gate.name, " "))  # the log's own name is no marker
    lines += [
        ("D16", f"free text: relative or purpose marker `{marker}`")
        for marker, pattern in _MARKERS
        if any(pattern.search(plain) for plain in plains)
    ]
    return [*lines, *_statements(rest, sentence, gate, ledger, cited, "free text")]


def _product(
    sentence: Sentence, report: DraftReport, ledger: Ledger, gates: Gates, log: dict[str, _Logged]
) -> list[_Line]:
    """D16: a typed `run_check` or a free-text `product_action` for an event whose gate is open;
    for one that is closed, the state of its gate is the fault."""
    if sentence.event is None:
        return [("D16", "a product action declares an event of the log")]
    gate = next(held for held in gates.events if held.ev == sentence.event)
    if not gate.open:
        return [("D16", gate.state.removeprefix("closed at ").removeprefix("closed: "))]
    cited = _cited(sentence, ledger)
    lines: list[_Line] = []
    event = log[gate.ev]
    kind = cause_kind_of(event)
    if sentence.cause_kind != kind:
        said = f"cause kind of {gate.ev} is {kind}, not {sentence.cause_kind}"
        lines.append(("D16", said))
    if not all(_stands(cited, "gate", stat, ev=gate.ev) for stat in ("state", "unread")):
        said = "the event's gate entry is not cited: cite gate.state and gate.unread"
        lines.append(("D16", said))
    if sentence.action == "run_check":
        check, expect = sentence.check, sentence.expect
        if sentence.kind == "hypothesis" and check in PRODUCT_CHECKS and expect:
            if event.kind not in CAUSE_TABLE[kind].product_checks.get(check, ()):
                lines.append(("D16", f"the check {check} does not test a {event.kind}"))
            lines += _run_check(sentence, check, expect, gate, ledger, cited)
        else:
            lines.append(("D16", "a run_check is a hypothesis with a product check and an expect"))
    elif sentence.kind != "acts":
        lines.append(("D16", "free-text action is kind acts"))
    else:
        lines += _free_text(sentence, gate, ledger, cited)
    return [*lines, *_holds(sentence, gate, cited, ledger), *_order(gate, report)]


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
            *(_investigation(sentence) if sentence.action == "investigate" else []),
            *_relation(sentence, _cited(sentence, ledger), related),
            *(
                _product(sentence, report, ledger, gates, log)
                if sentence.action in _PRODUCT_ACTIONS
                else []
            ),
        ]
        problems += [
            Problem(code=code, where=sentence.id, message=message) for code, message in lines
        ]
    return tuple(problems)
