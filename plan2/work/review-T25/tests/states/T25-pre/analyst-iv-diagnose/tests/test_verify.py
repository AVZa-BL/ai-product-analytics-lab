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
