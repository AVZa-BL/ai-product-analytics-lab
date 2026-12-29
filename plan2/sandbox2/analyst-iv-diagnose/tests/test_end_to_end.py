"""The offline end to end: the command on the case's files, with the answers of a saved model.

The two replay files in tests/replays are hand-written; no model wrote them. clean.json is the
premise answer and a draft of fourteen sentences that pass all six checks. blockers.json is a draft
that goes wrong in two ways: a wrong figure, which its second answer mends, and a sentence that
names a cause with no event, which stays wrong through the last repair and is dropped. A replay
holds the location of every entry it cites and never an id: the test turns each location into the id
that the ledger of the run gives it and writes the file that the command reads into a temporary
folder. No run needs a network, a key or a model.
"""

from __future__ import annotations

import functools
import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import pytest
from analyst_iv.proposers import Proposer, ProposerError, ReplayProposer, Request, Response

from analyst_iv_diagnose import report
from analyst_iv_diagnose.cli import main
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.draft import ClosedSets, closed_sets
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.premise import run_premise
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.tables import free_text_notice
from tests.case_data import file_set
from tests.rules_harness import id_of

REPLAYS = Path(__file__).parent / "replays"
READ = ("header", "brief", "breakdown")  # the roles that the command has a flag for so far
BOTH_FILES = ["diagnosis.json", "diagnosis.md"]
# The sections that a model writes, in the order of the report.
MODEL_SECTIONS = (
    "## Premise",
    "## What moved",
    "## Outside the usual range?",
    "## Where",
    "## Conclusions",
    "## Recommendations",
)
BLOCKERS = (
    "check_not_checkable",
    "check_not_checkable",
    "check_not_checkable",
    "check_not_checkable",
    "five_percent_unreachable",
    "no_change_log",
    "time_of_year",
)


def saved(name: str) -> dict[str, Any]:
    """A replay file as it is committed: its cites are locations."""
    return json.loads((REPLAYS / f"{name}.json").read_text(encoding="utf-8"))


class Recording(ReplayProposer):
    """A replay that keeps each request it is asked."""

    def __init__(self, responses: dict[str, list[Any]]) -> None:
        super().__init__(responses)
        self.requests: list[Request] = []

    def propose(self, request: Request) -> Response:
        self.requests.append(request)
        return super().propose(request)


@dataclass(frozen=True)
class Run:
    """What the checks of the case's run are given, with the premise of the clean replay."""

    ledger: Ledger
    gates: Gates
    closed: ClosedSets


@functools.cache
def case_run(brief: bool = True) -> Run:
    """The case as the command reads it (header, breakdown and, with `brief`, the brief), through
    the premise step of the clean replay."""
    files = file_set("A")
    request = DiagnoseRequest(
        paths={role: files[role] for role in (READ if brief else ("header", "breakdown"))},
        current=None,
        base=None,
        no_model=False,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )
    quotes = None
    if brief:
        asked = ReplayProposer({"mapping": saved("clean")["mapping"]})
        quotes, _ = run_premise(
            prepare(request).inputs.ledger,
            asked,
            metric="Daily active players",
            max_repairs=DEFAULT_MAX_REPAIRS,
        )
    run = prepare(request, quotes)
    assert run.header is not None and run.gates is not None
    closed = closed_sets(run.ledger, run.header, run.gates, has_brief=brief)
    return Run(ledger=run.ledger, gates=run.gates, closed=closed)


def with_ids(answer: dict[str, Any], *, brief: bool = True) -> dict[str, Any]:
    """A draft answer as the model writes it: each location in `cites` is the id of its entry."""
    ledger = case_run(brief).ledger
    return {
        "sentences": [
            {**sentence, "cites": [id_of(ledger, cite) for cite in sentence["cites"]]}
            for sentence in answer["sentences"]
        ]
    }


def answer_text(name: str, number: int = 0) -> str:
    """The `number`th draft answer of a replay, as the text of the model's answer."""
    return json.dumps(with_ids(saved(name)["draft"][number]))


