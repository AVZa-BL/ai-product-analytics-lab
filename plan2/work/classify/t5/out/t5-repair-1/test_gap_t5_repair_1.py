"""What the mutation run found unpinned in repair.py: the records of a run's attempts are frozen
and built by name, and exactly forty problems go back whole."""

from dataclasses import FrozenInstanceError, fields

import pytest
from analyst_iv.proposers import Response

from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.repair import Attempt, AttemptLog, RepairResult
from tests.test_repair import run

ATTEMPT = Attempt(
    number=1, response=Response(text="{}", model="replay"), problems=(), feedback_sent=()
)
LOG = AttemptLog(stage="mapping", attempts=(ATTEMPT,))


@pytest.mark.parametrize(
    ("record", "positional"),
    [
        pytest.param(ATTEMPT, (1, ATTEMPT.response, (), ()), id="attempt"),
        pytest.param(LOG, ("mapping", (ATTEMPT,)), id="log"),
        pytest.param(RepairResult(parsed={}, problems=(), log=LOG), ({}, (), LOG), id="result"),
    ],
)
def test_the_record_of_the_attempts_cannot_be_changed_and_is_built_by_name(record, positional):
    with pytest.raises(FrozenInstanceError):
        setattr(record, fields(record)[0].name, None)
    with pytest.raises(TypeError):
        type(record)(*positional)


def test_exactly_forty_problems_go_back_whole_with_no_line_about_more():
    forty = [Problem(code="V1", where=f"S{n}", message="x") for n in range(40)]
    _, result = run([{"n": 1}, {"n": 2}], check=lambda d: forty if d["n"] == 1 else ())

    sent = result.log.attempts[1].feedback_sent
    assert len(sent) == 40 and sent[39] == "[V1] S39: x"
