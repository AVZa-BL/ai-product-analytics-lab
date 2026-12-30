# Origin: slice 1's draft.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/draft.py`, lines 16715 to 17158 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: MAX_PROBLEM_LINES, _enum, DraftReport, Dropped, more_lines, first_lines,
# _one_of.
# Adapted here: SECTIONS, _NONE, draft_schema, Sentence, _sentence, parse_report, check_sizes,
# _SYSTEM, build_request, _FIELDS, _RULES.
# Left out here: Section, Label, LABELS, Claim, CLAIMS, MAX_SENTENCES, MAX_SENTENCE_CHARS,
# MAX_CITES, _fields, DRAFT_SCHEMA, _estimate_lines, _gate_lines (the sections, labels and claims of
# slice 1's readout; its three caps, which `parameters.py` holds here; the schema of every action;
# and its prompt blocks on the estimate and on the gates).
# New here: every other definition.
"""The typed sentence, the closed sets of a run and the draft prompt.

A sentence has fourteen fields, every one required, with `none` where a field is unused (the API
schema has no null). Every closed field is an enum that is built for the run from its ledger,
header and gates (`closed_sets`), and the schema and the parser read the same lists. Parsing lists
every violation of the shape of an answer and repairs none of them: the repair loop sends the list
back. It refuses an action outside a recommendation, but where `check`, `predicts`, `cause_kind`
and `expect` stand is judged with the sentence, not here. How many sentences a section holds is not
the shape of the answer but a problem of a sentence (`check_sizes`), so that one sentence too many
is sent back, and dropped if it stays, without costing the others; the length of a text and the
cites of a sentence are the evidence check's. A metric, a segment or a dimension is a word that a
file wrote: it reaches the model inside the fence of the ledger and in the schema, and no
message of a violation prints one.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Final, Literal

from analyst_iv.proposers import Request

from analyst_iv_diagnose.fence import DATA_HANDLING, fence
from analyst_iv_diagnose.gates import Action, Gates, offered_events, statement
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.hypotheses import (
    CAUSE_KINDS,
    PREDICTS,
    PRODUCT_CHECKS,
    CauseKind,
    Predicts,
)
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.parameters import (
    AUDIT_SOURCES,
    DURATION_WEEKS,
    MAX_CITES,
    MAX_SENTENCES,
    READ_SOURCES,
    SHARE_PERCENT,
    TEXT_CHARS,
    TEXT_CHARS_ACTION,
    TEXT_CHARS_F4,
    WITHIN_DAYS,
    Section,
)
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.repair import AnswerError

SECTIONS: Final[tuple[Section, ...]] = (
    "premise",
    "what_moved",
    "range",
    "where",
    "coincides",
    "reasons",
    "conclusions",
    "recommendations",
)
Kind = Literal["describes", "accounts", "coincides", "hypothesis", "acts"]
KINDS: Final[tuple[Kind, ...]] = ("describes", "accounts", "coincides", "hypothesis", "acts")
# What one rule says of one sentence in one attempt: this many lines and then one that counts the
# rest. A sentence with thousands of figures, ids or words would otherwise give a report of
# megabytes, and the first problems are what a repair needs.
MAX_PROBLEM_LINES = 20
_NONE = "none"  # how the model writes "not used here": the API schema has no null
_FIELDS: Final[tuple[str, ...]] = (
    "section",
    "text",
    "cites",
    "kind",
    "metric",
    "windows",
    "segment",
    "event",
    "age",
    "cause_kind",
    "predicts",
    "check",
    "expect",
    "action",
)
_EXPECT_FIELDS: Final[tuple[str, ...]] = (
    "metric",
    "segment",
    "relation",
    "within_days",
    "share_percent",
    "duration_weeks",
)
# The fields whose values a file wrote: a violation says that the value is not in the schema's
# list, and does not print the list.
_FILE_WORDS: Final[tuple[str, ...]] = (
    "metric",
    "segment",
    "check",
    "expect.metric",
    "expect.segment",
)
# The `dim` of a `split` entry that is not a dimension of the breakdown.
_NOT_A_DIMENSION: Final[tuple[str, ...]] = ("(crossed)", "(total)")


def _enum(*members: str) -> dict[str, Any]:
    return {"type": "string", "enum": list(members)}


@dataclass(frozen=True, kw_only=True)
class SectionRule:
    """What a section holds: the kinds it allows and the families its sentences may cite."""

    kinds: tuple[Kind, ...]
    may_cite: tuple[str, ...] | None  # family names; None is any computed family


SECTION_RULES: Final[Mapping[Section, SectionRule]] = {
    "premise": SectionRule(
        kinds=("describes",),
        may_cite=("premise", "movement", "split", "event", "retention", "parsed"),
    ),
    "what_moved": SectionRule(
        kinds=("describes",), may_cite=("movement", "window", "check", "retention")
    ),
    "range": SectionRule(
        kinds=("describes",),
        may_cite=("range", "looks", "check", "movement", "window", "parameters", "retention"),
    ),
    "where": SectionRule(
        kinds=("describes", "accounts"),
        may_cite=(
            "split",
            "funnel",
            "retention",
            "installs",
            "lifecycle",
            "movement",
            "window",
            "looks",
            "check",
        ),
    ),
    "coincides": SectionRule(
        kinds=("coincides", "describes"),
        may_cite=(
            "event",
            "relation",
            "candidates",
            "coverage",
            "range",
            "movement",
            "window",
            "contrast",
            "retention",
            "installs",
            "parameters",
        ),
    ),
    "reasons": SectionRule(kinds=("hypothesis",), may_cite=None),
    "conclusions": SectionRule(kinds=("describes", "accounts", "coincides"), may_cite=None),
    "recommendations": SectionRule(kinds=("describes", "hypothesis", "acts"), may_cite=None),
}


@dataclass(frozen=True, kw_only=True)
class Expect:
    """What a run_check expects to see; `none` marks an unused field."""

    metric: str
    segment: str
    relation: Literal["inside_range", "outside_range", "none"]
    within_days: Literal["7", "14", "28", "none"]
    share_percent: Literal["5", "10", "20", "none"]
    duration_weeks: Literal["1", "2", "4", "none"]


@dataclass(frozen=True, kw_only=True)
class Sentence:
    """One typed sentence; the parser maps a field's `none` to None."""

    id: str  # "S1".. assigned by the parser in answer order, never by the model
    section: Section
    text: str
    cites: tuple[str, ...]
    kind: Kind
    metric: str | None
    windows: Literal["W1", "W0"] | None
    segment: str | None
    event: str | None
    age: int | None
    cause_kind: CauseKind | None
    predicts: Predicts | None
    check: str | None  # a hypothesis's check, or the `split_by <dimension>` of an investigation
    expect: Expect | None  # a run_check only
    action: Action | None  # recommendations only

    @property
    def distinct_cites(self) -> tuple[str, ...]:
        """Each cited entry once, in order of first appearance, and at most MAX_CITES of them.

        The evidence check reads `cites` as written, to refuse a repeat and a list that is too
        long; every other rule reads these, so that a list that it refuses costs them nothing."""
        return tuple(dict.fromkeys(self.cites))[:MAX_CITES]


