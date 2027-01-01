"""Two edges of the words check that test_verify_claims.py leaves open: which entries give a premise
sentence's agree and disagree words their verdict (D18), and the line that counts the rest."""

from __future__ import annotations

import pytest

from analyst_iv_diagnose import verify_claims
from tests.rules_harness import fixture
from tests.test_verify_claims import PARAGRAPH, put, said

OTHER_METRIC_TEXT = 'premise|stat="other_metric_text"'


def test_an_agree_word_leans_on_an_agreement_entry_not_on_a_quote_that_starts_with_yes() -> None:
    """The other metric's quote is text of the brief: `yes:` at its start is not a verdict."""
    ledger = put(fixture("case").ledger, OTHER_METRIC_TEXT, "yes: D1 retention also looks down")

    found = said(
        "The brief is right about D1 retention.",
        (PARAGRAPH, OTHER_METRIC_TEXT),
        section="premise",
        segment=None,
        ledger=ledger,
    )

    assert found == [
        "D18 agree or disagree words ('is right') need a cited agreement entry that says yes"
    ]


@pytest.mark.parametrize(
    ("text", "starts"),
    [
        pytest.param(
            "The page will cause it.",
            ["D14 causal wording", "D6 forecast"],
            id="as-many-lines-as-the-cap-have-no-count",
        ),
        pytest.param(
            "The page will cause a real rise.",
            ["D14 causal wording", "D8 noise word", "D6 and 1 more (not listed"],
            id="the-count-has-the-code-of-the-first-line-left-out",
        ),
    ],
)
def test_the_count_of_the_lines_left_out_stands_past_the_cap_under_the_code_of_the_first(
    monkeypatch: pytest.MonkeyPatch, text: str, starts: list[str]
) -> None:
    monkeypatch.setattr(verify_claims, "MAX_PROBLEM_LINES", 2)

    found = said(text)

    assert len(found) == len(starts)
    assert all(line.startswith(start) for line, start in zip(found, starts, strict=True))
