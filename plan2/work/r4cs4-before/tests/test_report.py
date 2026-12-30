"""What the report prints and writes: the sections of the case in their order, the headline and the
kinds of run, a run that stopped for answers, the keys and the values of diagnosis.json, text from a
file that cannot make structure, the check of the final text, and the files on disk.

The case's own files are the fixture, read the way the tests of the tables read them, and a
Diagnosis is built by hand around them. A table is compared with the function of `tables` that
prints it, so that the report is tested on where it puts a table and not on the table; every other
expected line is typed here. Nothing here needs a network, a key or a model.
"""

import json
import os
import re
import unicodedata
from dataclasses import FrozenInstanceError, asdict, replace
from fractions import Fraction
from pathlib import Path

import pytest
from analyst_iv.proposers import Response

from analyst_iv_diagnose.computed_table import Computed, facts, withheld_ids
from analyst_iv_diagnose.decompose import analyse
from analyst_iv_diagnose.draft import Dropped, Sentence
from analyst_iv_diagnose.gates import (
    Condition,
    EventGate,
    RangeView,
    blockers_printed,
    compute_gates,
)
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.hypotheses import Fit, Rival
from analyst_iv_diagnose.ledger import InputRecord, Ledger
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.periods import build_windows, parse_period
from analyst_iv_diagnose.problems import Problem, Question
from analyst_iv_diagnose.quality import run_checks, window_shape_questions
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.repair import Attempt, AttemptLog
from analyst_iv_diagnose.report import (
    OUTPUT_NAMES,
    Diagnosis,
    missing_blockers,
    render_json,
    render_markdown,
    write_outputs,
)
from analyst_iv_diagnose.tables import (
    blocker_line,
    checks_table,
    movement_table,
    not_shown,
    parameters_table,
    split_tables,
)
from tests.blanks import BLANK_CHARACTERS
from tests.case_data import file_set

HASH = "ab" * 32
RECORDS = (
    InputRecord(file="header.md", sha256=HASH, bytes=1234, kind="text"),
    InputRecord(file="breakdown.csv", sha256=HASH[::-1], bytes=56_789, kind="csv"),
)
QUESTION = Question(kind="missing", path="header.as_of", text="the header has no as_of; give it")
DROPPED = Dropped(
    sentence=Sentence(
        id="S1",
        section="where",
        text="a sentence",
        cites=(),
        kind="describes",
        metric=None,
        windows=None,
        segment=None,
        event=None,
        age=None,
        cause_kind=None,
        predicts=None,
        check=None,
        expect=None,
        action=None,
    ),
    problems=(Problem(code="D5", where="S1", message="a segment is not cited"),),
)
NO_MODEL = "no model: the premise and the draft were not requested"
STOPPED = ["- status: needs_answers", "- run: stopped: answers are needed"]
RETENTION_UNUSED = "- not used: `retention.*` (no retention table was read)"
PLAYERS_UNUSED = "- not used: `players.*` (no players file was read)"
CAFE = "Caf" + chr(0xE9) + " " + chr(0x2603)  # an accented letter and a snowman

# ----------------------------------------------------------------------------- builders


def header_read(*, drop=()):
    """The case's header file read by the real reader, without the lines that start with `drop`."""
    path = file_set("A")["header"]
    text = path.read_text()
    kept = [line for line in text.splitlines(keepends=True) if not line.startswith(drop)]
    return read_header("".join(kept), source=path.name, flags={})


def ledger_of(computed):
    """The entries of a run, withheld as its failed checks and its floors say."""
    ledger = Ledger().extended(facts(computed))
    return ledger.withhold(withheld_ids(ledger, computed))


@pytest.fixture(scope="module")
def run():
    """A run of the case with no model, as a run builds it: the header, the breakdown and the
    seven checks read by the real readers, the entries withheld as the checks say, and the gates
    read from the ledger."""
    read = header_read()
    header = read.header
    windows = build_windows(header.current, header.base, header.basis)
    path = file_set("A")["breakdown"]
    data = read_breakdown(read_table(path.name, path.read_bytes()), header)
    analysis = analyse(data, windows, header)
    computed = Computed(
        header=header,
        windows=windows,
        checks=run_checks(header, windows, data),
        movements=(analysis.movement,),
        additive=analysis.additive,
    )
    ledger = Ledger().extended(read.facts).extended(facts(computed))
    ledger = ledger.withhold(withheld_ids(ledger, computed))
    return Diagnosis(
        header=header,
        records=RECORDS,
        ledger=ledger,
        computed=computed,
        gates=compute_gates(ledger, header=header, events=(), has_brief=False),
        closed=None,
        kept=None,
        dropped=(),
        questions=(),
        logs=(),
        parameters=PARAMETERS,
        no_model=True,
    )


@pytest.fixture
def versions(monkeypatch):
    """Two different version strings, so that a report that swaps them is seen."""
    monkeypatch.setattr("analyst_iv_diagnose.report.VERSION", "4.5.6")
    monkeypatch.setattr("analyst_iv_diagnose.report.ANALYST_IV_VERSION", "1.2.3")


