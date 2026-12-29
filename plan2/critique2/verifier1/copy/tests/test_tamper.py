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
