"""Behaviour of draft.py that the rest of the suite left unpinned: an answer with no `expect` key is
a listed violation and not a crash, and the request's statement block has a fixed layout."""

from __future__ import annotations

import json

import pytest

from analyst_iv_diagnose.draft import build_request, parse_report
from analyst_iv_diagnose.gates import statement
from analyst_iv_diagnose.repair import AnswerError
from tests.test_draft import CLOSED, SENTENCE
from tests.test_end_to_end import case_run


def test_an_answer_without_the_expect_key_is_a_violation_and_no_crash() -> None:
    item = {key: value for key, value in SENTENCE.items() if key != "expect"}

    with pytest.raises(AnswerError) as raised:
        parse_report(json.dumps({"sentences": [item]}), CLOSED)

    assert list(raised.value.violations) == ["S1: missing key 'expect'"]


def test_the_statement_block_is_a_heading_the_gate_lines_and_a_blank_line_before_the_ask() -> None:
    run = case_run()

    block = build_request(run.ledger, run.gates, run.closed).content[1]["text"]

    _heading, rest = block.split("\n", 1)
    assert rest.startswith("\n".join(statement(run.gates)) + "\n\n")