@dataclass(frozen=True, kw_only=True)
class DraftReport:
    sentences: tuple[Sentence, ...]

    def in_section(self, section: Section) -> tuple[Sentence, ...]:
        """Return the sentences of one section, in answer order."""
        return tuple(sentence for sentence in self.sentences if sentence.section == section)

    def without(self, ids: Collection[str]) -> DraftReport:
        """Return the report with the sentences of these ids removed (ids are not renumbered)."""
        return DraftReport(
            sentences=tuple(sentence for sentence in self.sentences if sentence.id not in ids)
        )


@dataclass(frozen=True, kw_only=True)
class Dropped:
    """A sentence that still failed after the repairs, with why."""

    sentence: Sentence
    problems: tuple[Problem, ...]


@dataclass(frozen=True, kw_only=True)
class ClosedSets:
    """The values a draft may use, built per run and printed in the Mapping block."""

    sections: tuple[Section, ...]  # without `premise` when there is no brief
    metrics: tuple[str, ...]
    segments: tuple[str, ...]  # `all`, then each segment an entry names, in order of appearance
    events: tuple[str, ...]  # ev1..
    offered_events: tuple[str, ...]  # the events whose gate.state is open
    ages: tuple[int, ...]
    dimensions: tuple[str, ...]  # for `split_by <dimension>`
    read_sources: tuple[str, ...]
    audit_sources: tuple[str, ...]
    actions: tuple[Action, ...]  # the actions the gates allow this run