def stop(run, kind):
    """What a run that stopped for answers holds: the parsed lines of the header, the questions,
    and nothing computed. It stays a run with no model: that flag does not change what stopped."""
    if kind == "no-as-of":
        read = header_read(drop=("as_of:",))
        header, questions = read.header, read.questions
    else:
        header = replace(run.header, current=parse_period("2026-11-23..2026-11-25"))
        read, questions = header_read(), window_shape_questions(header)
    return replace(
        run,
        header=header,
        ledger=Ledger().extended(read.facts),
        computed=None,
        gates=None,
        questions=questions,
    )


def attempt(text, number=1, *, problems=(), feedback=()):
    response = Response(text=text, model="replay")
    return Attempt(
        number=number,
        response=response,
        problems=tuple(problems),
        feedback_sent=tuple(feedback),
    )


def log(stage, *attempts):
    return AttemptLog(stage=stage, attempts=attempts)


def headings(markdown):
    return [line for line in markdown.split("\n") if line.startswith("#")]


def section(markdown, title):
    """The lines of a section, without its heading and the blank line on each side."""
    lines = markdown.split("\n")
    start = lines.index(f"## {title}") + 1
    end = next((n for n in range(start, len(lines)) if lines[n].startswith("## ")), len(lines))
    return lines[start + 1 : end - 1]


# ----------------------------------------------------------------------------- the case


def test_the_tables_of_the_case_come_under_their_headings_in_the_order_of_the_report(run):
    markdown = render_markdown(run)
    lines = markdown.split("\n")

    assert markdown.endswith("\n") and not markdown.endswith("\n\n")
    assert headings(markdown) == [
        "# Analyst's IV diagnosis: Daily active players",
        *(
            f"## {title}"
            for title in (
                "Inputs",
                "Mapping",
                "Data checks",
                "Parameters",
                "What moved",
                "Where",
                "Not shown",
                "Provenance",
            )
        ),
    ]
    assert section(markdown, "Data checks") == checks_table(run.ledger)
    assert section(markdown, "Parameters") == parameters_table(run.ledger)
    assert section(markdown, "What moved") == movement_table(run.ledger)
    assert section(markdown, "Where") == split_tables(run.ledger, run.computed)
    assert section(markdown, "Not shown") == not_shown(run.gates)
    # the figures of the case, typed: the tables are the ledger's, not figures made again here
    for line in (
        "3 passed, 0 failed, 4 not checkable",
        "| `n_min` | 4 | the usual range | the rank is refused below it |",
        "| Daily active players | current against base | 5688.7 | 5234.4 | -454.3 | -7.99 |",
        "| iOS | 4048.1 | 3559.7 | -488.4 | -12.07 | -0.085859 | 107.5 | 71.2 | 68.0 | 1 |",
        "- time_of_year: time of year was not assessed. "
        "Clears with: not assessed: no annual seasonality or holiday model.",
    ):
        assert line in lines


def test_the_report_opens_with_the_metric_the_status_and_the_inputs_with_their_hashes(run):
    notes = ("brief.docx: 2 picture(s) not read",)

    lines = render_markdown(replace(run, notes=notes)).split("\n")

    assert lines[:14] == [
        "# Analyst's IV diagnosis: Daily active players",
        "",
        "- status: ok",
        f"- run: {NO_MODEL}",
        "",
        "## Inputs",
        "",
        f"- header.md: text, 1,234 bytes, sha256 {HASH}",
        f"- breakdown.csv: csv, 56,789 bytes, sha256 {HASH[::-1]}",
        "- brief.docx: 2 picture(s) not read",
        "",
        "## Mapping",
        "",
        "- header (source: `header.md`)",
    ]


@pytest.mark.parametrize(
    ("changes", "status", "kind", "word"),
    [
        pytest.param({"no_model": False}, "ok", "with a model", "ok", id="live"),
        pytest.param(
            {"no_model": False, "replay_origin": "hand-written"},
            "ok",
            "replayed from hand-written answers",
            "ok",
            id="replayed",
        ),
        pytest.param(
            {"no_model": False, "dropped": (DROPPED, DROPPED)},
            "trimmed (2 sentence(s) not supported)",
            "with a model",
            "trimmed",
            id="two-sentences-dropped",
        ),
        pytest.param(
            {"no_model": False, "replay_origin": "hand-written", "questions": (QUESTION,)},
            "needs_answers",
            "stopped: answers are needed",
            "needs_answers",
            id="stopped",
        ),
    ],
)
def test_the_headline_says_the_status_and_the_kind_of_run(run, changes, status, kind, word):
    diagnosis = replace(run, **changes)

    assert render_markdown(diagnosis).split("\n")[2:4] == [f"- status: {status}", f"- run: {kind}"]
    assert json.loads(render_json(diagnosis))["status"] == word


