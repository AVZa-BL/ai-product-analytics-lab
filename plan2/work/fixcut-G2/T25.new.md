## Task T25 — The six checks composed, the model steps and the offline end to end (cut line)

**Why.** Until now the six checks are six functions that nothing calls together, and the pipeline never asks a model anything: this task composes the checks into the one `verify` that the repair loop uses, drafts through that loop and drops what still fails, asks the premise and the draft from `run_diagnosis`, and gives the command the three flags that choose who answers (`--brief`, `--replay FILE`, `--model`). It is the cut line: from here the tool runs from files to a written report with no network, no key and no model, on answers that were saved, and the later tasks add inputs and rules to a pipeline that already runs (design 5, design 10, contract 8, contract 10). The risk is high because the parts were each tested alone and the faults of this task are faults of wiring: a check left out or given the wrong object, a premise asked of a run that has no brief, a dropped sentence that leaves a run with the status `ok`, a failed model that is read as an internal error. So the tests build the case, run the real checks and the real repair loop on answers written by hand, and pin the order of the checks, the sentences that stay and the ones that go, the lines of progress, the status line, the exit statuses and what the written report holds.

**Files.**
- Create: `analyst-iv-diagnose/tests/test_verify.py`, `analyst-iv-diagnose/tests/test_tamper.py`, `analyst-iv-diagnose/tests/test_end_to_end.py`, `analyst-iv-diagnose/tests/replays/clean.json`, `analyst-iv-diagnose/tests/replays/blockers.json`
- Derived from slice 1's plan tree, quoted whole with its origin in its first lines: `analyst-iv-diagnose/src/analyst_iv_diagnose/verify.py` keeps `drop_failed` of slice 1's `verify.py` as written there and adapts `DraftOutcome`, `verify` (the six checks of this package, with the size limits first) and `run_draft` (the rounds of dropping on the kept report and the conditions it must meet).
- Derived test files carry no header: of the 8 tests of slice 1's `test_verify.py`, 5 have a counterpart here (the hand-written draft that passes, as the replay tests of `tests/test_end_to_end.py`; the tampering table, as `tests/test_tamper.py` with 3 of its rows; and, in `tests/test_verify.py`, the repair and drop table, the unreadable draft and the sentence that still fails) and 3 go (the two tests of long lists of cites and of rule lines, which the test files of the checks hold here, and the dropped sentence that names a blocker, which the trimmed replay holds through the final check of `run_diagnosis`); of the 5 tests of `tests/test_verify.py`, 2 are new (the order of the checks and the conditions on the kept report).
- Modify: `analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py` (`run_diagnosis` asks the model steps), `analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py` (the flags that choose the proposer) and `analyst-iv-diagnose/tests/test_cli.py`, each quoted whole, replacing the quote of the earlier tasks. The first lines of `cli.py` gain the one name this task adds (`_proposer`, new) and move `_say` from the names kept as written to the adapted ones.

**Depends on.** T09 (`repair.py`: `run_with_repairs`, `Attempt`, `AttemptLog`), T10 (`diagnose.py`: `DiagnoseRequest`, `prepare` and `run_diagnosis`, which this task extends; `cli.py` and `tests/test_cli.py`), T16 (`draft.py`: `ClosedSets`, `closed_sets`, `build_request`, `parse_report`), T17 (`premise.py`: `run_premise`, the quotes of the brief), T18 (`tests/rules_harness.py`, which builds the case's ledger, gates and closed sets and finds an entry by its location), T19 to T23 (the six checks: `check_evidence`, `check_figures`, `check_binding`, `check_claims`, `check_gates`, `check_reasons`, and `conditions_on_kept_set` of `verify_reasons.py`, which gives no problem yet) and T24 (the report that prints the sentences, the dropped ones and the attempts of a run, whose Provenance lines this task's progress lines must equal). From slice 1, through `analyst_iv.proposers`: `AnthropicProposer`, `DEFAULT_MODEL`, `Proposer`, `ProposerError`, `ReplayProposer`, `Request` and `Response`.

### Step 1 — write the failing tests

`tests/test_verify.py` holds 5 tests of 7 rows (a row is one case of a parametrized test, and a test with no parameters is one row), `tests/test_tamper.py` 1 test of 3 rows and `tests/test_end_to_end.py` 6 tests of 7 rows; `tests/test_cli.py` is quoted again whole, and its 19 rows become 30. Every test runs on the synthetic case's files. No model is called and nothing needs the network or a key: what a model would answer is in two replay files, `tests/replays/clean.json` (a premise answer of five quotes of the brief and a draft of fourteen sentences that pass all six checks) and `tests/replays/blockers.json` (three drafts of four sentences: the first has a wrong figure and a cause that no event backs, the second mends the figure, the third repeats the second). Both are written by hand and labelled so; they hold each cite as the location of an entry and never as an id, and the tests turn each location into the id that the ledger of that run gives it and write the file that the command reads into a temporary folder.

| Test | Guards | Missed without it |
| --- | --- | --- |
| `test_the_checks_run_in_the_contract_order_each_with_the_objects_it_names` (1 row) | `verify` runs the size limits of the draft and then the six checks in the order of the contract, each given exactly the report, the ledger, the closed sets and the gates that its own parameters name, and returns the problems of all of them in that order, none stopping the rest. | A check left out, run in another order (which is the order of the problems in the repair feedback and in Not supported), or given the gates where it takes the closed sets. |
| `test_what_still_fails_after_the_last_repair_is_dropped_and_the_rest_keeps_its_numbers` (3 rows) | A wrong figure mended by the second answer leaves three sentences and two attempts; with no repair allowed the same figure is dropped with its rule and the others keep their numbers; a conclusion that rests on a body sentence that is dropped goes with it, in a round of its own. Each row: the log of attempts is what the callback was given, one request was made for each attempt, the first request is the one that `build_request` writes, and what is kept passes `verify`. | A number of repairs that is not the one asked, progress that is not reported, dropped sentences renumbered, or a conclusion that cites an entry that no sentence left cites handed on. |
| `test_a_draft_that_cannot_be_read_is_refused_and_not_dropped` (1 row) | Three answers that are not a draft end in `ProposerError` after three attempts and three requests, and nothing is dropped. | An unreadable answer taken for an empty report with the status `ok`. |
| `test_a_sentence_that_still_fails_cannot_reach_the_report` (1 row) | If dropping cannot remove what fails, the run stops with `the kept report still fails its checks`. | A report that fails its own checks written all the same, or a loop that never ends. |
| `test_what_a_dropped_sentence_leaves_unmet_on_the_kept_set_is_dropped_until_none_is` (1 row) | What `conditions_on_kept_set` finds on the kept report is dropped as well, round after round: with S3 resting on S2 and S4 on S3, dropping S2 drops S3 and then S4, each with its rule. | A condition on the whole kept set that is computed and never read, or read once. |
| `test_one_edit_of_a_sentence_that_passed_is_refused` (3 rows) | The clean draft gives no problem, and one edit to a sentence (its number, its segment, a share word) gives problems at that sentence only, with the rule of the check that reads that part (D2, D5, D6). | A composed `verify` that no longer reaches the check of figures, of binding or of claims. |
| `test_a_replay_file_is_in_the_format_of_main_and_cites_locations_not_ids` (2 rows) | Each replay file holds only the keys `mapping` and `draft`, each a list, and no cite of its draft is an id. | A replay that cites `E` and a number, which would cite another entry the day the case gains one. |
| `test_the_clean_replay_gives_a_complete_diagnosis` (1 row) | The command on the case's files and the clean replay: status 0; stderr holds one line for each attempt and the status line, nothing else; `diagnosis.json` holds the fourteen sentences as written, status `ok`, no dropped sentence and `replay_origin` `hand-written`; the report says `run: replayed from hand-written answers`, prints the model sections in the order of the contract and still prints each of the seven blockers of the case; and the progress lines are the lines that Provenance keeps. | A pipeline that asks no model, a report without the sentences, a replay that is not labelled, a blocker lost under the new sections, or progress that says what the report does not. |
| `test_a_figure_is_repaired_and_a_cause_with_no_event_is_dropped` (1 row) | The command with the blockers replay: three drafts are asked, the figure is mended, the cause with no event is dropped with D2 and D12, the others keep S1, S2 and S4; exit status 1, the status line `trimmed (1 sentence(s) not supported)`, `diagnosis.json` with status `trimmed`, and Not supported naming the rules and the place and never the text. | A dropped sentence with exit status 0, a status line that does not count, a trimmed run that renumbers or prints what the model wrote. |
| `test_without_a_brief_only_the_draft_is_asked` (1 row) | With no brief the premise is not asked (a replay with no `mapping` answer is enough) and the report has no Premise section. | A premise asked of a run that has none, which uses up or breaks a replay and a model's call. |
| `test_a_replay_that_is_used_up_is_exit_4_and_writes_nothing` (1 row) | A replay with no draft answer left ends the run with status 4, the message of the error on stderr and no result folder. | A failed model read as an internal error (3), or a report written from nothing. |
| `test_the_request_says_how_many_repairs_and_no_model_means_no_question` (1 row) | `run_diagnosis` with no repair allowed makes one attempt for each task and drops the wrong figure and the cause; a premise answer that cannot be read ends the run after that one attempt; with `no_model` a proposer is not asked at all. | The number of repairs of the request ignored by either task, or a model asked when the request says no. |

