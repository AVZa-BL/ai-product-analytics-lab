# Origin: slice 1's report.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: Status, _section, ENTRY_TEXT_CHARS.
# Adapted here: REPORT_VERSION, OUTPUT_NAMES, render_markdown, _headline, _inputs, _mapping,
# _questions, _entry, _sentence, _sentences, _attempt_line, _provenance, _attempts_json,
# _dropped_json, _gates_json, render_json, missing_blockers, write_outputs.
# New here: _blocks, _gate_blocks, _write_part, _fell.
"""The report: diagnosis.md and diagnosis.json from one Diagnosis, the check of the final text and
the files.

Every table is printed by `tables` from ledger entries; this module orders the sections and writes
a line of its own only where no table fits: the headline, Inputs, Questions, the lines that follow
the Mapping block, the sentences of the draft with the entries they cite, and Provenance. A section
is written only when it has something to put in it. A string that a file or a model wrote reaches
the Markdown through `escape_prose` or `code_span`, and the JSON holds it as it is. A run that
stopped for answers prints what it knows.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Final, Literal

from analyst_iv import __version__ as ANALYST_IV_VERSION

from analyst_iv_diagnose import __version__ as VERSION
from analyst_iv_diagnose.computed_table import Computed, number_fact, words_fact
from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Dropped, Sentence
from analyst_iv_diagnose.gates import ACTIONS, EventGate, Gates
from analyst_iv_diagnose.header import HEADER_KEYS, Header
from analyst_iv_diagnose.ledger import InputRecord, Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.parameters import Parameter, Section
from analyst_iv_diagnose.problems import Question
from analyst_iv_diagnose.repair import Attempt, AttemptLog
from analyst_iv_diagnose.tables import (
    checks_table,
    code_span,
    contrast_table,
    data_needs_line,
    events_table,
    fit_line,
    free_text_notice,
    funnel_table,
    gate_line,
    installs_table,
    lifecycle_table,
    looks_line,
    mapping_block,
    movement_table,
    named_cause_row,
    not_shown,
    not_supported,
    onset_lines,
    parameters_table,
    range_table,
    retention_tables,
    split_tables,
    support_line,
    window_before,
)
from analyst_iv_diagnose.tables import escape_prose as escape_prose  # re-exported

Status = Literal["ok", "trimmed", "needs_answers"]
REPORT_VERSION: Final[int] = 1
OUTPUT_NAMES: Final[tuple[str, str]] = ("diagnosis.md", "diagnosis.json")
# A cited entry is printed up to this many characters, then cut.
ENTRY_TEXT_CHARS = 300
_CUT = "..."
# The rules of the verifier, which a draft that was kept has passed: D1 to D19.
_RULES: Final[tuple[str, ...]] = tuple(f"D{n}" for n in range(1, 20))

_NO_MODEL: Final[str] = "no model: the premise and the draft were not requested"
# The kinds of run, by what the run did: what the headline says and what Provenance says.
_RUN_WORDS: Final[dict[str, str]] = {
    "stopped": "stopped: answers are needed",
    "no_model": _NO_MODEL,
    "live": "with a model",
    "replayed": "replayed from {origin} answers",
}
_ANSWER_WORDS: Final[dict[str, str]] = {
    "stopped": "none were used; the run stopped for answers.",
    "no_model": "none were asked (--no-model).",
    "live": "from a live model call; nothing was replayed.",
    "replayed": "replayed from {origin} replay files; no model was called.",
}
_PREMISE_WORDS: Final[dict[str, str]] = {
    "no brief": "no brief",
    "read": "read",
    "none": _NO_MODEL,  # a brief was given and no premise was read
}


@dataclass(frozen=True, kw_only=True)
class Diagnosis:
    """Everything one run produced and the report prints."""

    header: Header | None  # None when a question stopped the run before the header was usable
    records: tuple[InputRecord, ...]
    ledger: Ledger
    computed: Computed | None  # the typed splits: the printed table holds rows beyond the top
    gates: Gates | None
    closed: ClosedSets | None  # the closed sets of a run that drafts
    kept: DraftReport | None  # the draft that passed the checks; None for a run that asked no model
    dropped: tuple[Dropped, ...]  # the sentences that did not
    questions: tuple[Question, ...]
    logs: tuple[AttemptLog, ...]  # the premise task, then the draft
    parameters: tuple[Parameter, ...]  # the rows the run used: the 14 values, then the six lists
    no_model: bool
    replay_origin: str | None = None  # "hand-written", or None for a live run
    notes: tuple[str, ...] = ()  # what was not read, in words: `Inputs.notes`


# ----------------------------------------------------------------------------- Markdown


def _section(title: str, body: list[str]) -> list[str]:
    return [f"## {title}", "", *body, ""]


def render_markdown(diagnosis: Diagnosis) -> str:
    """The sections in order; a section is written only when it has something to put in it."""
    ledger = diagnosis.ledger
    sections = (
        ("Inputs", _inputs(diagnosis)),
        ("Mapping", _mapping(diagnosis)),
        ("Questions", _questions(diagnosis)),
        ("Data checks", checks_table(ledger) if _holds(ledger, "check") else []),
        ("Parameters", parameters_table(_parameter_ledger(diagnosis.parameters))),
        (
            "Premise",
            _blocks(
                [] if diagnosis.gates is None else named_cause_row(ledger, diagnosis.gates),
                _sentences(diagnosis, "premise"),
            ),
        ),
        (
            "What moved",
            _blocks(
                movement_table(ledger) if _holds(ledger, "movement") else [],
                _sentences(diagnosis, "what_moved"),
            ),
        ),
        (
            "Outside the usual range?",
            _blocks(
                range_table(ledger),
                onset_lines(ledger),
                looks_line(ledger),
                _sentences(diagnosis, "range"),
            ),
        ),
        (
            "Where",
            _blocks(split_tables(ledger, diagnosis.computed), _sentences(diagnosis, "where")),
        ),
        ("Funnel", funnel_table(ledger)),
        ("Lifecycle", lifecycle_table(ledger)),
        (
            "Retention",
            _blocks(retention_tables(ledger, diagnosis.computed), contrast_table(ledger)),
        ),
        ("Installs", installs_table(ledger) if _holds(ledger, "retention") else []),
        (
            "What coincides",
            _blocks(
                events_table(ledger), *_gate_blocks(diagnosis), _sentences(diagnosis, "coincides")
            ),
        ),
        ("Reasons", _sentences(diagnosis, "reasons")),
        ("Conclusions", _sentences(diagnosis, "conclusions")),
        ("Recommendations", _sentences(diagnosis, "recommendations")),
        ("Not shown", [] if diagnosis.gates is None else not_shown(diagnosis.gates)),
        ("Not supported", not_supported(diagnosis.dropped)),
        ("Provenance", _provenance(diagnosis)),
    )
    lines = [*_headline(diagnosis), ""]
    for title, body in sections:
        if body:
            lines += _section(title, body)
    return "\n".join(lines).rstrip("\n") + "\n"


def _holds(ledger: Ledger, family: str) -> bool:
    """Whether the ledger holds an entry of the family: a run that stopped holds none computed."""
    return any(family_of(entry.location) == family for entry in ledger)


def _blocks(*blocks: list[str]) -> list[str]:
    """The blocks that have lines, one blank line between them."""
    lines: list[str] = []
    for block in blocks:
        if block:
            lines += ["", *block] if lines else block
    return lines


def _gate_blocks(diagnosis: Diagnosis) -> list[list[str]]:
    """The gate line of every event of the log, a block for each."""
    gates = diagnosis.gates
    return [] if gates is None else [gate_line(gates, g.ev, final=False) for g in gates.events]


def _entry(ledger: Ledger, cite: str) -> str:
    """A cited entry as the reader sees it: id, trust, then its label and text, which are cut at
    ENTRY_TEXT_CHARS. What a file wrote in them is escaped; the JSON holds the whole entry."""
    entry = ledger.get(cite)
    if entry is None:  # the verifier refuses a cite that is no entry before a draft is kept
        raise KeyError(f"{cite} is not in the ledger")
    text = f"{entry.label}: {entry.text}" if entry.label else entry.text
    if len(text) > ENTRY_TEXT_CHARS:
        text = text[:ENTRY_TEXT_CHARS] + _CUT
    return f"{entry.id} [{entry.trust}] {escape_prose(text)}"


def _fell(diagnosis: Diagnosis) -> bool:
    """Whether the headline fell: the sign of the change of its metric over the whole."""
    for entry in diagnosis.ledger:
        if family_of(entry.location) != "movement":
            continue
        keys = parse(entry.location).keys
        if keys["seg"] == "all" and keys["stat"] == "change_pct":
            return entry.value is not None and entry.value < 0
    return False


def _sentence(diagnosis: Diagnosis, sentence: Sentence) -> list[str]:
    """The sentence with its kind, segment and event, a line for each entry it cites (each once)
    and, for a hypothesis in Reasons, its fit line. A recommendation of a free-text action is
    followed by the notice. One that names an event the gates hold is followed by the gate of that
    event, in its final form, after a blank line; a typed `run_check` of an event whose gate is
    open has its support line and its data-needs line before it."""
    tags = [
        sentence.kind,
        *(escape_prose(tag) for tag in (sentence.segment, sentence.event) if tag),
    ]
    lines = [f"- {sentence.id} ({', '.join(tags)}): {escape_prose(sentence.text)}"]
    lines += [f"  - {_entry(diagnosis.ledger, cite)}" for cite in sentence.distinct_cites]
    gates = diagnosis.gates
    if sentence.section == "reasons" and gates is not None:
        lines.append(fit_line(diagnosis.ledger, gates, sentence))
    if sentence.section == "recommendations":
        if sentence.action == "product_action":
            lines.append(f"  {free_text_notice()}")
        if gates is not None and sentence.action in ("run_check", "product_action"):
            held = next((gate for gate in gates.events if gate.ev == sentence.event), None)
            if held is not None:
                if held.open and sentence.action == "run_check" and sentence.expect:
                    lines += [
                        support_line(sentence, fall=_fell(diagnosis)),
                        data_needs_line(sentence.check or ""),
                    ]
                lines += ["", *gate_line(gates, held.ev, final=True)]
    return lines


def _sentences(diagnosis: Diagnosis, section: Section) -> list[str]:
    """The kept sentences of one section, in the order of the answer. Recommendations come in the
    order of their actions (D16), and in the order of the answer within one action."""
    if diagnosis.kept is None:
        return []
    found = diagnosis.kept.in_section(section)
    if section == "recommendations":
        found = tuple(sorted(found, key=lambda sentence: ACTIONS.index(sentence.action)))
    return [line for sentence in found for line in _sentence(diagnosis, sentence)]


def _status(diagnosis: Diagnosis) -> Status:
    if diagnosis.questions:
        return "needs_answers"
    return "trimmed" if diagnosis.dropped else "ok"


def _kind(diagnosis: Diagnosis) -> str:
    """What the run did, as the keys of the two tables of words say it."""
    if diagnosis.questions:
        return "stopped"
    if diagnosis.no_model:
        return "no_model"
    return "live" if diagnosis.replay_origin is None else "replayed"


def _words(table: dict[str, str], diagnosis: Diagnosis) -> str:
    origin = escape_prose(diagnosis.replay_origin or "")
    return table[_kind(diagnosis)].format(origin=origin)


def _headline(diagnosis: Diagnosis) -> list[str]:
    """The title, then the status and the kind of run."""
    title = "# Analyst's IV diagnosis"
    if diagnosis.header is not None:
        title += f": {escape_prose(diagnosis.header.metric)}"
    status = _status(diagnosis)
    if status == "trimmed":
        status = f"trimmed ({len(diagnosis.dropped)} sentence(s) not supported)"
    return [title, "", f"- status: {status}", f"- run: {_words(_RUN_WORDS, diagnosis)}"]


def _inputs(diagnosis: Diagnosis) -> list[str]:
    files = [
        f"- {escape_prose(item.file)}: {item.kind}, {item.bytes:,} bytes, sha256 {item.sha256}"
        for item in diagnosis.records
    ]
    return files + [f"- {escape_prose(note)}" for note in diagnosis.notes]


def _mapping(diagnosis: Diagnosis) -> list[str]:
    """What is known of the header, then what the run did not use of it and the premise."""
    header, computed, gates = diagnosis.header, diagnosis.computed, diagnosis.gates
    if header is None:
        return []
    lines = mapping_block(header, diagnosis.closed, header_source=header.source)
    if computed is not None:  # only a run that read its files can say that a key was not read
        if header.retention is not None and not computed.retention:
            lines.append(f"- not used: {code_span('retention.*')} (no retention table was read)")
        if header.players is not None and computed.lifecycle is None:
            lines.append(f"- not used: {code_span('players.*')} (no players file was read)")
    if gates is not None:
        lines.append(f"- premise: {_PREMISE_WORDS[gates.premise_state]}")
    return lines


def _questions(diagnosis: Diagnosis) -> list[str]:
    return [
        f"- {question.kind}, {code_span(question.path)}: {escape_prose(question.text)}"
        for question in diagnosis.questions
    ]


def _parameter_ledger(parameters: tuple[Parameter, ...]) -> Ledger:
    """The `parameters` entries of the run, written as the ledger's own are: a run that stopped has
    no entry of the computed families, and its report prints the parameters all the same."""
    written = []
    for parameter in parameters:
        location = make("parameters", name=parameter.name, stat=parameter.stat)
        if isinstance(parameter.value, str):
            written.append(words_fact(location, parameter.text))
        else:
            written.append(number_fact(location, parameter.klass, parameter.value))
    return Ledger().extended(written)


def _attempt_line(log: AttemptLog, attempt: Attempt) -> str:
    found = len(attempt.problems)
    outcome = f"{found} problem(s) to repair" if found else "no problems"
    return f"{log.stage} attempt {attempt.number}: {outcome}"


def _provenance(diagnosis: Diagnosis) -> list[str]:
    lines = [
        f"- Analyst's IV Diagnose {VERSION}",
        f"- Analyst's IV {ANALYST_IV_VERSION}",
        f"- Answers: {_words(_ANSWER_WORDS, diagnosis)}",
    ]
    attempts = [_attempt_line(log, a) for log in diagnosis.logs for a in log.attempts]
    if attempts:
        lines += ["", "Model calls:", "", *[f"- {line}" for line in attempts]]
    return lines


# ----------------------------------------------------------------------------- JSON


def _header_values(header: Header) -> dict[str, str]:
    """The keys of the header that hold a value, in the order of HEADER_KEYS: the values that
    `tables.mapping_block` prints, as they are."""
    values: dict[str, str | None] = {
        "metric": header.metric,
        "headline": header.headline,
        "definition": header.definition,
        "current": header.current.iso(),
        "base": header.base.iso(),
        "basis": header.basis,
        "aggregation": header.aggregation,
        "as_of": header.as_of.isoformat(),
        "data_through": header.data_through,
        "time_zone": header.time_zone,
        "funnel_steps": " > ".join(header.funnel_steps),
    }
    if (retention := header.retention) is not None:
        values |= {
            "retention.metric": retention.metric,
            "retention.kind": retention.kind,
            "retention.return_event": retention.return_event,
            "retention.anchor_event": retention.anchor_event,
            "retention.denominator": retention.denominator,
            "retention.window_model": retention.window_model,
            "retention.lag_days": str(retention.lag_days),
            "retention.ages": ", ".join(str(age) for age in retention.ages),
        }
    if (players := header.players) is not None:
        values |= {"players.active": players.active, "players.first_seen": players.first_seen}
    return {key: value for key in HEADER_KEYS if (value := values.get(key))}


def _mapping_json(diagnosis: Diagnosis) -> dict[str, Any]:
    header, gates = diagnosis.header, diagnosis.gates
    known: dict[str, Any] = dict.fromkeys(("header", "source", "windows", "basis"))
    if header is not None:
        before = window_before(header.base)
        known = {
            "header": _header_values(header),
            "source": header.source,
            "windows": {
                "current": header.current.iso(),
                "base": header.base.iso(),
                "before": None if before is None else before.iso(),
            },
            "basis": header.basis,
        }
    return {
        **known,
        "premise_state": None if gates is None else gates.premise_state,
        "closed_sets": None if diagnosis.closed is None else asdict(diagnosis.closed),
    }


def _event_json(event: EventGate) -> dict[str, Any]:
    return {
        "ev": event.ev,
        "state": event.state,
        "open": event.open,
        "conditions": [asdict(condition) for condition in event.conditions],
        "rivals": [asdict(rival) for rival in event.rivals],
        "fits": [asdict(fit) for fit in event.fits],
        "unread": list(event.unread),
        "line": event.line,
    }


def _gates_json(gates: Gates) -> dict[str, Any]:
    return {
        "checks": [
            {"name": c.name, "state": c.state, "reason": c.reason, "needs": c.needs}
            for c in gates.checks
        ],
        "range": asdict(gates.range),
        "blockers": [asdict(blocker) for blocker in gates.blockers],
        "premise_state": gates.premise_state,
        "actions": list(gates.actions),
        "events": [_event_json(event) for event in gates.events],
    }


def _attempts_json(diagnosis: Diagnosis) -> list[dict[str, Any]]:
    return [
        {
            "stage": log.stage,
            "attempts": [
                {
                    "number": a.number,
                    "model": a.response.model,
                    "answer": a.response.text,
                    "problems": [problem.line() for problem in a.problems],
                    "feedback_sent": list(a.feedback_sent),
                }
                for a in log.attempts
            ],
        }
        for log in diagnosis.logs
    ]


def _dropped_json(diagnosis: Diagnosis) -> list[dict[str, Any]]:
    """The dropped sentences by number, section and the code and place of each problem: not their
    text, and not the words of a problem. The raw answers are in `attempts`."""
    return [
        {
            "id": item.sentence.id,
            "section": item.sentence.section,
            "problems": [{"code": p.code, "where": p.where} for p in item.problems],
        }
        for item in diagnosis.dropped
    ]


def _default(value: object) -> str:
    """What `json.dumps` cannot write itself: a Fraction is the string `numerator/denominator`."""
    if isinstance(value, Fraction):
        return f"{value.numerator}/{value.denominator}"
    raise TypeError(f"{type(value).__name__} is not JSON serializable")


def render_json(diagnosis: Diagnosis) -> str:
    """The text of diagnosis.json: fixed key order, indent 2, no NaN, one final newline.

    The keys, in this order, are report_version, analyst_iv_diagnose_version, analyst_iv_version,
    status, replay_origin, inputs, mapping, questions, parameters, gates, ledger, sentences,
    dropped, verification and attempts. A run that stopped has the same keys, with gates null.
    The text of a file or a model is written as it is; a lone surrogate, which UTF-8 cannot write,
    is written as the JSON escape that reads back as the same string."""
    kept = diagnosis.kept
    document = {
        "report_version": REPORT_VERSION,
        "analyst_iv_diagnose_version": VERSION,
        "analyst_iv_version": ANALYST_IV_VERSION,
        "status": _status(diagnosis),
        "replay_origin": diagnosis.replay_origin,
        "inputs": [
            {"file": i.file, "kind": i.kind, "bytes": i.bytes, "sha256": i.sha256}
            for i in diagnosis.records
        ],
        "mapping": _mapping_json(diagnosis),
        "questions": [asdict(question) for question in diagnosis.questions],
        "parameters": [
            {"name": p.name, "stat": p.stat, "text": p.text, "used_by": p.used_by, "note": p.note}
            for p in diagnosis.parameters
        ],
        "gates": None if diagnosis.gates is None else _gates_json(diagnosis.gates),
        "ledger": diagnosis.ledger.to_json(),
        "sentences": [] if kept is None else [asdict(sentence) for sentence in kept.sentences],
        "dropped": _dropped_json(diagnosis),
        "verification": {
            "rules": [] if kept is None else list(_RULES),
            "problems_left": [],
            "blockers_missing": [],
        },
        "attempts": _attempts_json(diagnosis),
    }
    text = json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False, default=_default)
    return (text + "\n").encode("utf-8", "backslashreplace").decode("utf-8")


# ----------------------------------------------------------------------------- the final text


def missing_blockers(text: str, must_hold: tuple[str, ...]) -> tuple[str, ...]:
    """The lines of `must_hold` that the final text does not print, in their order.

    A line is printed when some line of the text equals it once both are stripped: naming it in a
    sentence, quoting it or going on after it is not printing it. The text is cut at newlines
    only, so that a line separator inside a line (U+2028) cannot start a line of its own. The
    caller builds `must_hold` from the lines it made (the blocker lines, later the notices and
    the gate lines); a result that is not empty is a bug of the run, not a problem of a sentence.
    """
    held = {line.strip() for line in text.split("\n")}
    return tuple(line for line in must_hold if line.strip() not in held)


def _write_part(part: Path, text: str) -> None:
    """Write the text into a new file at `part`, never through a link that stands there: what stands
    at the name (a run that was killed left it, or someone planted it) is removed first, a link
    itself and not what it points to, and the file is created exclusively, which refuses a link
    that is planted after the removal."""
    part.unlink(missing_ok=True)
    descriptor = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(text)


def write_outputs(
    diagnosis: Diagnosis, out_dir: str | Path, *, force: bool = False
) -> tuple[str, ...]:
    """Write diagnosis.md and diagnosis.json into out_dir; refuse to replace results without force.

    Both texts are made, and the folder is looked at, before anything is written, so a report
    that cannot be made leaves nothing, not even the folder. The two files are then written under
    temporary names, which needs permission to create new files in the folder, and renamed one
    after the other. A write that fails before the renames leaves no half-written file and the
    old results as they were. If the second rename fails (a full disk, a directory or an
    immutable file where diagnosis.json goes) the first file is in place already: a new
    diagnosis.md without a diagnosis.json or, with force, beside the old diagnosis.json. Nothing
    is rolled back (a rollback could fail too); the error names the file, and a run with force
    after the cause is mended replaces both. The folder may stay, empty, when it was made.

    Raises FileExistsError("{out_dir} already holds results; use --force to replace them").
    Returns the names written.
    """
    folder = Path(out_dir)
    if not force and any((folder / name).exists() for name in OUTPUT_NAMES):
        raise FileExistsError(f"{out_dir} already holds results; use --force to replace them")
    texts = (render_markdown(diagnosis), render_json(diagnosis))
    folder.mkdir(parents=True, exist_ok=True)
    parts = [folder / f".{name}.part" for name in OUTPUT_NAMES]
    try:
        for part, text in zip(parts, texts, strict=True):
            _write_part(part, text)
        for part, name in zip(parts, OUTPUT_NAMES, strict=True):
            os.replace(part, folder / name)
    finally:
        for part in parts:
            part.unlink(missing_ok=True)
    return OUTPUT_NAMES
