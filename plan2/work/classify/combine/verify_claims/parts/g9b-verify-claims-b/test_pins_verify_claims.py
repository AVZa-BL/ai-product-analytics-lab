"""Behaviour of the words check (check 4) that the rest of the suite left unpinned: the contrast
edges of the D19 phrases, the edges of the direction rule (D6), the entries that give the agree and
disagree words of a premise sentence their verdict (D18), and the count line past the cap."""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose import verify_claims
from analyst_iv_diagnose.verify_claims import check_claims
from tests.rules_harness import fixture, typed
from tests.test_claims_b import OWN_ANDROID, SHARE_IOS
from tests.test_retention_words import CONTRAST, IN_WORDS, STEM, TOTAL
from tests.test_verify_claims import OWN_IOS, PARAGRAPH, put, refused, said

CONTRAST_CITE = next(c for c in CONTRAST["cites"] if c.startswith("contrast|"))
NO_RETENTION = [c for c in CONTRAST["cites"] if not c.startswith("retention|")]
BINOMIAL_ONLY = (
    "The change of -2.08 pp in D1 retention of installs has a Newcombe interval of -3.92 to "
    "-0.24 pp at the 95% level (binomial noise only)."
)
OTHER_METRIC_TEXT = 'premise|stat="other_metric_text"'


@pytest.mark.parametrize(
    ("row", "change", "start"),
    [
        pytest.param(
            CONTRAST,
            {
                "text": CONTRAST["text"].replace("before.", "before, which distinguishes the two."),
                "cites": NO_RETENTION,
            },
            IN_WORDS + STEM,
            id="a-stem-word-is-read-beside-a-contrast-cite-alone",
        ),
        pytest.param(
            TOTAL,
            {
                "fixture": "retention6w",
                "text": TOTAL["text"].replace("3 of 7", "5 of 10"),
                "cites": [*TOTAL["cites"], CONTRAST_CITE],
            },
            IN_WORDS,
            id="the-phrase-is-refused-beside-a-contrast",
        ),
        pytest.param(
            TOTAL,
            {
                "text": BINOMIAL_ONLY,
                "cites": [c for c in TOTAL["cites"] if "newcombe" not in c and "looks" not in c],
            },
            "D19 binomial noise only: it needs ",
            id="binomial-noise-only-opens-its-own-line",
        ),
    ],
)
def test_the_d19_phrases_are_refused_at_their_contrast_and_binomial_edges(
    row: dict[str, Any], change: dict[str, Any], start: str
) -> None:
    """The sentence of the row with these fields changed gets a D19 line that opens as `start`."""
    changed = {**row, **change}
    fx = fixture(changed["fixture"])
    found = check_claims(typed(changed), fx.ledger, fx.closed, fx.gates)

    assert refused([f"{p.code} {p.message}" for p in found], start)


@pytest.mark.parametrize(
    ("text", "cites", "edits", "is_refused"),
    [
        pytest.param("iOS was -8%up.", (OWN_IOS,), (), True, id="figure-touches-word-before"),
        pytest.param("iOS rose$8.", (OWN_IOS,), (), False, id="figure-touches-word-after"),
        pytest.param("iOS declined 0%.", (OWN_IOS,), ((OWN_IOS, "0.00", 0.0),), False, id="0-fall"),
        pytest.param(
            "iOS declined 12.07%.",
            (OWN_IOS, OWN_ANDROID),
            ((OWN_ANDROID, "12.07", 12.07),),
            False,
            id="figure-held-with-both-signs",
        ),
        pytest.param("iOS declined 99.99%.", (OWN_IOS,), (), False, id="figure-no-entry-holds"),
        pytest.param("iOS fell +0%.", (OWN_IOS,), (), True, id="plus-zero-is-no-fall"),
        pytest.param("iOS fell from 5.0% and 12.07%.", (OWN_IOS,), (), False, id="from-no-to"),
        pytest.param("iOS fell from 12.07% to 12.07%.", (OWN_IOS,), (), True, id="from-A-to-A"),
        pytest.param(
            "iOS rose; its share of the base total is 28.8%.",
            (OWN_IOS, SHARE_IOS),
            ((OWN_IOS, "0.50", 0.5),),
            False,
            id="change-of-half-a-point-is-a-rise",
        ),
    ],
)
def test_a_direction_word_is_read_at_the_edges_of_its_figure_order_and_change(
    text: str, cites: tuple[str, ...], edits: tuple[tuple[str, str, float], ...], is_refused: bool
) -> None:
    """D6 at a figure that touches the word, at zero, at a figure held with both signs or with
    none, at a lone `from`, at figures of equal size and at a small change entry."""
    ledger = fixture("case").ledger
    for location, entry_text, value in edits:
        ledger = put(ledger, location, entry_text, value)

    assert refused(said(text, cites, ledger=ledger), "D6 direction") is is_refused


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

    assert refused(found, "D18 agree or disagree words")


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
            ["D14 causal wording", "D8 noise word", "D6 and 1 more"],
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