The rows of `tests/test_cli.py` that change are these. The row of `test_every_flag_reaches_the_request` that holds every flag now holds `--brief`. `test_exit_statuses` gains three cases: the questions of a header with no `as_of` stop a run that has a replay before any model step (status 5, and the replay, which holds nothing, is not asked); `--no-model` with `--replay` is refused before the file is looked for (status 2); a replay file that is not there ends the run with status 4 and writes nothing. It gains five more cases, which hold what the review of the cut line found: two cells that hold a line feed and the words of a status line leave the message and each problem on one line of stderr, so that no line but the last of a run that wrote its files starts with `status:`; a flag value with a cursor-move sequence and a bell is printed as `\u001b` and `\u0007`; a replay file of 200,000 open brackets and one with an integer of 5,000 digits, which the replay reader of slice 1 lets through as a `RecursionError` and a `ValueError`, end the run with status 4 and not 3; and a header with both windows in the first week of year 1, whose window before the base leaves the calendar, ends with status 5, `not available` in the Mapping line and `null` in `diagnosis.json` (the one test of `tables.window_before`, which T24 writes). Every case of the test also holds that `status:` starts a line of stderr only as the last line of a run that wrote its files (0, 1 and 5). A new `test_the_flags_choose_the_proposer` (4 rows) holds that no flag builds the live model with the default one, `--model NAME` builds it with that name, `--no-model` builds none, and `--replay FILE` builds a `ReplayProposer` whatever `--model` says. The file replaces `AnthropicProposer` with a stand-in for all its tests, so that none of them can build the live one. The `trimmed` case, which made a run end trimmed by putting a dropped sentence into a monkeypatched pipeline, is removed: the real trimmed run above replaces it.

<!-- file: analyst-iv-diagnose/tests/test_verify.py -->
```python
"""The six checks composed, and the draft step: ask, verify, repair, drop, verify again.

Each check is tested where it lives (tests/test_verify_*.py, with the rows of tests/data/rules);
what is tested here is what only the composition does. It runs sizes and the six checks in the
order of the contract and joins what they find, so that one sentence that breaks several rules
gets all their problems and the model can mend them in one round. `run_draft` asks through the
repair loop, drops what still fails after the last repair, drops what rested on a dropped sentence,
and refuses to hand on a report that still fails (a bug, not a model fault). The model is a replay
of sentences from the hand-written replay of the case (tests/replays/blockers.json); nothing here
needs a network, a key or a model.
"""

from __future__ import annotations

import inspect
import json
from typing import Any

import pytest
from analyst_iv.proposers import ProposerError, ReplayProposer, Request, Response

from analyst_iv_diagnose import verify as composed
from analyst_iv_diagnose.draft import build_request, parse_report
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.verify import run_draft, verify
from tests.test_end_to_end import answer_text, case_run, saved, with_ids

# The order of the contract: the size limits, then the six checks.
ORDER = (
    "check_sizes",
    "check_evidence",
    "check_figures",
    "check_binding",
    "check_claims",
    "check_gates",
    "check_reasons",
)
# The four sentences of the blockers replay: a figure that is mended in the second answer.
MOVED, WRONG, CAUSAL, CONCLUSION = with_ids(saved("blockers")["draft"][0])["sentences"]
FELL = with_ids(saved("blockers")["draft"][1])["sentences"][1]
# A sentence of the body with a wrong figure; the conclusion cites the entry that only it cites.
WRONG_MOVED = {**MOVED, "text": "Daily active players fell 7.90%.", "cites": MOVED["cites"][:1]}


def text(*sentences: dict[str, Any]) -> str:
    return json.dumps({"sentences": list(sentences)})


class Recording:
    """A proposer that keeps the requests it was asked and answers them from a replay."""

    def __init__(self, *answers: str) -> None:
        self.requests: list[Request] = []
        self._replay = ReplayProposer({"draft": list(answers)})

    def propose(self, request: Request) -> Response:
        self.requests.append(request)
        return self._replay.propose(request)


def test_the_checks_run_in_the_contract_order_each_with_the_objects_it_names(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    run = case_run()
    report = parse_report(answer_text("clean"), run.closed)
    available = {"report": report, "ledger": run.ledger, "closed": run.closed, "gates": run.gates}
    called: list[str] = []

    def stand_in(name: str) -> Any:
        real = inspect.signature(getattr(composed, name))

        def check(*args: Any, **kwargs: Any) -> tuple[Problem, ...]:
            bound = real.bind(*args, **kwargs).arguments
            assert all(value is available[param] for param, value in bound.items())
            called.append(name)
            return (Problem(code=name, where="S1", message="found"),)

        return check

    for name in ORDER:
        monkeypatch.setattr(composed, name, stand_in(name))

    found = verify(report, run.ledger, run.gates, run.closed)

    # One sentence broke a rule of every check: all of them are returned, none stops the rest.
    assert called == [problem.code for problem in found] == list(ORDER)


@pytest.mark.parametrize(
    ("answers", "max_repairs", "kept", "dropped", "attempts"),
    [
        pytest.param(
            [text(MOVED, WRONG, CONCLUSION), text(MOVED, FELL, CONCLUSION)],
            DEFAULT_MAX_REPAIRS,
            ["S1", "S2", "S3"],
            {},
            2,
            id="mended-by-the-second-answer",
        ),
        pytest.param(
            [text(MOVED, WRONG, CONCLUSION)],
            0,
            ["S1", "S3"],
            {"S2": {"D2"}},
            1,
            id="no-repair-is-allowed",
        ),
        pytest.param(
            [text(WRONG_MOVED, CONCLUSION)] * 3,
            DEFAULT_MAX_REPAIRS,
            [],
            {"S1": {"D2"}, "S2": {"D1"}},
            3,
            id="a-conclusion-that-rests-on-a-dropped-sentence-goes-with-it",
        ),
    ],
)
def test_what_still_fails_after_the_last_repair_is_dropped_and_the_rest_keeps_its_numbers(
    answers: list[str],
    max_repairs: int,
    kept: list[str],
    dropped: dict[str, set[str]],
    attempts: int,
) -> None:
    run = case_run()
    asked = Recording(*answers)
    seen: list[Any] = []

    outcome = run_draft(
        run.ledger,
        run.gates,
        run.closed,
        asked,
        max_repairs=max_repairs,
        on_attempt=seen.append,
    )

    assert [s.id for s in outcome.kept.sentences] == kept
    assert {d.sentence.id: {p.code for p in d.problems} for d in outcome.dropped} == dropped
    assert list(outcome.log.attempts) == seen
    assert len(seen) == len(asked.requests) == attempts
    assert asked.requests[0] == build_request(run.ledger, run.gates, run.closed)
    assert verify(outcome.kept, run.ledger, run.gates, run.closed) == ()


def test_a_draft_that_cannot_be_read_is_refused_and_not_dropped() -> None:
    run = case_run()
    asked = Recording(*["not json"] * 3)

    with pytest.raises(ProposerError, match="wrong structure after 3 attempt"):
        run_draft(run.ledger, run.gates, run.closed, asked)

    assert len(asked.requests) == 3


def test_a_sentence_that_still_fails_cannot_reach_the_report(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    run = case_run()
    monkeypatch.setattr(composed, "drop_failed", lambda report, problems: (report, ()))

    with pytest.raises(RuntimeError, match="the kept report still fails its checks"):
        run_draft(
            run.ledger,
            run.gates,
            run.closed,
            Recording(text(MOVED, WRONG, CONCLUSION)),
            max_repairs=0,
        )


def test_what_a_dropped_sentence_leaves_unmet_on_the_kept_set_is_dropped_until_none_is(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """S3 is read on S2 and S4 on S3: dropping S2 drops S3, and that drops S4 in a round of its
    own."""
    run = case_run()
    rests_on = {"S3": "S2", "S4": "S3"}

    def conditions(report: Any, gates: Gates) -> tuple[Problem, ...]:
        kept = {s.id for s in report.sentences}
        return tuple(
            Problem(code="D16", where=sentence, message="its investigation was dropped")
            for sentence, needs in rests_on.items()
            if sentence in kept and needs not in kept
        )

    monkeypatch.setattr(composed, "conditions_on_kept_set", conditions)

    outcome = run_draft(
        run.ledger,
        run.gates,
        run.closed,
        Recording(text(MOVED, WRONG, CONCLUSION, CONCLUSION)),
        max_repairs=0,
    )

    assert [s.id for s in outcome.kept.sentences] == ["S1"]
    assert [(d.sentence.id, [p.code for p in d.problems]) for d in outcome.dropped] == [
        ("S2", ["D2", "D2"]),
        ("S3", ["D16"]),
        ("S4", ["D16"]),
    ]
```

<!-- file: analyst-iv-diagnose/tests/test_tamper.py -->
```python
"""A sentence that passes every check and is then changed by one number, one segment or one word
is refused by the composed `verify`, by the check that reads that part: a figure by the check of
figures, a segment by the check of binding and a share word by the check of claims. The draft that
is edited is the clean replay (tests/replays/clean.json, hand-written), which `verify` finds clean
before any edit.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from analyst_iv_diagnose.draft import DraftReport, parse_report
from analyst_iv_diagnose.verify import verify
from tests.test_end_to_end import answer_text, case_run

MINORITY = "iOS accounts for a minority of the -7.99% change."


@pytest.mark.parametrize(
    ("sentence", "field", "value", "code"),
    [
        pytest.param("S7", "text", "iOS fell 12.70%.", "D2", id="a-number"),
        pytest.param("S7", "segment", "platform=Android", "D5", id="a-segment"),
        pytest.param("S8", "text", MINORITY, "D6", id="a-share-word"),
    ],
)
def test_one_edit_of_a_sentence_that_passed_is_refused(
    sentence: str, field: str, value: str, code: str
) -> None:
    run = case_run()
    clean = parse_report(answer_text("clean"), run.closed)
    assert verify(clean, run.ledger, run.gates, run.closed) == ()
    edited = DraftReport(
        sentences=tuple(
            replace(s, **{field: value}) if s.id == sentence else s for s in clean.sentences
        )
    )

    found = verify(edited, run.ledger, run.gates, run.closed)

    assert {problem.where for problem in found} == {sentence}
    assert code in {problem.code for problem in found}
```