@pytest.mark.parametrize(
    ("keys", "read", "state", "tail"),
    [
        pytest.param(
            True,
            {},
            "no brief",
            [RETENTION_UNUSED, PLAYERS_UNUSED, "- premise: no brief"],
            id="the-keys-of-the-case-name-files-that-were-not-read",
        ),
        pytest.param(
            True,
            {"retention": (object(),)},
            "no brief",
            [PLAYERS_UNUSED, "- premise: no brief"],
            id="the-retention-table-was-read",
        ),
        pytest.param(
            True,
            {"lifecycle": ()},
            "no brief",
            [RETENTION_UNUSED, "- premise: no brief"],
            id="the-players-file-was-read",
        ),
        pytest.param(
            True,
            {"retention": (object(),), "lifecycle": ()},
            "read",
            ["- premise: read"],
            id="both-were-read-and-so-was-the-premise",
        ),
        pytest.param(
            False, {}, "no brief", ["- premise: no brief"], id="the-header-has-no-such-keys"
        ),
        pytest.param(
            False, {}, "none", [f"- premise: {NO_MODEL}"], id="a-brief-was-given-and-no-model-ran"
        ),
    ],
)
def test_the_mapping_says_what_the_run_did_not_use_and_the_state_of_the_premise(
    run, keys, read, state, tail
):
    header = run.header if keys else replace(run.header, retention=None, players=None)
    diagnosis = replace(
        run,
        header=header,
        computed=replace(run.computed, **read),
        gates=replace(run.gates, premise_state=state),
    )

    mapping = section(render_markdown(diagnosis), "Mapping")

    assert mapping[mapping.index("- basis: week_over_week") + 1 :] == tail


# ----------------------------------------------------------------------------- stopped, absent


@pytest.mark.parametrize(
    ("kind", "title", "titles", "question"),
    [
        pytest.param(
            "no-as-of",
            "# Analyst's IV diagnosis",
            ("Inputs", "Questions", "Parameters", "Provenance"),
            "- missing, `header.as_of`: the header has no as_of; give the date of the export "
            "(an ISO date such as 2026-12-01)",
            id="the-header-is-not-complete",
        ),
        pytest.param(
            "three-day-window",
            "# Analyst's IV diagnosis: Daily active players",
            ("Inputs", "Mapping", "Questions", "Parameters", "Provenance"),
            "- data, `header.current`: current 2026-11-23..2026-11-25 is a 3-day window; "
            "a window is 7 days or 1 day",
            id="a-window-is-not-a-week",
        ),
    ],
)
def test_a_run_that_stopped_for_answers_prints_what_is_known_and_the_questions(
    run, kind, title, titles, question
):
    stopped = stop(run, kind)

    markdown = render_markdown(stopped)

    assert headings(markdown) == [title, *(f"## {name}" for name in titles)]
    assert markdown.split("\n")[2:4] == STOPPED
    assert section(markdown, "Questions") == [question]
    # the parameters of the run: its ledger holds no entry of them, and the case's does
    assert section(markdown, "Parameters") == parameters_table(run.ledger)
    if "Mapping" in titles:  # only what is known: no premise state, nothing about unused keys
        assert not [line for line in section(markdown, "Mapping") if line.startswith("- not used")]
        assert "- premise" not in "\n".join(section(markdown, "Mapping"))
    data = json.loads(render_json(stopped))
    assert list(data) == list(json.loads(render_json(run)))  # the same keys as any run
    assert (data["status"], data["gates"], data["sentences"]) == ("needs_answers", None, [])
    assert data["questions"] == [asdict(q) for q in stopped.questions]
    assert len(data["parameters"]) == 20 and data["ledger"] == stopped.ledger.to_json()
    assert (data["mapping"]["header"] is None) == (kind == "no-as-of")
    assert data["mapping"]["premise_state"] is None and data["mapping"]["closed_sets"] is None


def without(run, part):
    """The case with one part of what a section prints taken away."""
    computed = run.computed
    if part == "blockers":
        return replace(run, gates=replace(run.gates, blockers=()))
    if part == "inputs":
        return replace(run, records=())
    computed = replace(computed, **{part: ()})
    return replace(run, computed=computed, ledger=ledger_of(computed))


@pytest.mark.parametrize(
    ("part", "title"),
    [
        pytest.param("blockers", "Not shown", id="no-blocker"),
        pytest.param("inputs", "Inputs", id="no-file-and-no-note"),
        pytest.param("additive", "Where", id="no-split"),
        pytest.param("movements", "What moved", id="no-movement"),
    ],
)
def test_a_section_is_written_only_when_it_has_something_to_put_in_it(run, part, title):
    kept = [line for line in headings(render_markdown(run)) if line != f"## {title}"]

    assert headings(render_markdown(without(run, part))) == kept


# ----------------------------------------------------------------------------- provenance