def closed_sets(ledger: Ledger, header: Header, gates: Gates, *, has_brief: bool) -> ClosedSets:
    """Build the closed sets of a run from the ledger, the header and the gates.

    A metric, a segment and a dimension are those that a computed entry names, each once, in the
    order of the ledger; the ages are the header's that an entry holds; the events and the actions
    are the gates'. An entry of the sender's files names none: its location is not a family's."""
    metrics: dict[str, None] = {}
    segments: dict[str, None] = {"all": None}
    dimensions: dict[str, None] = {}
    held_ages: set[str] = set()
    for entry in ledger:
        if family_of(entry.location) is None:
            continue
        location = parse(entry.location)
        keys = location.keys
        if "metric" in keys:
            metrics[keys["metric"]] = None
        if "seg" in keys:
            segments[keys["seg"]] = None
        if "age" in keys:
            held_ages.add(keys["age"])
        if location.kind == "split" and keys["dim"] not in _NOT_A_DIMENSION:
            dimensions[keys["dim"]] = None
    declared = header.retention.ages if header.retention else ()
    return ClosedSets(
        sections=SECTIONS if has_brief else SECTIONS[1:],
        metrics=tuple(metrics),
        segments=tuple(segments),
        events=tuple(event.ev for event in gates.events),
        offered_events=offered_events(gates),
        ages=tuple(age for age in declared if str(age) in held_ages),
        dimensions=tuple(dimensions),
        read_sources=READ_SOURCES,
        audit_sources=AUDIT_SOURCES,
        actions=gates.actions,
    )


def _options(closed: ClosedSets) -> dict[str, tuple[str, ...]]:
    """The values that each closed field takes in this run, with `none` last where a field may be
    unused: the one list that the schema and the parser both read. `expect.<key>` is a key of
    `expect`."""
    checks = (
        *PRODUCT_CHECKS,
        *(f"split_by {dimension}" for dimension in closed.dimensions),
        *(("break_location_by_age",) if closed.ages else ()),
        *(f"instrumentation_audit {source}" for source in closed.audit_sources),
        *(f"read_source {source}" for source in closed.read_sources),
    )
    return {
        "section": closed.sections,
        "kind": KINDS,
        "metric": (*closed.metrics, _NONE),
        "windows": ("W1", "W0", _NONE),
        "segment": (*closed.segments, _NONE),
        "event": (*closed.events, _NONE),
        "age": (*(str(age) for age in closed.ages), _NONE),
        "cause_kind": (*CAUSE_KINDS, _NONE),
        "predicts": PREDICTS,  # ends with none already, and the API refuses an enum that repeats
        "check": (*checks, _NONE),
        "action": (*closed.actions, _NONE),
        "expect.metric": (*closed.metrics, _NONE),
        "expect.segment": (*closed.segments, _NONE),
        "expect.relation": ("inside_range", "outside_range", _NONE),
        "expect.within_days": (*(str(days) for days in WITHIN_DAYS), _NONE),
        "expect.share_percent": (*(str(share) for share in SHARE_PERCENT), _NONE),
        "expect.duration_weeks": (*(str(weeks) for weeks in DURATION_WEEKS), _NONE),
    }


def draft_schema(closed: ClosedSets) -> dict[str, Any]:
    """The answer's JSON schema: fourteen required properties, an enum for each closed set."""
    options = _options(closed)
    fields: dict[str, dict[str, Any]] = {}
    for name in _FIELDS:
        if name == "text":
            fields[name] = {"type": "string"}
        elif name == "cites":
            fields[name] = {"type": "array", "items": {"type": "string"}}
        elif name == "expect":
            fields[name] = {
                "type": "object",
                "properties": {key: _enum(*options[f"expect.{key}"]) for key in _EXPECT_FIELDS},
                "required": list(_EXPECT_FIELDS),
                "additionalProperties": False,
            }
        else:
            fields[name] = _enum(*options[name])
    return {
        "type": "object",
        "properties": {
            "sentences": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": fields,
                    "required": list(fields),
                    "additionalProperties": False,
                },
            }
        },
        "required": ["sentences"],
        "additionalProperties": False,
    }


def _one_of(value: object, options: tuple[str, ...]) -> bool:
    return isinstance(value, str) and value in options


# What a valid text and a valid list of cites are, and what the model is told when they are not.
_RULES: dict[str, tuple[Callable[[Any], bool], str]] = {
    "text": (lambda v: isinstance(v, str) and bool(v.strip()), "text must be a non-empty string"),
    "cites": (
        lambda v: isinstance(v, list) and all(isinstance(cite, str) for cite in v),
        "cites must be a list of strings, each a ledger id such as E12",
    ),
}