def written(replay: dict[str, Any], folder: Path, *, brief: bool = True) -> Path:
    """The file that the command reads for a replay: the same, with ids for locations."""
    answers = [with_ids(answer, brief=brief) for answer in replay.get("draft", [])]
    path = folder / "replay.json"
    path.write_text(json.dumps({**replay, "draft": answers}), encoding="utf-8")
    return path


def command(out: Path, replay: Path, *more: str, brief: bool = True) -> list[str]:
    """The arguments of one run on the case's files with a saved model."""
    files = file_set("A")
    roles = READ if brief else ("header", "breakdown")
    flags = [arg for role in roles for arg in (f"--{role}", str(files[role]))]
    return ["diagnose", *flags, "--replay", str(replay), "--out", str(out), *more]


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, list[str]]:
    """main(argv) and the lines it wrote to stderr; stdout holds nothing."""
    status = main(list(argv))
    captured = capsys.readouterr()
    assert captured.out == ""
    return status, captured.err.splitlines()


def read_outputs(out: Path) -> tuple[str, dict[str, Any]]:
    assert sorted(path.name for path in out.iterdir()) == BOTH_FILES
    markdown = (out / "diagnosis.md").read_text(encoding="utf-8")
    return markdown, json.loads((out / "diagnosis.json").read_text(encoding="utf-8"))


def section(markdown: str, heading: str) -> list[str]:
    """The lines of one section of the report, without its heading and its blank lines."""
    lines = markdown.splitlines()
    start = lines.index(heading) + 1
    stop = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return [line for line in lines[start:stop] if line]


def progress_of(markdown: str) -> list[str]:
    """The lines under `Model calls` in Provenance."""
    lines = section(markdown, "## Provenance")
    return [line.removeprefix("- ") for line in lines[lines.index("Model calls:") + 1 :]]


# ----------------------------------------------------------------------------- the clean run