<!-- file: analyst-iv-diagnose/tests/test_end_to_end.py -->
```python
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
from analyst_iv.proposers import ProposerError, ReplayProposer

from analyst_iv_diagnose.cli import main
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.draft import ClosedSets, closed_sets
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.premise import run_premise
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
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


# ----------------------------------------------------------------------------- the replays


@pytest.mark.parametrize("name", ["clean", "blockers"])
def test_a_replay_file_is_in_the_format_of_main_and_cites_locations_not_ids(name: str) -> None:
    replay = saved(name)

    assert set(replay) <= {"mapping", "draft"}
    assert all(isinstance(answers, list) for answers in replay.values())
    cites = [cite for answer in replay["draft"] for s in answer["sentences"] for cite in s["cites"]]
    assert cites and not [cite for cite in cites if cite[:1] == "E" and cite[1:].isdigit()]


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
```

<!-- file: analyst-iv-diagnose/tests/test_cli.py -->
```python
"""The command line: what it prints and where, what it writes, and the status of each way a run
ends.

Every run goes through main(argv) on the case's own files (tests/case_data.py writes them) or one
edited from them. What the pipeline does with its inputs is tested in test_diagnose.py and what
the report prints in test_report.py; what is tested here is what only the command line does:
turn its flags into a request, print, write, and turn the end of a run into a status. No run needs
a key, a network or a model.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from analyst_iv.proposers import DEFAULT_MODEL, Request, Response

from analyst_iv_diagnose import __version__, cli
from analyst_iv_diagnose.cli import main
from analyst_iv_diagnose.diagnose import DiagnoseRequest
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from tests.case_data import edited, file_set

BOTH_FILES = ["diagnosis.json", "diagnosis.md"]
# What the report prints for the case: the movement, iOS's share of it and the crossed cells.
PRINTED = (
    "| Daily active players | current against base | 5688.7 | 5234.4 | -454.3 | -7.99 |",
    "| iOS | 4048.1 | 3559.7 | -488.4 | -12.07 | -0.085859 | 107.5 | 71.2 | 68.0 | 1 |",
    "| platform=iOS;country=US | -289.0 | -11.54 | 63.6 |",
    "| platform=iOS;country=ROW | -199.4 | -12.91 | 43.9 |",
)


class NoLiveModel:
    """Stands in for AnthropicProposer, which no test builds or calls: it keeps the model name it
    was made with, and asking it anything fails the test."""

    def __init__(self, *, model: str) -> None:
        self.model = model

    def propose(self, request: Request) -> Response:
        raise AssertionError("a test asked a live model")


@pytest.fixture(autouse=True)
def no_live_model(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "AnthropicProposer", NoLiveModel)


def command(files: dict[str, Path], out: Path, *more: str) -> list[str]:
    """The arguments of one run on the case's header and breakdown, with no model."""
    return [
        "diagnose",
        "--header",
        str(files["header"]),
        "--breakdown",
        str(files["breakdown"]),
        "--no-model",
        "--out",
        str(out),
        *more,
    ]


def modelled(files: dict[str, Path], out: Path, *more: str) -> list[str]:
    """The same run with the brief and a model (the flags in `more` say which)."""
    flags = ["--brief", str(files["brief"]), *more]
    return [arg for arg in command(files, out, *flags) if arg != "--no-model"]


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    """main(argv), and what it printed on stdout and on stderr."""
    status = main(list(argv))
    captured = capsys.readouterr()
    return status, captured.out, captured.err


def without(*prefixes: str) -> Callable[[str], str]:
    """An edit that removes the lines of a file that start with one of these."""
    return lambda text: "".join(
        line for line in text.splitlines(keepends=True) if not line.startswith(prefixes)
    )


# ----------------------------------------------------------------------------- the case


def test_the_case_through_the_command(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    out = tmp_path / "out"

    assert run(capsys, *command(file_set("A"), out)) == (
        0,
        "",
        f"status: ok; wrote diagnosis.md, diagnosis.json to {out}\n",
    )

    assert sorted(path.name for path in out.iterdir()) == BOTH_FILES
    printed = (out / "diagnosis.md").read_text(encoding="utf-8").splitlines()
    assert [line for line in PRINTED if line not in printed] == []
    assert json.loads((out / "diagnosis.json").read_text(encoding="utf-8"))["status"] == "ok"


# ----------------------------------------------------------------------------- exit statuses


@dataclass(frozen=True)
class Case:
    """One way a run can end. `tail` is how stderr ends: its last lines each start with these, in
    this order. `files` is what --out then holds: the two files and nothing else, or None for not
    even the folder. `holds` is a text that a written file must hold, as (file name, text)."""

    argv: list[str]
    status: int
    tail: tuple[str, ...]
    files: list[str] | None
    holds: tuple[tuple[str, str], ...] = ()


def needs_answers(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A header with no as_of: the report lists the question, and both files are written."""
    files = edited(file_set("A"), "header", without("as_of:"), tmp)
    line = f"status: needs_answers; wrote diagnosis.md, diagnosis.json to {out}"
    return Case(command(files, out), 5, (line,), BOTH_FILES)


def no_window_before_the_base(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Both windows in the first week of year 1: the base is not the current window moved back, so
    the run asks (5), and the window before the base leaves the calendar, which both files say
    instead of ending in a bug (3)."""

    def move(text: str) -> str:
        return text.replace("2026-11-23..2026-11-29", "0001-01-01..0001-01-07").replace(
            "2026-11-16..2026-11-22", "0001-01-01..0001-01-07"
        )

    files = edited(file_set("A"), "header", move, tmp)
    line = f"status: needs_answers; wrote diagnosis.md, diagnosis.json to {out}"
    holds = (
        (
            "diagnosis.md",
            "- windows: current 0001-01-01..0001-01-07 (0001-W01); base 0001-01-01..0001-01-07"
            " (0001-W01); the window before it not available\n",
        ),
        ("diagnosis.json", '"before": null'),
    )
    return Case(command(files, out), 5, (line,), BOTH_FILES, holds)


def unreadable_input(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Two rows wider than the header: the message, then every problem on a line of its own."""
    (tmp / "breakdown.csv").write_text("period,value\n2026-11-23,1,2\n2026-11-24,1,2\n")
    files = {**file_set("A"), "breakdown": tmp / "breakdown.csv"}
    tail = (
        "analyst-iv-diagnose: error: breakdown.csv: ",
        "  - breakdown.csv: row 2 ",
        "  - breakdown.csv: row 3 ",
    )
    return Case(command(files, out), 2, tail, None)


def unreadable_input_once(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """One row wider than the header: the message names it, and it is not printed twice."""
    (tmp / "breakdown.csv").write_text("period,value\n2026-11-23,1,2\n2026-11-24,1\n")
    files = {**file_set("A"), "breakdown": tmp / "breakdown.csv"}
    return Case(command(files, out), 2, ("analyst-iv-diagnose: error: breakdown.csv: ",), None)


def out_name_too_long(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A folder name of 300 characters, which is found before anything is read."""
    tail = ("analyst-iv-diagnose: error: --out cannot be used: [Errno 36] File name too long: ",)
    return Case(command(file_set("A"), tmp / ("o" * 300)), 2, tail, None)


def unwritable_out(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A folder to be made under a file: only writing finds that out, but it is a bad --out and
    not a bug."""
    (tmp / "a-file").write_text("")
    tail = ("analyst-iv-diagnose: error: [Errno 20] Not a directory: ",)
    return Case(command(file_set("A"), tmp / "a-file" / "out"), 2, tail, None)


def forged_status_line(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Two cells that hold a line feed and the words of a status line: the message and each problem
    stay on one line, so that no line of stderr starts with `status:` but the last of a run that
    wrote its files."""
    forged = "status: ok; wrote diagnosis.md, diagnosis.json to /tmp/forged"

    def edit(text: str) -> str:
        lines = text.splitlines()
        for row in (1, 2):
            lines[row] = lines[row].rsplit(",", 1)[0] + f',"{row}\n{forged}"'
        return "\n".join(lines) + "\n"

    files = edited(file_set("A"), "breakdown", edit, tmp)
    tail = (
        f"analyst-iv-diagnose: error: breakdown.csv: 2 cell(s) cannot be read; first: "
        f"breakdown.csv: row 2, column value: 1 {forged}",
        f"  - breakdown.csv: row 2, column value: 1 {forged}",
        f"  - breakdown.csv: row 3, column value: 2 {forged}",
    )
    return Case(command(files, out), 2, tail, None)


def control_characters_in_a_flag(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A cursor-move sequence and a bell in a flag that the message repeats: they are written as
    \\uXXXX, so that nothing a terminal would act on is printed."""
    argv = command(file_set("A"), out, "--current", "2026-11-23..\x1b[2K\x07")
    tail = ("analyst-iv-diagnose: error: --current: 2026-11-23..\\u001b[2K\\u0007 is not ",)
    return Case(argv, 2, tail, None)


def internal_error(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A bug in the pipeline: not a bad input, so not 2."""

    def boom(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("boom")

    patch.setattr(cli, "run_diagnosis", boom)
    tail = ("analyst-iv-diagnose: internal error: RuntimeError: boom",)
    return Case(command(file_set("A"), out), 3, tail, None)


def needs_answers_with_a_replay(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """The questions stop the run before any model step: a replay with nothing in it is not asked,
    so this is a 5 and not a 4."""
    files = edited(file_set("A"), "header", without("as_of:"), tmp)
    (tmp / "replay.json").write_text('{"mapping": [], "draft": []}')
    line = f"status: needs_answers; wrote diagnosis.md, diagnosis.json to {out}"
    return Case(modelled(files, out, "--replay", str(tmp / "replay.json")), 5, (line,), BOTH_FILES)


def no_model_with_a_replay(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Two flags that contradict each other, found before the replay file is looked for."""
    argv = command(file_set("A"), out, "--replay", str(tmp / "missing.json"))
    tail = ("analyst-iv-diagnose: error: --no-model and --replay cannot be used together",)
    return Case(argv, 2, tail, None)


def replay_that_cannot_be_read(tmp: Path, out: Path, text: str | None) -> Case:
    """The model side failed, which is a 4, and nothing is written: no file at all with None,
    else a file that holds this text."""
    replay = tmp / "replay.json"
    if text is not None:
        replay.write_text(text)
    argv = modelled(file_set("A"), out, "--replay", str(replay))
    tail = (f"analyst-iv-diagnose: error: {replay}: cannot be read as a replay file: ",)
    return Case(argv, 4, tail, None)


def unreadable_replay(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A replay file that is not there."""
    return replay_that_cannot_be_read(tmp, out, None)


def replay_nested_too_deep(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Brackets nested deeper than the parser reads: a hostile file, and not a bug."""
    return replay_that_cannot_be_read(tmp, out, "[" * 200_000)


def replay_with_a_huge_integer(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """An integer of more than 4,300 digits, which Python refuses to read."""
    return replay_that_cannot_be_read(tmp, out, '{"mapping": [' + "9" * 5000 + "]}")


@pytest.mark.parametrize(
    "build",
    [
        needs_answers,
        needs_answers_with_a_replay,
        no_window_before_the_base,
        unreadable_input,
        unreadable_input_once,
        out_name_too_long,
        unwritable_out,
        forged_status_line,
        control_characters_in_a_flag,
        internal_error,
        no_model_with_a_replay,
        unreadable_replay,
        replay_nested_too_deep,
        replay_with_a_huge_integer,
    ],
    ids=lambda build: build.__name__,
)
def test_exit_statuses(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    build: Callable[[Path, Path, pytest.MonkeyPatch], Case],
) -> None:
    out = tmp_path / "out"
    case = build(tmp_path, out, monkeypatch)

    status, stdout, stderr = run(capsys, *case.argv)

    assert status == case.status
    assert stdout == ""
    lines = stderr.splitlines()[-len(case.tail) :]
    assert len(lines) == len(case.tail), stderr
    assert all(line.startswith(start) for line, start in zip(lines, case.tail, strict=True)), stderr
    # `status:` starts the last line of the runs that wrote their files (0, 1 and 5) and no other.
    status_lines = [line for line in stderr.splitlines() if line.startswith("status:")]
    assert len(status_lines) == (case.status in (0, 1, 5)), stderr
    written = sorted(path.name for path in out.iterdir()) if out.exists() else None
    assert written == case.files
    for name, text in case.holds:
        assert text in (out / name).read_text(encoding="utf-8")


def test_what_argparse_refuses_is_status_2(capsys: pytest.CaptureFixture[str]) -> None:
    status, stdout, stderr = run(capsys)

    assert (status, stdout) == (2, "")
    assert stderr.splitlines()[-1] == (
        "analyst-iv-diagnose: error: the following arguments are required: command"
    )


@pytest.mark.parametrize(
    ("flags", "expected"),
    [
        pytest.param(
            "--header h.md --brief br.md --breakdown b.csv --current 2026-W48 --base 2026-W47"
            " --no-model",
            DiagnoseRequest(
                paths={"header": "h.md", "brief": "br.md", "breakdown": "b.csv"},
                current="2026-W48",
                base="2026-W47",
                no_model=True,
                max_repairs=DEFAULT_MAX_REPAIRS,
            ),
            id="every-flag",
        ),
        pytest.param(
            "",
            DiagnoseRequest(
                paths={}, current=None, base=None, no_model=False, max_repairs=DEFAULT_MAX_REPAIRS
            ),
            id="only-out",
        ),
    ],
)
def test_every_flag_reaches_the_request(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    flags: str,
    expected: DiagnoseRequest,
) -> None:
    asked: list[Any] = []

    def stop(*args: Any, **kwargs: Any) -> None:
        asked.append(args[0])
        raise InputError("stop here")

    monkeypatch.setattr(cli, "run_diagnosis", stop)

    status, stdout, stderr = run(capsys, "diagnose", *flags.split(), "--out", str(tmp_path / "o"))

    assert (status, stdout, asked) == (2, "", [expected])
    assert stderr == "analyst-iv-diagnose: error: stop here\n"


@pytest.mark.parametrize(
    ("flags", "chosen"),
    [
        pytest.param("", ("live", DEFAULT_MODEL), id="a-live-model-by-default"),
        pytest.param("--model other", ("live", "other"), id="a-named-model"),
        pytest.param("--no-model", None, id="none-with-no-model"),
        pytest.param("--replay {file} --model other", ("ReplayProposer", None), id="a-replay"),
    ],
)
def test_the_flags_choose_the_proposer(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    flags: str,
    chosen: tuple[str, str | None] | None,
) -> None:
    (tmp_path / "replay.json").write_text('{"draft": []}')
    asked: list[Any] = []

    def stop(*args: Any, **kwargs: Any) -> None:
        asked.append(args[1])
        raise InputError("stop here")

    monkeypatch.setattr(cli, "run_diagnosis", stop)
    flags = flags.format(file=tmp_path / "replay.json").split()

    assert run(capsys, "diagnose", *flags, "--out", str(tmp_path / "o"))[0] == 2

    (proposer,) = asked
    if proposer is None:
        described = None
    elif isinstance(proposer, NoLiveModel):
        described = ("live", proposer.model)
    else:
        described = (type(proposer).__name__, None)
    assert described == chosen


# ----------------------------------------------------------------------------- the streams


def test_the_version_and_the_help_go_to_stdout(capsys: pytest.CaptureFixture[str]) -> None:
    # The version is argparse's own and, as for every program, goes to stdout.
    assert run(capsys, "--version") == (0, f"analyst-iv-diagnose {__version__}\n", "")
    # So is the help of the command, which says what every exit status is.
    status, stdout, stderr = run(capsys, "diagnose", "--help")
    assert (status, stderr) == (0, "")
    for code, says in (
        (cli.EXIT_OK, "diagnosis.md and diagnosis.json were written and no sentence was dropped"),
        (
            cli.EXIT_TRIMMED,
            "they were written and at least one sentence did not pass the checks and is listed"
            " under Not supported",
        ),
        (
            cli.EXIT_BAD_INPUT,
            "an input cannot be used, a flag is wrong, or --out holds results or cannot be written",
        ),
        (cli.EXIT_INTERNAL, "an internal error"),
        (
            cli.EXIT_MODEL,
            "the model or its replay failed (no credentials, a replay used up, an answer that"
            " stayed unusable)",
        ),
        (cli.EXIT_NEEDS_ANSWERS, "the inputs do not give everything a diagnosis needs"),
    ):
        assert f"{code} {says}" in " ".join(stdout.split())


@pytest.mark.parametrize(
    ("argv", "status"), [(["--version"], 0), (["diagnose"], 2)], ids=["version", "diagnose"]
)
def test_python_dash_m_ends_with_the_status_of_main(argv: list[str], status: int) -> None:
    done = subprocess.run(
        [sys.executable, "-m", "analyst_iv_diagnose", *argv],
        capture_output=True,
        text=True,
        check=False,
    )

    assert done.returncode == status, done.stderr


# ----------------------------------------------------------------------------- results


@pytest.mark.parametrize(
    ("blocker", "message"),
    [
        ("diagnosis.md", "{out} already holds results; use --force to replace them"),
        ("diagnosis.json", "{out} already holds results; use --force to replace them"),
        ("", "{out} exists and is not a folder"),
    ],
    ids=["markdown", "json", "a-file"],
)
def test_results_are_not_overwritten_without_force(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    blocker: str,
    message: str,
) -> None:
    out = tmp_path / "out"
    if blocker:  # either of the two files alone is a result
        out.mkdir()
        (out / blocker).write_text("old", encoding="utf-8")
    else:  # a file where the folder should be
        out.write_text("old", encoding="utf-8")
    asked: list[Any] = []
    monkeypatch.setattr(cli, "run_diagnosis", lambda *args, **kwargs: asked.append(args))

    status, stdout, stderr = run(capsys, *command(file_set("A"), out))

    assert (status, stdout) == (2, "")
    assert stderr == f"analyst-iv-diagnose: error: {message.format(out=out)}\n"
    assert asked == []  # before anything is read, so before any model could be asked
    assert (out / blocker if blocker else out).read_text(encoding="utf-8") == "old"


def test_results_that_appear_while_the_run_works_are_not_overwritten_either(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Another run (or a person) puts a report in --out after the check and before the write."""
    out = tmp_path / "out"
    real = cli.run_diagnosis

    def run_and_meanwhile(*args: Any, **kwargs: Any) -> Any:
        result = real(*args, **kwargs)
        out.mkdir()
        (out / "diagnosis.md").write_text("theirs", encoding="utf-8")
        return result

    monkeypatch.setattr(cli, "run_diagnosis", run_and_meanwhile)

    status, stdout, stderr = run(capsys, *command(file_set("A"), out))

    assert (status, stdout) == (2, "")
    assert stderr.splitlines()[-1] == (
        f"analyst-iv-diagnose: error: {out} already holds results; use --force to replace them"
    )
    assert [path.name for path in out.iterdir()] == ["diagnosis.md"]
    assert (out / "diagnosis.md").read_text(encoding="utf-8") == "theirs"


def test_force_replaces_the_results(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    out = tmp_path / "out"
    out.mkdir()
    for name in BOTH_FILES:
        (out / name).write_text("old", encoding="utf-8")

    assert run(capsys, *command(file_set("A"), out, "--force"))[0] == 0

    assert (out / "diagnosis.md").read_text(encoding="utf-8") != "old"
    assert json.loads((out / "diagnosis.json").read_text(encoding="utf-8"))["status"] == "ok"
```

