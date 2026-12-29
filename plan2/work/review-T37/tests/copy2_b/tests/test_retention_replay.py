"""The retention replay: the command on the case files with a retention table, offline, end to end.

tests/replays/retention.json is hand-written; no model wrote it. Its `mapping` is the premise
answer and its two `draft` answers are the sentences of two runs. The first is on file set B (the
two-week table): every sentence is kept and the gate line of ev5 is open. The second is on file set
C (the six-week table): the gate of ev5 is closed at condition 6, so the schema of the answer
offers no product action for it, and the contrast sentence is kept. A replay holds the location of
every entry it cites and never an id: the test turns each location into the id that the ledger of
the run gives it and writes the file that the command reads into a temporary folder. No run needs a
network, a key or a model.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from analyst_iv.proposers import ReplayProposer

from analyst_iv_diagnose.cli import main
from analyst_iv_diagnose.diagnose import DiagnoseRequest, Prepared, prepare
from analyst_iv_diagnose.draft import closed_sets
from analyst_iv_diagnose.premise import run_premise
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.tables import free_text_notice
from tests.case_data import file_set
from tests.rules_harness import id_of

REPLAY = json.loads((Path(__file__).parent / "replays" / "retention.json").read_text("utf-8"))
EV5 = "ev5 iOS 3.4 (release, scope platform=iOS): gate.state "


def prepared(files: dict[str, Path]) -> Prepared:
    """The files as the command reads them, through the premise step of the replay."""
    request = DiagnoseRequest(
        paths=files, current=None, base=None, no_model=False, max_repairs=DEFAULT_MAX_REPAIRS
    )
    asked = ReplayProposer({"mapping": REPLAY["mapping"]})
    quotes, _ = run_premise(
        prepare(request).inputs.ledger,
        asked,
        metric="Daily active players",
        max_repairs=DEFAULT_MAX_REPAIRS,
    )
    return prepare(request, quotes)


def written(run: Prepared, draft: int, folder: Path, times: int) -> Path:
    """The file that the command reads: the mapping and `times` copies of one draft answer, with
    ids for locations."""
    answer = {
        "sentences": [
            {**s, "cites": [id_of(run.ledger, cite) for cite in s["cites"]]}
            for s in REPLAY["draft"][draft]["sentences"]
        ]
    }
    path = folder / "replay.json"
    path.write_text(json.dumps({"mapping": REPLAY["mapping"], "draft": [answer] * times}), "utf-8")
    return path


def diagnose(
    capsys: pytest.CaptureFixture[str], files: dict[str, Path], replay: Path, out: Path
) -> tuple[int, list[str], str, dict[str, Any]]:
    flags = [arg for role, path in files.items() for arg in (f"--{role}", str(path))]
    status = main(["diagnose", *flags, "--replay", str(replay), "--out", str(out)])
    captured = capsys.readouterr()
    assert captured.out == ""
    if status != 0:  # a refused run writes no report; the caller asserts the status and the notes
        return status, captured.err.splitlines(), "", {}
    markdown = (out / "diagnosis.md").read_text(encoding="utf-8")
    return (
        status,
        captured.err.splitlines(),
        markdown,
        json.loads((out / "diagnosis.json").read_text()),
    )


def test_the_two_week_table_keeps_every_sentence_and_prints_what_code_writes(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    files = file_set("B")
    replay = written(prepared(files), 0, tmp_path, times=1)

    status, stderr, markdown, report = diagnose(capsys, files, replay, tmp_path / "out")

    assert (status, stderr[:2]) == (
        0,
        ["mapping attempt 1: no problems", "draft attempt 1: no problems"],
    )
    assert [s["text"] for s in report["sentences"]] == [
        s["text"] for s in REPLAY["draft"][0]["sentences"]
    ]
    assert (report["status"], report["dropped"], report["replay_origin"]) == (
        "ok",
        [],
        "hand-written",
    )
    lines = markdown.splitlines()
    # the tables that code prints, and the gate line of ev5 as the draft was written against it
    assert {"## Retention", "## Installs"} <= set(lines)
    assert "| platform=iOS | 3974 | 2011 | -49.40 | 2026-11-23 | 7 | n/a |" in lines
    assert EV5 + "open; a product action only after condition 7 is met" in lines
    # the free-text action is kept and the notice stands beside it
    assert f"  {free_text_notice()}" in lines


def test_the_six_week_table_closes_the_holdout_of_ev5_and_its_gate_line_says_so(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    files = file_set("C")
    run = prepared(files)
    replay = written(run, 1, tmp_path, times=1)
    assert run.header is not None and run.gates is not None
    closed = closed_sets(run.ledger, run.header, run.gates, has_brief=True)
    held = next(gate for gate in run.gates.events if gate.ev == "ev5")
    assert held.state.startswith("closed at condition 6") and "ev5" not in closed.offered_events

    status, stderr, markdown, report = diagnose(capsys, files, replay, tmp_path / "out")

    assert (status, stderr[:2]) == (
        0,
        ["mapping attempt 1: no problems", "draft attempt 1: no problems"],
    )
    # the contrast of the event and the investigation are kept; no action is offered for ev5
    assert [s["text"] for s in report["sentences"]] == [
        s["text"] for s in REPLAY["draft"][1]["sentences"]
    ]
    assert EV5 + "closed at condition 6: rate_moves_with_movement does_not_fit" in markdown
    assert free_text_notice() not in markdown
