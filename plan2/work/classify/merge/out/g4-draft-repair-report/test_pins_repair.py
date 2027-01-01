"""Behaviour of repair.py that the rest of the suite left unpinned: exactly forty problems go back
to the model whole, with no line about more."""

from __future__ import annotations

from analyst_iv_diagnose.problems import Problem
from tests.test_repair import run


def test_exactly_forty_problems_go_back_whole_with_no_line_about_more() -> None:
    forty = [Problem(code="V1", where=f"S{n}", message="x") for n in range(40)]
    _, result = run([{"n": 1}, {"n": 2}], check=lambda d: forty if d["n"] == 1 else ())

    sent = result.log.attempts[1].feedback_sent
    assert len(sent) == 40 and sent[39] == "[V1] S39: x"