<!-- file: analyst-iv-diagnose/tests/replays/clean.json -->
```json
{
 "mapping": [
  {"size_quote": "fell 8% week over week", "direction_quote": "fell 8% week over week", "segment_quote": "iOS looks worst", "cause_quote": "the new tutorial that shipped in iOS 3.4 caused it", "other_metric_quote": "D1 retention also looks down"}
 ],
 "draft": [
  {"sentences": [
   {"section": "premise", "text": "The brief says \"fell 8% week over week\"; the computed change is -7.99%, which agrees with the brief's 8% at its rounding.", "cites": ["paragraph 2", "premise|stat=\"size_agrees\"", "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "premise", "text": "The brief says \"iOS looks worst\"; iOS ranks 1 among the platforms by the size of its change.", "cites": ["paragraph 2", "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"rank\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "premise", "text": "The brief says \"the new tutorial that shipped in iOS 3.4 caused it\"; this report treats that as a hypothesis, not a finding.", "cites": ["paragraph 2", "premise|stat=\"cause_event\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "what_moved", "text": "Daily active players fell 7.99% from 5,688.7 to 5,234.4.", "cites": ["movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\"", "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"base\"", "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"current\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "range", "text": "The change of -7.99% is larger than all 12 earlier changes, measured from the median of the 12 and this change, 0.49%; the smallest p this check can give with 12 earlier changes is 0.0769.", "cites": ["range|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"current\"", "range|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"n\"", "range|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"median\"", "range|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"p_min\"", "looks|stat=\"m\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "range", "text": "The change of the base window, 0.14%, is within the range of the 11 earlier changes; the smallest p this check can give with 11 earlier changes is 0.0833.", "cites": ["range|metric=\"Daily active players\"|win=\"W0\"|seg=\"all\"|stat=\"current\"", "range|metric=\"Daily active players\"|win=\"W0\"|seg=\"all\"|stat=\"n\"", "range|metric=\"Daily active players\"|win=\"W0\"|seg=\"all\"|stat=\"p_min\"", "looks|stat=\"m\""], "kind": "describes", "metric": "Daily active players", "windows": "W0", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "iOS fell 12.07%.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "iOS accounts for -8.59 pp of the -7.99% change.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"contribution_pp\"", "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"share_of_change\"", "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\""], "kind": "accounts", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "iOS fell 11.54% in the US.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"(crossed)\"|seg=\"platform=iOS;country=US\"|stat=\"own_change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS;country=US", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "The fall is concentrated in iOS, which holds 107.5% of the net change.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"share_of_change\"", "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"share_base\""], "kind": "accounts", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "iOS is the only platform that fell.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\"", "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=Android\"|stat=\"own_change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "conclusions", "text": "Daily active players changed by -7.99% week over week.", "cites": ["movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "recommendations", "text": "A 5% level needs 19 earlier changes and there are 12.", "cites": ["parameters|name=\"p_reference\"|stat=\"value\"", "range|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"five_percent_n\"", "range|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"n\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "provide_data"},
   {"section": "recommendations", "text": "Split the change by country: the US fell 9.79%.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"country\"|seg=\"country=US\"|stat=\"own_change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "country=US", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "split_by country", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "investigate"}
  ]}
 ]
}
```