@pytest.mark.parametrize(
    ("changes", "answers"),
    [
        pytest.param({}, "- Answers: none were asked (--no-model).", id="no-model"),
        pytest.param(
            {"no_model": False},
            "- Answers: from a live model call; nothing was replayed.",
            id="live",
        ),
        pytest.param(
            {"no_model": False, "replay_origin": "hand-written"},
            "- Answers: replayed from hand-written replay files; no model was called.",
            id="replayed",
        ),
        pytest.param(
            {"no_model": False, "replay_origin": "hand-written", "questions": (QUESTION,)},
            "- Answers: none were used; the run stopped for answers.",
            id="stopped",
        ),
    ],
)
def test_the_provenance_names_the_two_versions_and_where_the_answers_came_from(
    run, versions, changes, answers
):
    provenance = section(render_markdown(replace(run, **changes)), "Provenance")

    assert provenance == ["- Analyst's IV Diagnose 4.5.6", "- Analyst's IV 1.2.3", answers]


def test_every_attempt_is_a_line_of_the_provenance_and_its_raw_answer_is_kept_in_the_json(run):
    problem = Problem(code="V3", where="S2", message="a figure is unclear")
    first = attempt('{"a": 1}', problems=[problem])
    second = attempt("{}", 2, feedback=[problem.line()])
    diagnosis = replace(
        run, no_model=False, logs=(log("mapping", first, second), log("draft", attempt("{}")))
    )

    markdown = render_markdown(diagnosis)

    assert section(markdown, "Provenance")[3:] == [
        "",
        "Model calls:",
        "",
        "- mapping attempt 1: 1 problem(s) to repair",
        "- mapping attempt 2: no problems",
        "- draft attempt 1: no problems",
    ]
    assert "a figure is unclear" not in markdown  # counts, never the text of a problem
    model = "replay"
    assert json.loads(render_json(diagnosis))["attempts"] == [
        {
            "stage": "mapping",
            "attempts": [
                {
                    "number": 1,
                    "model": model,
                    "answer": '{"a": 1}',
                    "problems": ["[V3] S2: a figure is unclear"],
                    "feedback_sent": [],
                },
                {
                    "number": 2,
                    "model": model,
                    "answer": "{}",
                    "problems": [],
                    "feedback_sent": ["[V3] S2: a figure is unclear"],
                },
            ],
        },
        {
            "stage": "draft",
            "attempts": [
                {
                    "number": 1,
                    "model": model,
                    "answer": "{}",
                    "problems": [],
                    "feedback_sent": [],
                }
            ],
        },
    ]


# ----------------------------------------------------------------------------- JSON

NOT_READ = Fit(
    predicts="new_players_move_with_movement",
    state="cannot_say",
    unread="new players were not read",
    reads=(),
    scope="all",
    detail="new players were not read",
)
OPPOSITE = Fit(
    predicts="rate_moves_with_movement",
    state="does_not_fit",
    unread=None,
    reads=("E71", "E73"),
    scope="platform=iOS",
    detail="the point estimate has the opposite sign",
)
EVENT = EventGate(
    ev="ev1",
    conditions=(
        Condition(number=1, state="pass", text="the headline is beyond all earlier changes"),
    ),
    state="closed at condition 2: the base window is unusual",
    open=False,
    rivals=(
        Rival(
            ev="acquisition",
            cause_kind="acquisition",
            predicts="new_players_move_with_movement",
            fit=NOT_READ,
            sources=("acquisition_calendar", "marketing_calendar"),
        ),
    ),
    fits=(OPPOSITE,),
    unread=("players tie-out",),
    line="ev1: 1 pass; 2 FAIL",
)
RANGE = RangeView(
    position=Fraction(3), n=12, p_min=Fraction(1, 20), base_position=None, base_window_unusual=False
)
KEYS = {
    "report": "report_version analyst_iv_diagnose_version analyst_iv_version status replay_origin"
    " inputs mapping questions parameters gates ledger sentences dropped verification attempts",
    "input": "file kind bytes sha256",
    "mapping": "header source windows basis premise_state closed_sets",
    "windows": "current base before",
    "question": "kind path text",
    "parameter": "name stat text used_by note",
    "gates": "checks range blockers premise_state actions events",
    "check": "name state reason needs",
    "range": "position n p_min base_position base_window_unusual",
    "blocker": "code text clears where",
    "event": "ev state open conditions rivals fits unread line",
    "rival": "ev cause_kind predicts fit sources",
    "fit": "predicts state unread reads scope detail",
    "condition": "number state text",
    "ledger": "id label text value unit file location trust withheld",
    "verification": "rules problems_left blockers_missing",
    "log": "stage attempts",
    "attempt": "number model answer problems feedback_sent",
}


def test_the_json_has_the_keys_of_the_contract_in_order(run):
    gates = replace(run.gates, range=RANGE, events=(EVENT,))
    sink = replace(run, gates=gates, questions=(QUESTION,), logs=(log("draft", attempt("{}")),))

    raw = render_json(sink)
    data = json.loads(raw)

    event = data["gates"]["events"][0]
    nodes = [
        (data, "report"),
        (data["inputs"][0], "input"),
        (data["mapping"], "mapping"),
        (data["mapping"]["windows"], "windows"),
        (data["questions"][0], "question"),
        (data["parameters"][0], "parameter"),
        (data["gates"], "gates"),
        (data["gates"]["checks"][0], "check"),
        (data["gates"]["range"], "range"),
        (data["gates"]["blockers"][0], "blocker"),
        (event, "event"),
        (event["conditions"][0], "condition"),
        (event["rivals"][0], "rival"),
        (event["rivals"][0]["fit"], "fit"),
        (event["fits"][0], "fit"),
        (data["ledger"][0], "ledger"),
        (data["verification"], "verification"),
        (data["attempts"][0], "log"),
        (data["attempts"][0]["attempts"][0], "attempt"),
    ]
    assert raw.endswith("}\n") and raw.split("\n")[1].startswith('  "')  # indent 2, one newline
    assert [list(node) for node, _ in nodes] == [KEYS[name].split() for _, name in nodes]