def test_the_clean_replay_gives_a_complete_diagnosis(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    out = tmp_path / "out"

    status, stderr = run(capsys, *command(out, written(saved("clean"), tmp_path)))

    assert status == 0
    assert stderr == [
        "mapping attempt 1: no problems",
        "draft attempt 1: no problems",
        f"status: ok; wrote diagnosis.md, diagnosis.json to {out}",
    ]
    markdown, report = read_outputs(out)
    said = [s["text"] for s in saved("clean")["draft"][0]["sentences"]]
    assert [s["text"] for s in report["sentences"]] == said
    assert (report["status"], report["dropped"], report["replay_origin"]) == (
        "ok",
        [],
        "hand-written",
    )
    assert "- status: ok" in markdown
    assert "- run: replayed from hand-written answers" in markdown
    headings = [line for line in markdown.splitlines() if line in MODEL_SECTIONS]
    assert headings == list(MODEL_SECTIONS)
    assert [line.split(":")[0] for line in section(markdown, "## Not shown")] == [
        f"- {code}" for code in BLOCKERS
    ]
    # What stderr said while the run went is what Provenance keeps of the calls.
    assert progress_of(markdown) == stderr[:2]


# ----------------------------------------------------------------------------- the trimmed run


def test_a_figure_is_repaired_and_a_cause_with_no_event_is_dropped(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    out = tmp_path / "out"

    status, stderr = run(capsys, *command(out, written(saved("blockers"), tmp_path)))

    # The result, the status line, the report and the exit status all say trimmed.
    assert status == 1
    assert stderr == [
        "mapping attempt 1: no problems",
        "draft attempt 1: 4 problem(s) to repair",
        "draft attempt 2: 2 problem(s) to repair",
        "draft attempt 3: 2 problem(s) to repair",
        "status: trimmed (1 sentence(s) not supported);"
        f" wrote diagnosis.md, diagnosis.json to {out}",
    ]
    markdown, report = read_outputs(out)
    assert "- status: trimmed (1 sentence(s) not supported)" in markdown
    assert report["status"] == "trimmed"
    # The sentence that the second answer mended is kept; the one that was not is dropped, and
    # the ones after it keep their numbers.
    assert [(s["id"], s["text"]) for s in report["sentences"]] == [
        ("S1", "Daily active players fell 7.99% from 5,688.7 to 5,234.4."),
        ("S2", "iOS fell 12.07%."),
        ("S4", "Daily active players changed by -7.99% week over week."),
    ]
    assert report["dropped"] == [
        {
            "id": "S3",
            "section": "where",
            "problems": [{"code": "D2", "where": "S3"}, {"code": "D12", "where": "S3"}],
        }
    ]
    assert section(markdown, "## Not supported") == [
        "- S3 (where): rules D2, D12",
        "  - [D2] S3",
        "  - [D12] S3",
    ]
    assert progress_of(markdown) == stderr[:4]


# ----------------------------------------------------------------------------- what the run asks


def test_without_a_brief_only_the_draft_is_asked(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    replay = saved("clean")
    body = [s for s in replay["draft"][0]["sentences"] if s["section"] != "premise"]
    out = tmp_path / "out"
    # A replay with no mapping answer: asking for the premise would use up what it holds.
    file = written({"draft": [{"sentences": body}]}, tmp_path, brief=False)

    status, stderr = run(capsys, *command(out, file, brief=False))

    assert (status, stderr[0]) == (0, "draft attempt 1: no problems")
    markdown, report = read_outputs(out)
    assert "## Premise" not in markdown and len(report["sentences"]) == len(body)


@pytest.mark.parametrize(
    ("roles", "offered"),
    [(READ, True), (("header", "breakdown"), False)],
    ids=["brief", "no-brief"],
)
def test_the_draft_may_be_a_premise_only_in_a_run_that_has_a_brief(
    roles: tuple[str, ...], offered: bool
) -> None:
    files = file_set("A")
    request = DiagnoseRequest(
        paths={role: files[role] for role in roles},
        current=None,
        base=None,
        no_model=False,
        max_repairs=0,
    )
    asked = Recording({"mapping": saved("clean")["mapping"]})  # no draft answer: the run ends there

    with pytest.raises(ProposerError, match="no further 'draft' response"):
        run_diagnosis(request, asked)

    draft = asked.requests[-1]
    assert draft.stage == "draft"
    sections = draft.schema["properties"]["sentences"]["items"]["properties"]["section"]["enum"]
    assert ("premise" in sections) is offered


def test_a_replay_that_is_used_up_is_exit_4_and_writes_nothing(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    out = tmp_path / "out"
    file = written({"mapping": saved("clean")["mapping"]}, tmp_path)

    status, stderr = run(capsys, *command(out, file))

    assert status == 4
    assert stderr[-1] == "analyst-iv-diagnose: error: the replay has no further 'draft' response"
    assert not out.exists()


def test_the_request_says_how_many_repairs_and_no_model_means_no_question() -> None:
    files = file_set("A")
    request = DiagnoseRequest(
        paths={role: files[role] for role in READ},
        current=None,
        base=None,
        no_model=False,
        max_repairs=0,
    )
    blockers = saved("blockers")
    proposer = ReplayProposer({"mapping": blockers["mapping"], "draft": [answer_text("blockers")]})

    result = run_diagnosis(request, proposer)

    # One attempt for each task, so the wrong figure is dropped with the cause that has no event.
    assert result.status == "trimmed"
    assert [d.sentence.id for d in result.diagnosis.dropped] == ["S2", "S3"]
    assert [len(log.attempts) for log in result.diagnosis.logs] == [1, 1]
    # A premise answer that cannot be read ends the run after the one attempt that is allowed.
    with pytest.raises(ProposerError, match="wrong structure after 1 attempt"):
        run_diagnosis(request, ReplayProposer({"mapping": ["[]"]}))
    # With no_model a proposer is not asked: its replay is empty, and asking it would raise.
    asked = run_diagnosis(replace(request, no_model=True), ReplayProposer({}))
    assert (asked.status, asked.diagnosis.logs, asked.diagnosis.kept) == ("ok", (), None)


def with_log() -> DiagnoseRequest:
    """The case's files and its change log, with no brief: a run that has an event to name."""
    files = file_set("A")
    return DiagnoseRequest(
        paths={role: files[role] for role in ("header", "breakdown", "changelog")},
        current=None,
        base=None,
        no_model=False,
        max_repairs=0,
    )


def drafted(request: DiagnoseRequest, *sentences: dict[str, Any]) -> Proposer:
    """A replay whose one answer is these sentences, their cites turned into ids."""
    ledger = prepare(request).ledger
    written = [
        {**sentence, "cites": [id_of(ledger, cite) for cite in sentence["cites"]]}
        for sentence in sentences
    ]
    return ReplayProposer({"draft": [json.dumps({"sentences": written})]})


def test_a_kept_free_text_action_carries_its_notice_and_a_text_without_it_is_not_written(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = with_log()
    run = prepare(request)
    gate = next(held for held in run.gates.events if held.ev == "ev5")
    entry = 'metric="Daily active players"|win="W1"|seg="platform=iOS"|ev="ev5"'
    platform = 'metric="Daily active players"|win="W1"|dim="platform"|seg="platform=iOS"'
    cites = [
        'event|ev="ev5"|stat="description"',
        f'relation|{entry}|stat="overlaps"',
        f'relation|{entry}|stat="overlaps_in_scope"',
        'gate|ev="ev5"|stat="state"',
        'gate|ev="ev5"|stat="unread"',
        'parameters|name="L"|stat="value"',
        'coverage|stat="caveat"',
    ]
    texts = {held.location: held.text for held in run.ledger}
    days = texts['parameters|name="L"|stat="value"']
    overlaps, in_scope = texts[cites[1]], texts[cites[2]]
    text = (
        f"Hold back part of the iOS players from {gate.name}; "
        f"other listed events within {days} days of the onset: {overlaps}, {in_scope} of them in "
        f"its scope; the log may be incomplete; {', '.join(gate.unread)} could not be checked."
    )
    plain = dict.fromkeys(("metric", "segment", "relation", "within_days"), "none")
    typed = {
        "metric": "Daily active players",
        "windows": "W1",
        "segment": "platform=iOS",
        "age": "none",
        "predicts": "none",
        "expect": {**plain, "share_percent": "none", "duration_weeks": "none"},
    }
    investigation = {
        **typed,
        "section": "recommendations",
        "text": "Read the acquisition calendar for iOS: the iOS players are the ones that moved.",
        "cites": [f'split|{platform}|stat="own_change_pct"'],
        "kind": "hypothesis",
        "event": "none",
        "cause_kind": "acquisition",
        "check": "read_source acquisition_calendar",
        "action": "investigate",
    }
    action = {
        **typed,
        "section": "recommendations",
        "text": text,
        "cites": cites,
        "kind": "acts",
        "event": "ev5",
        "cause_kind": "release_content",
        "check": "none",
        "action": "product_action",
    }

    result = run_diagnosis(request, drafted(request, investigation, action))

    assert result.status == "ok"
    assert f"  {free_text_notice()}" in render_markdown(result.diagnosis).splitlines()
    # A report that lost the notice is a bug of the run, which is told and writes nothing.
    monkeypatch.setattr(report, "free_text_notice", lambda: "")
    with pytest.raises(RuntimeError, match="leaves out 1 line"):
        run_diagnosis(request, drafted(request, investigation, action))


def test_an_acts_sentence_of_another_action_needs_no_notice() -> None:
    request = with_log()
    ask_for_data = next(
        s for s in saved("clean")["draft"][0]["sentences"] if s["action"] == "provide_data"
    )

    result = run_diagnosis(request, drafted(request, {**ask_for_data, "kind": "acts"}))

    assert result.status == "ok"
    assert free_text_notice() not in render_markdown(result.diagnosis)