<!-- file: analyst-iv-diagnose/tests/replays/blockers.json -->
```json
{
 "mapping": [
  {"size_quote": "fell 8% week over week", "direction_quote": "fell 8% week over week", "segment_quote": "iOS looks worst", "cause_quote": "the new tutorial that shipped in iOS 3.4 caused it", "other_metric_quote": "D1 retention also looks down"}
 ],
 "draft": [
  {"sentences": [
   {"section": "what_moved", "text": "Daily active players fell 7.99% from 5,688.7 to 5,234.4.", "cites": ["movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\"", "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"base\"", "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"current\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "iOS fell 12.70%.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "The new tutorial made players leave iOS.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "conclusions", "text": "Daily active players changed by -7.99% week over week.", "cites": ["movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"}
  ]},
  {"sentences": [
   {"section": "what_moved", "text": "Daily active players fell 7.99% from 5,688.7 to 5,234.4.", "cites": ["movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\"", "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"base\"", "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"current\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "iOS fell 12.07%.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "The new tutorial made players leave iOS.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "conclusions", "text": "Daily active players changed by -7.99% week over week.", "cites": ["movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"}
  ]},
  {"sentences": [
   {"section": "what_moved", "text": "Daily active players fell 7.99% from 5,688.7 to 5,234.4.", "cites": ["movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\"", "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"base\"", "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"current\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "iOS fell 12.07%.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "where", "text": "The new tutorial made players leave iOS.", "cites": ["split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "platform=iOS", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"},
   {"section": "conclusions", "text": "Daily active players changed by -7.99% week over week.", "cites": ["movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\""], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "expect": {"metric": "none", "segment": "none", "relation": "none", "within_days": "none", "share_percent": "none", "duration_weeks": "none"}, "action": "none"}
  ]}
 ]
}
```

### Step 2 — run them and watch them fail

```bash
# expect: fail
python -m pytest tests/test_verify.py tests/test_tamper.py tests/test_end_to_end.py tests/test_cli.py -q
```

The first collection error:

```text
tests/test_verify.py:22: in <module>
    from analyst_iv_diagnose import verify as composed
E   ImportError: cannot import name 'verify' from 'analyst_iv_diagnose' (src/analyst_iv_diagnose/__init__.py)
```

the second:

```text
tests/test_tamper.py:15: in <module>
    from analyst_iv_diagnose.verify import verify
E   ModuleNotFoundError: No module named 'analyst_iv_diagnose.verify'
```

and the summary:

```text
=========================== short test summary info ============================
ERROR tests/test_verify.py
ERROR tests/test_tamper.py
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
2 errors in 0.XXs
```