HEADER = {
    "metric": "Daily active players",
    "headline": "breakdown",
    "definition": "distinct players with at least one session on a UTC calendar day, per day; "
    "weekly figure is the mean of the seven daily values",
    "current": "2026-11-23..2026-11-29",
    "base": "2026-11-16..2026-11-22",
    "basis": "week_over_week",
    "aggregation": "mean",
    "as_of": "2026-12-01",
    "time_zone": "UTC",
    "retention.metric": "D1 retention of installs",
    "retention.kind": "on",
    "retention.return_event": "any session",
    "retention.anchor_event": "install",
    "retention.denominator": "all_installs",
    "retention.window_model": "calendar",
    "retention.lag_days": "0",
    "retention.ages": "1",
    "players.active": "at least one session on the UTC calendar day",
    "players.first_seen": "the UTC date of the first session",
}


def test_the_json_holds_what_the_report_says(run, versions):
    diagnosis = replace(run, gates=replace(run.gates, range=RANGE, events=(EVENT,)))

    data = json.loads(render_json(diagnosis), parse_constant=lambda name: pytest.fail(name))

    assert [data[key] for key in list(data)[:5]] == [1, "4.5.6", "1.2.3", "ok", None]
    assert data["inputs"] == [
        {"file": "header.md", "kind": "text", "bytes": 1234, "sha256": HASH},
        {"file": "breakdown.csv", "kind": "csv", "bytes": 56789, "sha256": HASH[::-1]},
    ]
    mapping = data["mapping"]
    assert list(mapping["header"].items()) == list(HEADER.items())
    assert mapping["source"] == "header.md" and mapping["basis"] == "week_over_week"
    assert mapping["windows"] == {
        "current": "2026-11-23..2026-11-29",
        "base": "2026-11-16..2026-11-22",
        "before": "2026-11-09..2026-11-15",
    }
    assert (mapping["premise_state"], mapping["closed_sets"]) == ("no brief", None)
    assert data["questions"] == []
    assert [row["name"] for row in data["parameters"]] == [p.name for p in PARAMETERS]
    assert data["parameters"][0] == {
        "name": "n_min",
        "stat": "value",
        "text": "4",
        "used_by": "the usual range",
        "note": "the rank is refused below it",
    }
    gates = data["gates"]
    assert gates["range"] == {
        "position": "3/1",
        "n": 12,
        "p_min": "1/20",
        "base_position": None,
        "base_window_unusual": False,
    }
    assert [(row["name"], row["state"]) for row in gates["checks"]] == [
        ("window_shape", "passed"),
        ("partial_window", "not_checkable"),
        ("rows_complete", "passed"),
        ("parts_sum_to_total", "passed"),
        ("late_arriving_data", "not_checkable"),
        ("definition_or_tracking_change", "not_checkable"),
        ("players_tie_out", "not_checkable"),
    ]
    assert gates["checks"][1] == {
        "name": "partial_window",
        "state": "not_checkable",
        "reason": "data_through is not given: date arithmetic alone cannot show that the last day "
        "is complete",
        "needs": "data_through in the header",
    }
    printed = blockers_printed(run.gates)
    assert [row["code"] for row in gates["blockers"]] == [b.code for b in printed]
    assert gates["blockers"][0] == {
        "code": "check_not_checkable",
        "text": "the check partial window could not be run: data_through is not given: date "
        "arithmetic alone cannot show that the last day is complete",
        "clears": "data_through in the header",
        "where": "partial_window",
    }
    assert (gates["premise_state"], gates["actions"]) == ("no brief", ["provide_data"])
    assert gates["events"] == [
        {
            "ev": "ev1",
            "state": "closed at condition 2: the base window is unusual",
            "open": False,
            "conditions": [
                {"number": 1, "state": "pass", "text": "the headline is beyond all earlier changes"}
            ],
            "rivals": [
                {
                    "ev": "acquisition",
                    "cause_kind": "acquisition",
                    "predicts": "new_players_move_with_movement",
                    "fit": {
                        "predicts": "new_players_move_with_movement",
                        "state": "cannot_say",
                        "unread": "new players were not read",
                        "reads": [],
                        "scope": "all",
                        "detail": "new players were not read",
                    },
                    "sources": ["acquisition_calendar", "marketing_calendar"],
                }
            ],
            "fits": [
                {
                    "predicts": "rate_moves_with_movement",
                    "state": "does_not_fit",
                    "unread": None,
                    "reads": ["E71", "E73"],
                    "scope": "platform=iOS",
                    "detail": "the point estimate has the opposite sign",
                }
            ],
            "unread": ["players tie-out"],
            "line": "ev1: 1 pass; 2 FAIL",
        }
    ]
    assert data["ledger"] == run.ledger.to_json()
    assert (data["sentences"], data["dropped"], data["attempts"]) == ([], [], [])
    assert data["verification"] == {"rules": [], "problems_left": [], "blockers_missing": []}