def _says(name: str, value: Any, options: Mapping[str, tuple[str, ...]]) -> str | None:
    """What the model is told when the value of a field is wrong, or None when it is right."""
    if name in _RULES:
        valid, message = _RULES[name]
        return None if valid(value) else message
    if _one_of(value, options[name]):
        return None
    if name in _FILE_WORDS:
        return f"{name} must be one of the values that the schema gives for {name}"
    return f"{name} must be one of {', '.join(options[name])}"


def _expect_faults(value: Any, options: Mapping[str, tuple[str, ...]]) -> list[str]:
    if not isinstance(value, dict):
        return [f"expect must be an object with exactly these keys: {', '.join(_EXPECT_FIELDS)}"]
    found = [f"expect: unknown key {key!r}" for key in value if key not in _EXPECT_FIELDS]
    found += [f"expect: missing key {key!r}" for key in _EXPECT_FIELDS if key not in value]
    said = (_says(f"expect.{key}", value[key], options) for key in _EXPECT_FIELDS if key in value)
    return found + [fault for fault in said if fault]


def _used(value: str) -> Any:
    return None if value == _NONE else value


def _sentence(
    sid: str, item: Any, options: Mapping[str, tuple[str, ...]], violations: list[str]
) -> Sentence | None:
    """Return the sentence an answer's object describes, or None after listing all its faults."""
    if not isinstance(item, dict):
        violations.append(f"{sid}: must be an object with exactly these keys: {', '.join(_FIELDS)}")
        return None
    found = [f"{sid}: unknown key {key!r}" for key in item if key not in _FIELDS]
    found += [f"{sid}: missing key {key!r}" for key in _FIELDS if key not in item]
    said = (_says(key, item[key], options) for key in _FIELDS if key in item and key != "expect")
    found += [f"{sid}: {fault}" for fault in said if fault]
    if "expect" in item:
        found += [f"{sid}: {fault}" for fault in _expect_faults(item["expect"], options)]
    # Where `action` may be used. A value outside its enum was listed above and is not judged again.
    section, action = item.get("section"), item.get("action")
    allowed = [member for member in options["action"] if member != _NONE]
    if action in allowed and section != "recommendations":
        found.append(f"{sid}: only a recommendation has an action; use none")
    if action == _NONE and section == "recommendations":
        if allowed:
            found.append(f"{sid}: a recommendation needs an action: one of {', '.join(allowed)}")
        else:
            found.append(f"{sid}: a recommendation needs an action, and this run allows none")
    if found:
        violations.extend(found)
        return None
    given = item["expect"]
    return Sentence(
        id=sid,
        section=item["section"],
        text=item["text"],
        cites=tuple(item["cites"]),
        kind=item["kind"],
        metric=_used(item["metric"]),
        windows=_used(item["windows"]),
        segment=_used(item["segment"]),
        event=_used(item["event"]),
        age=None if item["age"] == _NONE else int(item["age"]),
        cause_kind=_used(item["cause_kind"]),
        predicts=_used(item["predicts"]),
        check=_used(item["check"]),
        expect=None if all(value == _NONE for value in given.values()) else Expect(**given),
        action=_used(item["action"]),
    )


def parse_report(text: str, closed: ClosedSets) -> DraftReport:
    """Parse the model's JSON strictly; raises repair.AnswerError listing every violation."""
    try:
        data = json.loads(text)
    except (ValueError, RecursionError) as error:
        # JSONDecodeError is a ValueError, and so is the refusal of a number of over 4,300 digits;
        # brackets nested too deep raise a RecursionError. All three are a bad answer, not a bug.
        raise AnswerError([f"the answer is not valid JSON ({error})"]) from error
    if not isinstance(data, dict):
        raise AnswerError(["the answer must be a JSON object with the one key 'sentences'"])
    violations = [f"unknown key {key!r}" for key in data if key != "sentences"]
    items = data.get("sentences")
    sentences: list[Sentence] = []
    if "sentences" not in data:
        violations.append("missing key 'sentences'")
    elif not isinstance(items, list):
        violations.append("sentences: must be a list")
    elif not items:
        violations.append("sentences: the answer holds no sentence; write the diagnosis")
    else:
        options = _options(closed)
        for number, item in enumerate(items, start=1):
            if (sentence := _sentence(f"S{number}", item, options, violations)) is not None:
                sentences.append(sentence)
    if violations:
        raise AnswerError(violations)
    return DraftReport(sentences=tuple(sentences))