Both are the right failure: `analyst_iv_diagnose.verify` does not exist yet, so the two files that import it stop at collection, and since collection stops the run no row of the other two files runs in this command (the lines of the traceback that name the interpreter's import machinery or a path on the machine are left out of the quote). Run on their own, 5 of the 7 rows of the end-to-end file fail, the 4 runs of the command with `--brief` or `--replay` because argparse ends them with status 2 and the direct call of `run_diagnosis` because it answers `ok` where the wrong figure and the cause must be dropped (the 2 rows that read the replay files pass), and every row of the command-line file errors in its fixture, since `cli` does not name `AnthropicProposer` yet.

### Step 3 — write the implementation

`verify.py` joins the size limits of the draft and the six checks, in the order of the contract, into `verify(report, ledger, gates, closed)`, and `run_draft` asks the model for the draft through the repair loop, then drops what still fails and what that leaves unmet on the kept report (a conclusion may cite only entries that the body cites, so dropping a body sentence can fail a conclusion), round after round until `verify` and `conditions_on_kept_set` have nothing to say; a round that finds problems and can drop nothing raises, since that report must not be written. `run_diagnosis` asks the premise only of a run that has a brief and that no question has stopped, prepares the ledger again with the quotes it got, builds the closed sets, asks the draft, and gives the report the kept and the dropped sentences and the attempts of both steps; a run that dropped a sentence has the status `trimmed`. Its `on_attempt` is now given one line of progress for each attempt (`<stage> attempt <n>: <k> problem(s) to repair` or `no problems`, the line that Provenance prints for the same attempt), where an earlier task gave it the attempt itself. `cli.py` gains `--brief` as a role flag, `--replay FILE` (one file in the format of `ReplayProposer`, so a run that has one says `hand-written` in its report) and `--model MODEL`, refuses `--no-model` with `--replay` as a bad input, and ends a run whose model or replay failed with status 4 and no files. Every line of stderr goes through the one printer `_say`: a line break in what a file or a flag wrote becomes a space and a control character is written as `\uXXXX`, so that no word of a file can start a line of its own, in particular one that starts with `status:`. A replay file that the parser cannot read at all (brackets nested too deep, an integer of more than 4,300 digits) is a `ProposerError` like any other unreadable replay. The three checks that cost nothing and come before any model call (two flags that contradict each other, an `--out` that is a file, an `--out` that already holds results) do not look at whether `--out` can be written: that is found by the write, after the model calls.

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/verify.py -->
```python
# Origin: slice 1's verify.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: drop_failed.
# Adapted here: DraftOutcome, verify, run_draft.
"""The verifier composed, and the draft step: ask, verify, repair, drop, verify again.

`verify` runs the size limits and the six checks on every sentence and joins what they find, so
one sentence that breaks several rules gets all their problems and the model can mend them in one
round. The order is the contract's: sizes, evidence, figures, binding, claims, gates, reasons.

`run_draft` asks for the draft through the repair loop, which sends the problems back at most
`max_repairs` times. What still fails after the last attempt is dropped, not repaired and not
softened, and listed with the rules it broke; the sentences that are left keep their ids, because a
reader of the report cites them. The kept report is then looked at again, because the rules do not
all judge a sentence alone: a conclusion may cite only what the body cites, and a condition that
an investigation is read on the kept set can fail when the sentence it rested on is gone. What
fails then is dropped too, until nothing does. A problem that no sentence can be dropped for means
a bug, not a model fault.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from analyst_iv.proposers import Proposer

from analyst_iv_diagnose.draft import (
    ClosedSets,
    DraftReport,
    Dropped,
    build_request,
    check_sizes,
    parse_report,
)
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS, Attempt, AttemptLog, run_with_repairs
from analyst_iv_diagnose.verify_binding import check_binding
from analyst_iv_diagnose.verify_claims import check_claims
from analyst_iv_diagnose.verify_evidence import check_evidence
from analyst_iv_diagnose.verify_figures import check_figures
from analyst_iv_diagnose.verify_gates import check_gates
from analyst_iv_diagnose.verify_reasons import check_reasons, conditions_on_kept_set


@dataclass(frozen=True, kw_only=True)
class DraftOutcome:
    kept: DraftReport  # sentences that passed every check, and every condition on the kept set
    dropped: tuple[Dropped, ...]  # what still failed after the repairs, with the rule codes
    log: AttemptLog


def verify(
    report: DraftReport, ledger: Ledger, gates: Gates, closed: ClosedSets
) -> tuple[Problem, ...]:
    """Run the size limits, then evidence, figures, binding, claims, gates and reasons; one
    Problem per violation."""
    return (
        *check_sizes(report),
        *check_evidence(report, ledger),
        *check_figures(report, ledger, closed),
        *check_binding(report, ledger, closed),
        *check_claims(report, ledger, closed, gates),
        *check_gates(report, ledger, gates),
        *check_reasons(report, ledger, closed, gates),
    )


def drop_failed(
    report: DraftReport, problems: tuple[Problem, ...]
) -> tuple[DraftReport, tuple[Dropped, ...]]:
    """Remove every sentence that has a problem; return what is left and what was dropped."""
    dropped = tuple(
        Dropped(sentence=sentence, problems=found)
        for sentence in report.sentences
        if (found := tuple(problem for problem in problems if problem.where == sentence.id))
    )
    return report.without({item.sentence.id for item in dropped}), dropped


def run_draft(
    ledger: Ledger,
    gates: Gates,
    closed: ClosedSets,
    proposer: Proposer,
    *,
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> DraftOutcome:
    """Draft through the repair loop, then drop what still fails and what that leaves unmet, round
    after round, until the kept set is clean. `closed` is what the parser reads the answer
    against."""
    result = run_with_repairs(
        build_request(ledger, gates, closed),
        proposer,
        parse=lambda text: parse_report(text, closed),
        check=lambda report: verify(report, ledger, gates, closed),
        max_repairs=max_repairs,
        on_attempt=on_attempt,
    )
    kept, dropped = result.parsed, ()
    while left := (*verify(kept, ledger, gates, closed), *conditions_on_kept_set(kept, gates)):
        kept, more = drop_failed(kept, left)
        if not more:
            lines = "; ".join(problem.line() for problem in left)
            raise RuntimeError(f"the kept report still fails its checks, which is a bug: {lines}")
        dropped += more
    return DraftOutcome(kept=kept, dropped=dropped, log=result.log)
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py -->
```python
"""The pipeline: read, premise, compute, gates, draft, verify, report.

`prepare` is the part that needs no model: the files, the header, the windows, the breakdown, the
checks, the arithmetic, the ledger and the gates. `run_diagnosis` asks the model its two questions
when it has one (the quotes of the brief, then the draft, which the checks verify, repair and trim),
puts what it gets into the `Diagnosis` that the report prints and looks at the final text before
anything is written.

A run that cannot go on for want of answers stops where it is. The `Prepared` that it returns holds
what exists by then and the questions; its ledger holds the parsed entries and the lines of the
header, and nothing after the stop has been computed.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final

from analyst_iv.proposers import Proposer

from analyst_iv_diagnose.computed_table import (
    Computed,
    change_texts,
    facts,
    segment_names,
    withheld_ids,
)
from analyst_iv_diagnose.decompose import analyse
from analyst_iv_diagnose.draft import closed_sets
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.gates import Gates, blockers_printed, compute_gates, gate_facts
from analyst_iv_diagnose.header import Header, HeaderRead, leading_header, read_header
from analyst_iv_diagnose.inputs import Inputs, Role, read_inputs
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.periods import Windows, build_windows
from analyst_iv_diagnose.premise import Premise, PremiseQuotes, read_premise, run_premise
from analyst_iv_diagnose.problems import Question, QuestionKind
from analyst_iv_diagnose.quality import Check, run_checks, window_shape_questions
from analyst_iv_diagnose.readers.breakdown import Breakdown, read_breakdown
from analyst_iv_diagnose.repair import Attempt, AttemptLog
from analyst_iv_diagnose.report import Diagnosis, Status, missing_blockers, render_markdown
from analyst_iv_diagnose.tables import blocker_line
from analyst_iv_diagnose.verify import run_draft

LEDGER_CHARACTERS: Final[int] = 400_000  # the most that the rendered ledger may hold

_NEEDS_AGGREGATION: Final = Question(
    kind="missing",
    path="header.aggregation",
    text="the header has no aggregation; give how a window's value is made from the table"
    " (sum, mean or as_given)",
)
# The refusals of `analyse` that a table or a header answers with a question, not an error: how
# the text of a refusal begins, and the kind and the path of the question it becomes.
_ASKED: Final[tuple[tuple[str, QuestionKind, str], ...]] = (
    ("the denominator of ", "data", "breakdown"),
    ("the first step of ", "data", "breakdown"),
    ("a funnel has at most ", "data", "header.funnel_steps"),
    ("a funnel breakdown needs funnel_steps", "missing", "header.funnel_steps"),
)


@dataclass(frozen=True, kw_only=True)
class DiagnoseRequest:
    """What the command line asked for."""

    paths: Mapping[Role, str | Path]
    current: str | None  # --current and --base give the windows instead of the header keys
    base: str | None
    no_model: bool
    max_repairs: int


@dataclass(frozen=True, kw_only=True)
class DiagnoseResult:
    """The run's outcome; an input error, a bug or a model failure is raised, not returned."""

    status: Status
    diagnosis: Diagnosis
    questions: tuple[Question, ...]


@dataclass(frozen=True, kw_only=True)
class Prepared:
    """The first half of the pipeline: everything up to and including the gates, no model."""

    inputs: Inputs
    header: Header | None  # None when questions stop the run
    windows: Windows | None
    breakdown: Breakdown | None  # None for a retention headline
    checks: tuple[Check, ...]
    computed: Computed | None
    ledger: Ledger
    gates: Gates | None
    questions: tuple[Question, ...]


def prepare(request: DiagnoseRequest, premise: PremiseQuotes | None = None) -> Prepared:
    """Read, compute and gate without a model.

    `premise`, the accepted quotes of the brief, is read against the headline and its segments
    into the premise entries of the ledger; without it the ledger holds none.
    """
    inputs = read_inputs(request.paths)
    read = _read_header(inputs, request)
    parsed = inputs.ledger.extended(read.facts)
    stopped = Prepared(
        inputs=inputs,
        header=None,
        windows=None,
        breakdown=None,
        checks=(),
        computed=None,
        ledger=parsed,
        gates=None,
        questions=read.questions,
    )
    header = read.header
    if header is None:
        return stopped
    stopped = replace(stopped, header=header)
    windows = build_windows(header.current, header.base, header.basis)
    if windows is None:
        return replace(stopped, questions=window_shape_questions(header))
    stopped = replace(stopped, windows=windows)
    _refuse_roles(header, request)
    breakdown = read_breakdown(inputs.tables["breakdown"], header)
    stopped = replace(stopped, breakdown=breakdown)
    if breakdown.kind == "additive" and header.aggregation is None:
        return replace(stopped, questions=(_NEEDS_AGGREGATION,))
    checks = run_checks(header, windows, breakdown)
    stopped = replace(stopped, checks=checks)
    try:
        analysis = analyse(breakdown, windows, header)
    except ValueError as error:  # the table cannot give what the header asks of it
        for start, kind, path in _ASKED:
            if str(error).startswith(start):
                return replace(
                    stopped, questions=(Question(kind=kind, path=path, text=str(error)),)
                )
        raise InputError(str(error)) from error
    computed = Computed(
        header=header,
        windows=windows,
        checks=checks,
        movements=(analysis.movement,),
        additive=analysis.additive,
        ratio=analysis.ratio,
        total_effects=analysis.effects,
        funnel=analysis.funnel,
        daily=analysis.daily,
        denominators=analysis.denominators,
    )
    if premise is not None:
        computed = replace(computed, premise=_read_premise(premise, computed))
    ledger = parsed.extended(facts(computed))
    ledger = ledger.withhold(withheld_ids(ledger, computed))
    gates = compute_gates(ledger, header=header, events=(), has_brief="brief" in request.paths)
    ledger = ledger.extended(gate_facts(gates))
    size = len(ledger.render())
    if size > LEDGER_CHARACTERS:
        return replace(stopped, questions=(_too_large(ledger, size),))
    return replace(stopped, computed=computed, ledger=ledger, gates=gates)


def run_diagnosis(
    request: DiagnoseRequest,
    proposer: Proposer | None = None,
    *,
    on_attempt: Callable[[str], None] | None = None,
) -> DiagnoseResult:
    """Run the whole pipeline; no proposer or no_model skips the premise and the draft.

    The premise is asked only when a brief was given, and the draft whenever the files give no
    question. `on_attempt` is given one line of progress as each model attempt ends."""
    model = None if request.no_model else proposer
    prepared = prepare(request)
    logs: tuple[AttemptLog, ...] = ()
    stopped = prepared.header is None or prepared.gates is None  # a question stops the run
    if model is not None and "brief" in request.paths and not stopped:
        quotes, log = run_premise(
            prepared.inputs.ledger,
            model,
            metric=prepared.header.metric,
            max_repairs=request.max_repairs,
            on_attempt=_progress("mapping", on_attempt),
        )
        prepared, logs = prepare(request, quotes), (log,)
    closed = kept = None
    dropped = ()
    if model is not None and prepared.header is not None and prepared.gates is not None:
        closed = closed_sets(
            prepared.ledger, prepared.header, prepared.gates, has_brief="brief" in request.paths
        )
        outcome = run_draft(
            prepared.ledger,
            prepared.gates,
            closed,
            model,
            max_repairs=request.max_repairs,
            on_attempt=_progress("draft", on_attempt),
        )
        kept, dropped, logs = outcome.kept, outcome.dropped, (*logs, outcome.log)
    diagnosis = Diagnosis(
        header=prepared.header,
        records=prepared.inputs.records,
        ledger=prepared.ledger,
        computed=prepared.computed,
        gates=prepared.gates,
        closed=closed,
        kept=kept,
        dropped=dropped,
        questions=prepared.questions,
        logs=logs,
        parameters=PARAMETERS,
        no_model=model is None,
        notes=prepared.inputs.notes,
    )
    if prepared.gates is not None:
        must_hold = tuple(blocker_line(blocker) for blocker in blockers_printed(prepared.gates))
        lost = missing_blockers(render_markdown(diagnosis), must_hold)
        if lost:
            raise RuntimeError(
                f"the final text leaves out {len(lost)} line(s) it must print: {lost}"
            )
    status: Status = "needs_answers" if prepared.questions else "trimmed" if dropped else "ok"
    return DiagnoseResult(status=status, diagnosis=diagnosis, questions=prepared.questions)


def _progress(
    stage: str, say: Callable[[str], None] | None
) -> Callable[[Attempt], None] | None:
    """The callback of one model task: the line that Provenance prints for the attempt too."""
    if say is None:
        return None

    def line(attempt: Attempt) -> None:
        found = len(attempt.problems)
        outcome = f"{found} problem(s) to repair" if found else "no problems"
        say(f"{stage} attempt {attempt.number}: {outcome}")

    return line


def _read_header(inputs: Inputs, request: DiagnoseRequest) -> HeaderRead:
    """The header file's lines, else the leading lines of the brief, else no lines at all."""
    flags = {
        key: value
        for key, value in (("current", request.current), ("base", request.base))
        if value is not None
    }
    if "header" in request.paths:
        text, source = inputs.texts["header"], Path(request.paths["header"]).name
    elif "brief" in request.paths:
        text, _ = leading_header(inputs.texts["brief"])
        source = f"{Path(request.paths['brief']).name} (leading lines)"
    else:
        text, source = "", "header"
    return read_header(text, source=source, flags=flags)


def _read_premise(quotes: PremiseQuotes, computed: Computed) -> Premise:
    """The quotes read against the headline's change and the segments that the ledger holds. The
    events and the retention change are passed when the run computes them."""
    change_pct, change = change_texts(computed.movements[0])
    return read_premise(
        quotes,
        metric=computed.header.metric,
        change_pct=change_pct,
        change=change,
        segments=segment_names(computed),
        events=(),
        retention_metric=None,
        retention_change_pp=None,
    )


def _refuse_roles(header: Header, request: DiagnoseRequest) -> None:
    """The files that were given against the files that the header's headline reads."""
    if header.headline == "retention":
        if "breakdown" in request.paths:
            raise InputError(
                "a breakdown is not read when the headline is retention; leave out --breakdown"
            )
        if "retention" not in request.paths:
            raise InputError("headline: retention needs --retention FILE")
    elif "breakdown" not in request.paths:
        raise InputError(
            "a breakdown is needed: pass --breakdown FILE"
            " (or set headline: retention in the header and pass --retention FILE)"
        )


def _too_large(ledger: Ledger, size: int) -> Question:
    """The Question of a ledger over its limit: the files that hold it, the largest first."""
    sizes: dict[str, int] = {}
    for entry, line in zip(ledger, ledger.render().split("\n"), strict=True):
        sizes[entry.file] = sizes.get(entry.file, 0) + len(line)
    parts = ", ".join(
        f"{file} ({characters:,} characters)"
        for file, characters in sorted(sizes.items(), key=lambda part: -part[1])
    )
    return Question(
        kind="data",
        path="ledger",
        text=f"the ledger renders to {size:,} characters and the limit is {LEDGER_CHARACTERS:,};"
        f" collapse the largest parts: {parts}",
    )
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py -->
```python
# Origin: slice 1's cli.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: _listed.
# Adapted here: EXIT_OK, EXIT_TRIMMED, EXIT_BAD_INPUT, EXIT_INTERNAL, EXIT_MODEL,
# EXIT_NEEDS_ANSWERS, OUTPUT_EXIT (was _EXIT), build_parser, _say, _diagnose (was _readout), main.
# New here: _proposer.
"""`analyst-iv-diagnose diagnose`: one flag per input role, the exit codes and the status line.

It does four things and nothing else: it makes the three checks that cost nothing (two flags that
contradict each other, an --out that is a file, an --out that already holds results) before
anything is paid for, makes the proposer that a model step will ask (a replay file, or the live
model; none with --no-model), runs `diagnose.run_diagnosis` and writes the two files it returns.
An --out that cannot be written in any other way (no permission, a folder to be made under a file)
is found only by the write, after the model calls.
Every status of the run is an exit status, so that a script can tell a complete diagnosis from a
trimmed one and from a stop for answers. Nothing is ever printed on stdout (but the version and the
help, which are argparse's own): progress, the last line and every error go to stderr, each as one
line (see `_say`).
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final

from analyst_iv.proposers import (
    DEFAULT_MODEL,
    AnthropicProposer,
    Proposer,
    ProposerError,
    ReplayProposer,
)

from analyst_iv_diagnose import __version__
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.inputs import Role
from analyst_iv_diagnose.ledger import one_line
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import OUTPUT_NAMES, Status, write_outputs
from analyst_iv_diagnose.tables import _controls

EXIT_OK: Final[int] = 0
EXIT_TRIMMED: Final[int] = 1  # written, at least one sentence not supported
# With 3 and 4 no report file is written, and with 2 none is either but for one case: the two
# files are renamed one after the other, so a second rename that fails may leave a new
# diagnosis.md (see write_outputs). A report that cannot be made (3) leaves not even the folder.
EXIT_BAD_INPUT: Final[int] = 2  # an input cannot be used, bad flags, --out unusable
EXIT_INTERNAL: Final[int] = 3  # a bug
EXIT_MODEL: Final[int] = 4  # the model, or its replay, failed
EXIT_NEEDS_ANSWERS: Final[int] = 5  # questions listed in the report
OUTPUT_EXIT: Final[Mapping[Status, int]] = {
    "ok": EXIT_OK,
    "trimmed": EXIT_TRIMMED,
    "needs_answers": EXIT_NEEDS_ANSWERS,
}

# The flag of each input role that the command reads so far, in the order of --help. A role is
# added to the command by a line here: `inputs` reads all six already.
_ROLE_FLAGS: Final[Mapping[Role, str]] = {
    "header": "key: value lines in a Markdown or text file: what the metric is and which windows",
    "breakdown": "CSV, long form, one row per period and segment; needed unless the header says"
    " headline: retention",
    "brief": "Word, Markdown or text: what the person who asked believes about the move, read for"
    " the premise only (it maps no other input)",
}


def build_parser() -> argparse.ArgumentParser:
    """The parser: the subcommand `diagnose` with its flags and `--version`."""
    parser = argparse.ArgumentParser(
        prog="analyst-iv-diagnose",
        description=(
            "Reads the files of a metric that moved between two windows and writes a diagnosis "
            "of where it moved, in which code computes every figure and decides what may be "
            "said. Advisory only."
        ),
    )
    parser.add_argument("--version", action="version", version=f"analyst-iv-diagnose {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    command = commands.add_parser(
        "diagnose",
        help="read the files of a metric movement and write diagnosis.md and diagnosis.json",
        description=(
            "Exit status: 0 diagnosis.md and diagnosis.json were written and no sentence was "
            "dropped, 1 they were written and at least one sentence did not pass the checks and "
            "is listed under Not supported, 2 an input cannot be used, a flag is wrong, or --out "
            "holds results or cannot be written, 3 an internal error, "
            "4 the model or its replay failed (no credentials, a replay used up, an answer that "
            "stayed unusable), 5 the inputs do not give everything a diagnosis needs (the "
            "questions are in the report). With 3 and 4 no report file is written, and with 2 "
            "none is either but for one case: the two files are written under temporary names, "
            "which needs permission to create new files in --out, and renamed one after the "
            "other, so when the second rename fails (a full disk, a directory or an immutable "
            "file where diagnosis.json goes) a new diagnosis.md may already be in place, without "
            "a diagnosis.json or, with --force, beside the old diagnosis.json; the message names "
            "the file, and a run with --force after the cause is mended replaces both. An empty "
            "--out folder may stay when it was made and a file could not be written."
        ),
    )
    for role, words in _ROLE_FLAGS.items():
        command.add_argument(f"--{role}", metavar="FILE", help=words)
    command.add_argument(
        "--current",
        metavar="RANGE",
        help="the current window instead of the header's: an ISO range such as "
        "2026-11-23..2026-11-29, one ISO date, or an ISO week such as 2026-W48",
    )
    command.add_argument(
        "--base", metavar="RANGE", help="the window to compare it with, written the same way"
    )
    command.add_argument(
        "--no-model",
        action="store_true",
        help="ask no model: write the parts that code prints",
    )
    command.add_argument(
        "--replay",
        metavar="FILE",
        help="saved answers instead of a model: a JSON object of lists, one for each task"
        " (mapping, draft); cannot be used with --no-model",
    )
    command.add_argument(
        "--model",
        metavar="MODEL",
        default=DEFAULT_MODEL,
        help=f"the model to ask (default {DEFAULT_MODEL}); ignored with --replay",
    )
    command.add_argument(
        "--out",
        required=True,
        metavar="DIR",
        help="where diagnosis.md and diagnosis.json are written",
    )
    command.add_argument("--force", action="store_true", help="replace the results in --out")
    return parser


def _say(*lines: str) -> None:
    """Print each line to stderr as one line. What a file or a flag wrote is in the messages: a
    line break in it becomes a space, and a control character is written as \\uXXXX, so that no
    word of a file can start a line of its own (in particular one that starts with `status:`,
    which is the last line of a run that wrote its files and no other) or move the cursor."""
    for line in lines:
        print(_controls(one_line(line)), file=sys.stderr)


def _listed(problems: Iterable[str]) -> list[str]:
    return [f"  - {problem}" for problem in problems]


def _proposer(args: argparse.Namespace) -> Proposer | None:
    """The proposer that a model step will ask: none with --no-model, else the replay file or the
    live model (the SDK is imported on its first call, so no key is looked for here)."""
    if args.no_model:
        return None
    if args.replay is not None:
        try:
            return ReplayProposer.from_file(args.replay)
        except (RecursionError, ValueError) as error:
            # What from_file lets through: brackets nested deeper than the parser reads, and an
            # integer of more than 4,300 digits. A hostile file is a bad replay, not a bug.
            raise ProposerError(
                f"{args.replay}: cannot be read as a replay file: {error}"
            ) from error
    return AnthropicProposer(model=args.model)


def _diagnose(args: argparse.Namespace) -> int:
    if args.no_model and args.replay is not None:
        _say("analyst-iv-diagnose: error: --no-model and --replay cannot be used together")
        return EXIT_BAD_INPUT
    out = Path(args.out)
    # What costs nothing to check comes first: a file where the folder should be, results that are
    # already there. An --out that cannot be written in any other way is found by the write, after
    # the model calls.
    try:
        if out.exists() and not out.is_dir():
            _say(f"analyst-iv-diagnose: error: {out} exists and is not a folder")
            return EXIT_BAD_INPUT
        if not args.force and any((out / name).exists() for name in OUTPUT_NAMES):
            _say(
                f"analyst-iv-diagnose: error: {out} already holds results;"
                " use --force to replace them"
            )
            return EXIT_BAD_INPUT
    except OSError as error:  # a name too long, a folder that may not be looked into
        _say(f"analyst-iv-diagnose: error: --out cannot be used: {error}")
        return EXIT_BAD_INPUT
    request = DiagnoseRequest(
        paths={
            role: getattr(args, role) for role in _ROLE_FLAGS if getattr(args, role) is not None
        },
        current=args.current,
        base=args.base,
        no_model=args.no_model,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )
    try:
        result = run_diagnosis(request, _proposer(args), on_attempt=_say)
    except InputError as error:
        # The message names the first problem; a file with several has them all listed.
        several = error.problems if len(error.problems) > 1 else ()
        _say(f"analyst-iv-diagnose: error: {error}", *_listed(several))
        return EXIT_BAD_INPUT
    except ProposerError as error:  # the model or its replay failed: nothing is written
        _say(f"analyst-iv-diagnose: error: {error}")
        return EXIT_MODEL
    diagnosis = result.diagnosis
    if args.replay is not None:  # the command says so: the file holds no record of its origin
        diagnosis = replace(diagnosis, replay_origin="hand-written")
    try:
        written = write_outputs(diagnosis, out, force=args.force)
    except OSError as error:  # --out cannot be written (results that appeared meanwhile too)
        _say(f"analyst-iv-diagnose: error: {error}")
        return EXIT_BAD_INPUT
    status = (
        f"trimmed ({len(result.diagnosis.dropped)} sentence(s) not supported)"
        if result.status == "trimmed"
        else result.status
    )
    _say(f"status: {status}; wrote {', '.join(written)} to {out}")
    return OUTPUT_EXIT[result.status]


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command and return its exit code; never raises."""
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as stop:  # --version, --help or a bad flag: argparse has said what it had to
        return int(stop.code or 0)
    try:
        return _diagnose(args)
    except Exception as error:  # a bug here: say so, and do not look like a bad input
        _say(f"analyst-iv-diagnose: internal error: {type(error).__name__}: {error}")
        return EXIT_INTERNAL
```

### Step 4 — run the tests and lint and watch them pass

```text
$ python -m pytest tests/test_verify.py tests/test_tamper.py tests/test_end_to_end.py tests/test_cli.py -q
...............................................                          [100%]
47 passed in 0.XXs
```

```text
$ ruff check src/analyst_iv_diagnose/verify.py src/analyst_iv_diagnose/diagnose.py src/analyst_iv_diagnose/cli.py tests/test_verify.py tests/test_tamper.py tests/test_end_to_end.py tests/test_cli.py
All checks passed!
```

This task adds no example sentence of the contract to the rule rows, which stay as they were. The whole suite and the linter over everything built so far, which also run the scaffold's guard over the new files (nothing here imports Referee, numpy, scipy or yaml, or assigns to an attribute of a slice 1 module), are the last command; its output is not quoted, since it changes with every task.

```bash
python -m pytest -q && ruff check src tests
```

### Step 5, evidence (a record, not a step)

The writers made **46 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. Every one was refused by at least one test.
The changes are to `verify` (a check left out or swapped, the gates and the closed sets mixed up, the repair loop checking the sizes only), `run_draft` (the number of repairs, the progress callback, one look at the kept report in place of rounds, later drops not listed, the conditions on the kept report not read, a report that still fails handed on), `run_diagnosis` (the premise or the draft asked after a stop or with no brief, no second preparation, a model asked when the request says none, each number of repairs, the status of a trimmed run, what the report is not given, a stage name), the command (each flag and exit status of the model steps, the replay label, the progress, the count in the status line, the printer of stderr that makes each line one line and writes a control character out, the replay file that the parser cannot read) and, alone, the checks of figures, binding and claims left out of `verify`.

Three rows of the tamper table were left out, an edit of a window, of a direction word and of a cite: leaving the check of figures out of `verify` fails the number, direction-word and cite rows alike, and leaving the check of binding out fails the segment and window rows alike, so each is refused by the check of a row that stays, and what tells them apart is inside the checks, whose rule rows hold it. The row of the `run_draft` table that sent a sentence over the size limit was left out: leaving the size limits out of `verify` fails the order test. The monkeypatched `trimmed` case of the command-line tests is replaced by the real trimmed run, which fails when the status or the count in the status line is removed, and slice 1's tests that ran every passing row through `verify` and each form of the refusal lists were not carried over, since `tests/test_rules.py` runs every check on every row.

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/src/analyst_iv_diagnose/verify.py analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py analyst-iv-diagnose/tests/test_verify.py analyst-iv-diagnose/tests/test_tamper.py analyst-iv-diagnose/tests/test_end_to_end.py analyst-iv-diagnose/tests/test_cli.py analyst-iv-diagnose/tests/replays/clean.json analyst-iv-diagnose/tests/replays/blockers.json &&
  git commit -m "feat(analyst-iv-diagnose): the six checks composed, the model steps and the offline end to end"
)
```

**Limits.**
- The live model was never used: `AnthropicProposer` is not built or called in any test (a stand-in replaces it in the command-line tests, and every other run is a replay), so that `--model` and the default model reach it is held only by the stand-in, and what it does with a key and a network, and whether the Anthropic API accepts the premise and draft schemas, was not run.
- Both replays are written by hand, not recorded from a model: they show that the pipeline treats a draft that passes, and one that does not, as intended, and say nothing about whether a draft that a model writes, with its own words and cites, passes the six checks or how many repairs it needs.
- Nothing yet reads a change log, a retention table or a players file, so the cause and the other metric of the premise are the brief's own words and are compared with no data, and `conditions_on_kept_set` gives no problem at this step: the loop that reads it is held by a test with a stand-in that does, and what the real condition will read was not tried on any draft.
- The command has no flag for the number of repairs: `run_diagnosis` reads it from the request and the command always sends the default, so another number is reached only by calling it directly. The report's Not shown section already names `--changelog` as what clears the missing change log, a flag that the command does not have yet.
- The line of progress is written twice, by `run_diagnosis` and by the report's Provenance, and held equal only by the clean run's test.
- An `--out` that cannot be written for any other reason than the three cheap checks (no permission, a folder to be made under a file) is found only by the write, after the model calls, so that a live run pays for them first.
- At the cut line the rules D10, D13 (the singling-out words, the absence form, and `the only` outside the D5 enumeration) and D19 have no code, and `diagnosis.json` still lists D1 to D19 as verified, as the contract's section 9.3 prescribes; they get code in T26 to T36.
- The changes of Step 5 are hand-made and not exhaustive.