def test_the_json_header_holds_the_keys_that_the_header_of_the_case_does_not_give(run):
    header = replace(
        run.header,
        data_through="2026-11-29T14:00",
        funnel_steps=("install", "tutorial", "purchase"),
        retention=replace(run.header.retention, ages=(1, 7)),
    )

    held = json.loads(render_json(replace(run, header=header)))["mapping"]["header"]

    assert [held[key] for key in ("data_through", "funnel_steps", "retention.ages")] == [
        "2026-11-29T14:00",
        "install > tutorial > purchase",
        "1, 7",
    ]
    keys = list(held)
    assert keys.index("data_through") == keys.index("as_of") + 1
    assert keys.index("funnel_steps") == keys.index("time_zone") + 1


def test_the_json_writes_text_as_it_is(run):
    raw = render_json(replace(run, header=replace(run.header, metric=CAFE)))

    assert CAFE in raw and json.loads(raw)["mapping"]["header"]["metric"] == CAFE  # not escapes


@pytest.mark.parametrize(
    ("value", "error", "message"),
    [
        pytest.param(float("nan"), ValueError, "not JSON compliant", id="a-number-that-is-not-one"),
        pytest.param(object(), TypeError, "not JSON serializable", id="a-type-it-does-not-know"),
    ],
)
def test_the_json_refuses_what_it_cannot_write_and_does_not_guess(run, value, error, message):
    gates = replace(run.gates, range=replace(RANGE, position=value))

    with pytest.raises(error, match=message):
        render_json(replace(run, gates=gates))


# ----------------------------------------------------------------------------- hostile text

LINE_SEPARATOR, ZERO_WIDTH_SPACE, RIGHT_TO_LEFT = chr(0x2028), chr(0x200B), chr(0x202E)
WORD_JOINER, BYTE_ORDER_MARK = chr(0x2060), chr(0xFEFF)
# Drawn as nothing or as a blank: one character of every range of the default-ignorable code points
# and the Braille blank.
BLANK_LOOKING = "".join(BLANK_CHARACTERS)
HOSTILE = {
    "block-markers": "- injected item\n1. numbered\n+ plus\n> quoted\n# Injected heading",
    "links-and-images": "[click here](http://evil.example) ![logo](http://evil.example/x.png)",
    "html": "<img src=x onerror=alert(1)><b>bold</b>",
    "backticks": "x`` ` ``` y",
    "table-bar": "a | b |\n| --- | --- |",
    "newline": f"one\r\ntwo{LINE_SEPARATOR}three{chr(0x85)}four\n## Two",
    "control-zero-width-and-blank-looking": (
        f"a{chr(0x1B)}[31m{chr(0)}b{ZERO_WIDTH_SPACE}c{RIGHT_TO_LEFT}d{WORD_JOINER}e"
        f"{BYTE_ORDER_MARK}{chr(7)}\tf" + f"g{BLANK_LOOKING}h"
    ),
    "lone-surrogate": "x" + chr(0xD800) + "y",
    "emphasis": "*bold* ~~struck~~ __under__ _it_",
    "backslash": "\\[click\\](http://evil.example) and a last one\\",
    # a GitHub-flavoured renderer makes a link of each of the first three and math of the fourth
    "bare-url": "see http://evil.example/x?a=1 now",
    "www-host": "see www.evil.example now",
    "email-address": "write a@b.example now",
    "dollar-math": "cost $$x$$ and $y$",
    # a renderer turns a reference into the character, here a digit, a sign and a tag
    "character-references": "&#x39;&#x39;.5&#x25; &amp; &lt;b&gt;bold&lt;/b&gt; &#10;&#35; heading",
}
BLOCKS = (
    ("heading", re.compile(r"\s{0,3}#{1,6}(\s|$)")),
    ("quote", re.compile(r"\s{0,3}>")),
    ("fence", re.compile(r"\s{0,3}(`{3,}|~{3,})")),
    ("rule", re.compile(r"\s{0,3}([-*_])(\s*\1){2,}\s*$")),
    ("item", re.compile(r"\s*([-+*]|\d{1,9}[.)])(\s|$)")),
    ("table", re.compile(r"\s{0,3}\|")),
    ("html", re.compile(r"\s{0,3}<")),
)
INLINE = "`*~[]<>|&"
AUTOLINK = re.compile(r"://|www\.|[@$]")
INVISIBLE = ("Cc", "Cf", "Zl", "Zp", "Cs")


def kind(line):
    """What Markdown makes of a line, by its start."""
    if not line.strip():
        return "blank"
    return next((name for name, pattern in BLOCKS if pattern.match(line)), "text")