def check_sizes(report: DraftReport) -> tuple[Problem, ...]:
    """Return one repairable Problem, with where = the sentence id, for each sentence beyond the
    last that its section may hold."""
    found = []
    written: dict[str, int] = {}
    for sentence in report.sentences:
        number = written[sentence.section] = written.get(sentence.section, 0) + 1
        cap = MAX_SENTENCES[sentence.section]
        if number > cap:
            message = (
                f"this is sentence {number} of the {sentence.section} section; "
                f"the limit is {cap}, so write fewer sentences"
            )
            found.append(Problem(code="SCHEMA", where=sentence.id, message=message))
    return tuple(found)


def more_lines(count: int) -> str:
    """The last line of a rule that had more to say of a sentence than MAX_PROBLEM_LINES lines."""
    return f"and {count} more (not listed; mend the ones above first)"


def first_lines(lines: Sequence[str]) -> list[str]:
    """The first MAX_PROBLEM_LINES lines of a rule for one sentence and, when there are more, one
    line that counts the rest."""
    if len(lines) <= MAX_PROBLEM_LINES:
        return list(lines)
    return [*lines[:MAX_PROBLEM_LINES], more_lines(len(lines) - MAX_PROBLEM_LINES)]


_CAPPED = [f"{section} {cap}" for section, cap in MAX_SENTENCES.items()]
# The relative and purpose markers that the first clause of a free-text product action never holds
# (D16): a clause that has them says what the action is for or what it does to the movement.
ACT_MARKERS: Final = tuple(
    (
        "that, which, whose, who, whom, so that, in order to, make, makes, made, making, "
        "the problem, the issue, the culprit, behind, to undo, to stop, to restore, to reverse, "
        "to fix, to prevent, to recover, to raise, to improve, to end, to halt, to avoid, "
        "to protect, to reclaim, to bring back, to get back, to win back"
    ).split(", ")
)
_CAPS = f"{', '.join(_CAPPED[:-1])} and {_CAPPED[-1]}"
_SECTION_LINES = "\n".join(
    f"- {section}: kinds {', '.join(rule.kinds)}; cites "
    + (", ".join(rule.may_cite) if rule.may_cite else "any computed entry")
    for section, rule in SECTION_RULES.items()
)
_SYSTEM = (
    "You are Analyst's IV Diagnose. You write the diagnosis of one metric that moved between two "
    "windows as short typed sentences, using only the numbered evidence entries of the ledger you "
    "are given. Code checks every sentence you write: a sentence that fails is sent back to you "
    "with the reason, and one that still fails is left out of the report.\n\n"
    "How to answer\n"
    'Return one JSON object, {"sentences": [...]}. A section holds at most this many sentences: '
    f"{_CAPS}. A sentence makes one claim in at most {TEXT_CHARS} characters ({TEXT_CHARS_F4} for "
    f"a coincides sentence, {TEXT_CHARS_ACTION} for a product action). Every "
    "sentence has these fourteen fields, all present, "
    'with "none" in every field that the sentence does not use:\n'
    "- section: the section the sentence belongs to, one of the sections below.\n"
    "- text: the sentence.\n"
    "- cites: the ledger ids the sentence rests on, written as the ledger writes them (E12), each "
    f"entry once and at most {MAX_CITES} to a sentence. A sentence cites at least one entry, and "
    "every id written in its text is also in its cites. An id that is not in the ledger is "
    "refused.\n"
    "- kind: describes (what the entries show), accounts (how much of the movement a segment "
    "accounts for), coincides (an event of the change log and the movement fall together in time; "
    "a coincides sentence never says that one thing caused another), hypothesis (one possible "
    "reason, written as only that) or acts (the free-text product action).\n"
    "- metric: the metric the sentence is about; none for a sentence that cites only installs "
    "entries.\n"
    "- windows: W1 (the current window), W0 (the base window) or none.\n"
    "- segment: the segment the sentence is about, all for the whole metric; none when it is about "
    "no segment.\n"
    "- event: the id of the change-log event the sentence is about (ev1 and so on); otherwise "
    "none.\n"
    "- age: the age in days of a sentence about retention; otherwise none.\n"
    "- cause_kind: for a hypothesis or a free-text action, the kind of cause of its event; "
    "otherwise none.\n"
    "- predicts: for a hypothesis, what its cause would show in the entries (none for a "
    "hypothesis that no entry can test); otherwise none.\n"
    "- check: for a hypothesis, the investigation that would test it; for a typed product action, "
    "the product test; for an investigation of kind describes, split_by with a dimension; "
    "otherwise none.\n"
    "- expect: for a recommendation with the action run_check only, what the check is expected to "
    "show, as the schema lists it (code adds the direction and prints the support line, so write "
    "no forecast in the text); otherwise none in every one of its fields.\n"
    '- action: for a recommendation always one of the allowed actions, never "none"; everywhere '
    'else "none".\n\n'
    "Sections\n"
    "A section takes sentences of the kinds it lists and cites entries of the families it lists; "
    "a family is the word that opens the location of an entry (movement, split, ...), and "
    "parsed stands for the entries marked [parsed].\n"
    f"{_SECTION_LINES}\n\n"
    "Rules that code checks\n"
    "- Evidence: cite every sentence; quote numbers exactly as the evidence writes them; never "
    "compute (no sum, difference, ratio, rounding or conversion of your own: a number that no "
    "cited entry holds is refused). An entry marked WITHHELD is never cited.\n"
    "- Reasons and actions: a hypothesis in reasons reads `<subject> is one hypothesis for "
    "<object>.` and nothing more. A product action is written only for an event whose gate.state "
    "reads open, after an investigate sentence (a read_source of a source of the rival's cause "
    "kind, declared for the event's segment) for every rival that its gate line lists; an "
    "investigate sentence, wherever it stands, reads `Read the <source> for <segment>: "
    "<observation>` (the source of its own check, written with spaces; <segment> as the values "
    "of its segment, `the total` for all) or, for a split_by, `Split the change by <dimension>: "
    "<observation>`, and orders no product action. A product action cites "
    "the gate entries of the event, states both overlap counts and L, says the log may be "
    "incomplete and names each phrase of gate.unread as not checked. A typed run_check reads "
    "`Run a <check> of <event name> for <share>% of <scope> for <weeks> weeks` (holdout, ramp, "
    "experiment; <scope> is `new <value> players`, with the value of the sentence's segment, "
    "or `new players` for all) or `Run a <check> of <event name> and read the move within <days> "
    "days` (rollback, pause), then `;` and its statements, each a frame or a statement. Its "
    "expect repeats the share, the weeks or the days it writes, holds the metric and the segment "
    "of the sentence, the relation inside_range for a rollback or a pause and none for any other "
    "check, and none in every figure it does not write. A free-text product_action is kind acts, "
    "with check, predicts and expect none; its first clause names the event once and no clause "
    f"holds any of these words: {', '.join(ACT_MARKERS)}; every other clause is a frame or a "
    "statement. Code prints the gate line and a notice beside it, which a person reads before "
    "the action is used.\n"
    "- Retention and splits: "
    "a sentence about a retention metric declares its age and cites the definition entry of "
    "that age; write the age as D<N>, never N-day, and one age to a sentence. A sentence that "
    "quotes a rate effect or a mix effect cites both effects of one split, names the dimension "
    "and says marginal; write `although the rate rose in both <noun>` (or fell) only where the "
    "reversal entry reads yes, citing the overall change, both effects and the rate term of "
    "every segment. A sentence about an event ends its filter with "
    "the installs statement, or says that the installs were not read, as the ledger allows.\n"
    "- The statement after the ledger: code writes it from the data checks, the usual range, the "
    "blockers and the change log. Say no more than it allows, and write a recommendation only "
    "with an action that it lists as allowed."
)
_ASK = "Write the diagnosis of this metric from the ledger above. Return only the JSON object."


def build_request(ledger: Ledger, gates: Gates, closed: ClosedSets) -> Request:
    """Build the draft request: the fenced ledger, what the gates say and the schema of the run."""
    gate_text = "\n".join(["What this diagnosis may say", *statement(gates), "", _ASK])
    return Request(
        stage="draft",
        system=f"{_SYSTEM}\n\n{DATA_HANDLING}",
        content=(
            {"type": "text", "text": fence("evidence ledger", ledger.render())},
            {"type": "text", "text": gate_text},
        ),
        schema=draft_schema(closed),
    )
