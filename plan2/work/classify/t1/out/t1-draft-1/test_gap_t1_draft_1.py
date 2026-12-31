"""Gaps in the draft types and the draft request that no other test pinned."""

from __future__ import annotations

import json
from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from analyst_iv_diagnose.draft import (
    SECTION_RULES,
    DraftReport,
    Dropped,
    Expect,
    build_request,
    parse_report,
)
from analyst_iv_diagnose.gates import statement
from analyst_iv_diagnose.repair import AnswerError
from tests.test_draft import CLOSED, NO_EXPECT, SENTENCE, answer
from tests.test_end_to_end import case_run

SENTENCE_OF_THE_ANSWER = parse_report(answer(), CLOSED).sentences[0]


@pytest.mark.parametrize(
    ("held", "field"),
    [
        pytest.param(SECTION_RULES["premise"], "kinds", id="SectionRule"),
        pytest.param(Expect(**NO_EXPECT), "metric", id="Expect"),
        pytest.param(SENTENCE_OF_THE_ANSWER, "text", id="Sentence"),
        pytest.param(
            DraftReport(sentences=(SENTENCE_OF_THE_ANSWER,)), "sentences", id="DraftReport"
        ),
        pytest.param(
            Dropped(sentence=SENTENCE_OF_THE_ANSWER, problems=()), "problems", id="Dropped"
        ),
        pytest.param(CLOSED, "metrics", id="ClosedSets"),
    ],
)
def test_what_was_parsed_and_checked_cannot_be_changed_in_place(held: Any, field: str) -> None:
    with pytest.raises(FrozenInstanceError):
        setattr(held, field, getattr(held, field))


def test_an_answer_without_the_expect_key_is_listed_as_a_violation_and_is_no_crash() -> None:
    item = {key: value for key, value in SENTENCE.items() if key != "expect"}

    with pytest.raises(AnswerError) as raised:
        parse_report(json.dumps({"sentences": [item]}), CLOSED)

    assert list(raised.value.violations) == ["S1: missing key 'expect'"]


def test_the_statement_block_is_a_heading_the_gate_lines_and_a_blank_line_before_the_ask() -> None:
    run = case_run()

    block = build_request(run.ledger, run.gates, run.closed).content[1]["text"]

    gate = "\n".join(statement(run.gates))
    assert block.startswith(f"What this diagnosis may say\n{gate}\n\n")