def live_marks(line):
    """The characters that start an inline construct and that nothing protects: a backslash
    protects the next character, and a code span (its backticks count) holds its content as text."""
    found, protected, in_span = [], False, False
    for char in line:
        if protected:
            protected = False
        elif char == "\\" and not in_span:
            protected = True
        elif char == "`":
            found.append(char)
            in_span = not in_span
        elif char in INLINE and not in_span:
            found.append(char)
    return found


def live_links(line):
    """What a GitHub-flavoured renderer would make a link or math of: the `://` of a bare URL, a
    `www.` host, an `@` and a `$`, where no backslash protects it and no code span holds it."""
    return AUTOLINK.findall(re.sub(r"\\.|`[^`]*`", "", line))


def shape(markdown):
    """The structure of a report: for each line what it is, which inline marks are live and which
    bare links and math a renderer would find."""
    return [(kind(line), live_marks(line), live_links(line)) for line in markdown.split("\n")]


def planted(run, text):
    """The case with the string in each place where a file or a model writes into the report: the
    metric, the definition and the source of the header, a file name, a note on the inputs and the
    origin of the replay."""
    header = replace(run.header, metric=text, definition=text, source=text)
    record = InputRecord(file=text, sha256=HASH, bytes=1, kind="csv")
    return replace(
        run,
        header=header,
        records=(record,),
        notes=(text,),
        no_model=False,
        replay_origin=text,
    )


def planted_question(run, text):
    """A run that stopped, with the string in a question: a path and the words."""
    question = Question(kind="ambiguous", path=text, text=text)
    return replace(run, header=None, computed=None, gates=None, questions=(question,))


@pytest.mark.parametrize("name", HOSTILE)
def test_hostile_text_cannot_make_structure_or_make_a_file_unwritable(run, name):
    text = HOSTILE[name]

    for build, where in ((planted, "replay_origin"), (planted_question, "questions")):
        plain = render_markdown(build(run, "plain text"))
        hostile = render_markdown(build(run, text))
        assert shape(hostile) == shape(plain), build.__name__  # the same lines, marks and links
        assert not any(unicodedata.category(c) in INVISIBLE for c in hostile if c != "\n")
        assert not any(c in BLANK_LOOKING for c in hostile)
        raw = render_json(build(run, text))
        raw.encode("utf-8")  # a lone surrogate must not make the file unwritable
        data = json.loads(raw)
        assert (data[where] if where == "replay_origin" else data[where][0]["text"]) == text


# ----------------------------------------------------------------------------- the final text


@pytest.mark.parametrize(
    ("text", "must_hold", "missing"),
    [
        pytest.param("# T\n\n- a: b\n- c: d\n", ("- a: b", "- c: d"), (), id="every-line-is-held"),
        pytest.param("# T\n\n- a: b\n", ("- a: b", "- c: d"), ("- c: d",), id="one-line-is-not"),
        pytest.param(
            "- a: b\n", ("- e: f", "- a: b", "- c: d"), ("- e: f", "- c: d"), id="in-their-order"
        ),
        pytest.param("a sentence that names - c: d\n", ("- c: d",), ("- c: d",), id="naming"),
        pytest.param("- c: d, and more\n", ("- c: d",), ("- c: d",), id="a-line-that-goes-on"),
        pytest.param("  - c: d  \n", ("- c: d",), (), id="spaces-around-the-line"),
        pytest.param("- c: d\n", ("  - c: d  ",), (), id="spaces-around-the-line-to-hold"),
        pytest.param(
            f"x{LINE_SEPARATOR}- c: d\n", ("- c: d",), ("- c: d",), id="a-separator-is-no-break"
        ),
        pytest.param("anything\n", (), (), id="nothing-to-hold"),
    ],
)
def test_a_line_is_held_only_when_a_line_of_the_text_is_that_line(text, must_hold, missing):
    assert missing_blockers(text, must_hold) == missing


def test_the_final_text_of_the_case_holds_every_blocker_line_and_the_check_names_one_it_lacks(run):
    must_hold = tuple(blocker_line(blocker) for blocker in blockers_printed(run.gates))
    markdown = render_markdown(run)

    assert len(must_hold) == 5 and missing_blockers(markdown, must_hold) == ()
    assert missing_blockers(markdown.replace(must_hold[4] + "\n", ""), must_hold) == (must_hold[4],)


# ----------------------------------------------------------------------------- the files


def test_results_are_not_replaced_without_force(tmp_path, run):
    out = tmp_path / "deeper" / "out"
    first = replace(run, header=replace(run.header, metric=CAFE))  # written as UTF-8
    second = replace(run, no_model=False, replay_origin="hand-written")
    holds = re.escape(f"{out} already holds results; use --force")

    assert write_outputs(first, str(out)) == OUTPUT_NAMES == ("diagnosis.md", "diagnosis.json")
    assert (out / "diagnosis.md").read_bytes() == render_markdown(first).encode("utf-8")
    assert (out / "diagnosis.json").read_bytes() == render_json(first).encode("utf-8")
    (out / "notes.txt").write_text("mine", encoding="utf-8")
    before = {path.name: path.read_bytes() for path in out.iterdir()}
    with pytest.raises(FileExistsError, match=holds):
        write_outputs(second, out)
    assert {path.name: path.read_bytes() for path in out.iterdir()} == before  # nothing touched

    for name in OUTPUT_NAMES:  # either file alone is a result
        (tmp_path / name).mkdir()
        (tmp_path / name / name).write_text("x", encoding="utf-8")
        with pytest.raises(FileExistsError):
            write_outputs(second, tmp_path / name)

    assert write_outputs(second, out, force=True) == OUTPUT_NAMES
    assert '"replay_origin": "hand-written"' in (out / "diagnosis.json").read_text(encoding="utf-8")
    assert "replayed from hand-written" in (out / "diagnosis.md").read_text(encoding="utf-8")
    assert (out / "notes.txt").read_text(encoding="utf-8") == "mine"  # nothing else is touched


@pytest.mark.parametrize("planted", ["before-the-run", "after-the-removal"])
def test_a_link_at_the_name_of_a_temporary_file_is_never_written_through(
    tmp_path, monkeypatch, run, planted
):
    out = tmp_path / "out"
    out.mkdir()
    victim = tmp_path / "victim.txt"
    victim.write_text("mine", encoding="utf-8")
    link = out / ".diagnosis.md.part"
    if planted == "before-the-run":  # what a run that was killed, or someone else, left
        link.symlink_to(victim)
    else:  # planted once the stale name was looked at, just before the file is created
        real = os.open

        def open_after_planting(path, *args, **kwargs):
            if Path(path) == link:
                link.symlink_to(victim)
            return real(path, *args, **kwargs)

        monkeypatch.setattr(os, "open", open_after_planting)

    if planted == "before-the-run":
        assert write_outputs(run, out) == OUTPUT_NAMES
        written = out / "diagnosis.md"
        assert written.read_bytes() == render_markdown(run).encode("utf-8")
        assert not written.is_symlink()
    else:
        with pytest.raises(FileExistsError):
            write_outputs(run, out)

    assert victim.read_text(encoding="utf-8") == "mine"  # what the link pointed to is not written
    assert not [path for path in out.iterdir() if path.name.endswith(".part")]


def test_a_diagnosis_cannot_change_between_the_check_of_its_text_and_the_write(run):
    with pytest.raises(FrozenInstanceError):
        run.no_model = False


def broken_json(diagnosis):
    """A run whose JSON cannot be made: a NaN is not JSON (a bug in the pipeline, no input)."""
    nan = replace(diagnosis.gates.range, n=float("nan"))
    return replace(diagnosis, gates=replace(diagnosis.gates, range=nan))


@pytest.mark.parametrize("stale", [False, True], ids=["new-folder", "old-results-and-force"])
@pytest.mark.parametrize("fails", ["rendering", "second-write", "second-rename"])
def test_a_report_that_cannot_be_made_or_written_leaves_no_temporary_file_behind(
    tmp_path, monkeypatch, run, fails, stale
):
    out = tmp_path / "out"
    if stale:
        write_outputs(run, out)
    before = {p.name: p.read_bytes() for p in out.iterdir()} if stale else None
    new = replace(run, no_model=False, replay_origin="hand-written")
    if fails == "rendering":
        new = broken_json(new)
    elif fails == "second-write":  # the disk fills up after the first of the two files
        written, real = [], os.open

        def open_part(path, *args, **kwargs):
            written.append(Path(path).name)
            if len(written) == 2:
                raise OSError(28, "No space left on device")
            return real(path, *args, **kwargs)

        monkeypatch.setattr(os, "open", open_part)
    else:  # something stands where diagnosis.json goes, after diagnosis.md was put in place
        renamed, replace_file = [], os.replace

        def failing_replace(source, target):
            renamed.append(target)
            if len(renamed) == 2:
                raise OSError(21, "Is a directory", str(target))
            replace_file(source, target)

        monkeypatch.setattr(os, "replace", failing_replace)

    with pytest.raises((ValueError, OSError)):
        write_outputs(new, out, force=stale)

    if fails == "second-write":  # hidden names: a half-written file is not taken for a result
        assert written == [".diagnosis.md.part", ".diagnosis.json.part"]
    left = {p.name: p.read_bytes() for p in out.iterdir()} if out.exists() else None
    if fails == "second-rename":  # no rollback: the first file is in place, and no temporary one
        assert left is not None and "replayed from hand-written" in left["diagnosis.md"].decode()
        assert set(left) == ({"diagnosis.md", "diagnosis.json"} if stale else {"diagnosis.md"})
        if stale and before is not None:
            assert left["diagnosis.json"] == before["diagnosis.json"]  # the old one, beside the new
    elif stale:
        assert left == before  # the old results are whole, and no temporary file is left
    elif fails == "rendering":
        assert left is None  # not even the folder
    else:
        assert left == {}  # the folder was made, and nothing half written is in it
