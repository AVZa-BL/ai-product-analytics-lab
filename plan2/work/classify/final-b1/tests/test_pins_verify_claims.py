"""Behaviour of the words check (check 4) that the rest of the suite left unpinned: the entries of
its word lists, which rule names a word, the edges of the direction rule (D6), of the D19 phrases
and of the looks phrase and the absence forms, the entries that give the agree words of a premise
(D18) their verdict, and the count line past the cap.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest

from analyst_iv_diagnose import verify_claims
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.verify_claims import check_claims
from tests.rules_harness import fixture, typed
from tests.test_claims_b import (
    DEFINITION,
    OWN_ANDROID,
    SHARE_IOS,
    SHARE_OF_CHANGE,
    held,
    movement,
    premise,
)
from tests.test_event_frames import CAVEAT, WHERE, candidates, claims
from tests.test_retention_words import CONTRAST, IN_WORDS, STEM, TOTAL
from tests.test_verify_claims import (
    CHANGE,
    FORM,
    LOOKS_K,
    OWN_IOS,
    PARAGRAPH,
    RANGE,
    names,
    put,
    refused,
    said,
)

PLAYERS = "Active players in the window"
LIFECYCLE = {"metric": PLAYERS, "windows": "W1", "segment": "all", "base": "daypair"}
CHURNED = make("lifecycle", metric=PLAYERS, win="W1", seg="all", stat="churned")
ACTIVE_BEFORE = make("lifecycle", metric=PLAYERS, win="W1", seg="all", stat="active_before")
CONTRAST_CITE = next(c for c in CONTRAST["cites"] if c.startswith("contrast|"))
NO_RETENTION = [c for c in CONTRAST["cites"] if not c.startswith("retention|")]
NO_INTERVAL_LEVEL = [c for c in TOTAL["cites"] if 'stat="interval_level"' not in c]
HIGH_END = next(c for c in TOTAL["cites"] if 'stat="newcombe_high"' in c)
LOW_END_OF_W1_HIGH_END_OF_W0 = [
    c.replace('win="W1"', 'win="W0"') if c.endswith('stat="newcombe_high"') else c
    for c in TOTAL["cites"]
]
ON_6W = {"fixture": "retention6w", "text": TOTAL["text"].replace("3 of 7", "5 of 10")}
BINOMIAL_ONLY = (
    "The change of -2.08 pp in D1 retention of installs has a Newcombe interval of -3.92 to "
    "-0.24 pp at the 95% level (binomial noise only)."
)
OTHER_METRIC_TEXT = 'premise|stat="other_metric_text"'


def lines(row: dict[str, Any], ledger: Ledger | None = None, **change: Any) -> list[str]:
    """The lines of check 4 for the row's sentence with these fields changed, on the ledger of its
    fixture (or on `ledger`, which keeps its ids)."""
    row = {**row, **change}
    fx = fixture(row["fixture"])
    found = check_claims(typed(row), fx.ledger if ledger is None else ledger, fx.closed, fx.gates)
    return [f"{p.code} {p.message}" for p in found]


def retention_of_w1_withheld() -> Ledger:
    """A failed partial-window check withholds the retention entries of W1 and not those of W0."""
    case = fixture("retention6w")
    return case.ledger.withhold(
        [
            entry.id
            for entry in case.ledger
            if family_of(entry.location) == "retention"
            and parse(entry.location).keys.get("win") == "W1"
        ]
    )


def test_a_problem_names_the_phrase_of_the_list_and_not_the_shorter_word_inside_it() -> None:
    found = said("The fall is a pure mix effect.", (OWN_IOS,))

    assert names(found, "pure mix") and not names(found, "pure")


@pytest.mark.parametrize("word", ["is correct", "matches"], ids=["is-correct", "matches"])
def test_every_agree_word_of_the_premise_is_met_by_an_agreement_that_says_yes(word: str) -> None:
    found = said(
        f"The brief {word} that daily active players fell.",
        (PARAGRAPH, premise("direction_agrees"), CHANGE),
        ledger=held(DEFINITION),
        section="premise",
        segment="all",
    )

    assert found == []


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
        pytest.param(
            "iOS rises: its share of the base total is 28.8%.",
            (OWN_IOS,),
            (),
            False,
            id="rises-beside-no-figure-is-a-noun-and-no-direction",
        ),
    ],
)
def test_a_direction_word_is_read_at_the_edges_of_its_figure_order_and_change(
    text: str, cites: tuple[str, ...], edits: tuple[tuple[str, str, float], ...], is_refused: bool
) -> None:
    ledger = fixture("case").ledger
    for location, entry_text, value in edits:
        ledger = put(ledger, location, entry_text, value)

    assert refused(said(text, cites, ledger=ledger), "D6 direction") is is_refused


@pytest.mark.parametrize(
    "cite",
    [
        movement("change"),
        make(
            "movement",
            metric="D1 retention of installs",
            win="W1",
            seg="all",
            age="1",
            stat="change_pp",
        ),
    ],
    ids=["change", "change_pp"],
)
def test_the_change_and_the_change_in_pp_of_the_segment_are_what_a_direction_word_is_read_against(
    cite: str,
) -> None:
    found = said("The players fell.", (cite,), segment="all")

    assert found == []


TIME_WORD = ("D6 time word",)
VERDICT_OR_FIT = ("D14 verdict word", "D15")
SHARE_OR_COINCIDENCE = ("D9 share word", "D13 frame word")


@pytest.mark.parametrize(
    ("text", "cites", "rules", "rule"),
    [
        ("iOS fell 12.07% when the page came.", (OWN_IOS,), TIME_WORD, "D6 time word"),
        (
            "iOS fell 12.07%, which confirms the brief.",
            (OWN_IOS,),
            VERDICT_OR_FIT,
            "D14 verdict word",
        ),
        (
            "iOS accounts for -8.59 pp of the -7.99% change.",
            (SHARE_OF_CHANGE,),
            SHARE_OR_COINCIDENCE,
            "D9 share word",
        ),
        (
            "iOS coincides with -8.59 pp of the -7.99% change.",
            (SHARE_OF_CHANGE,),
            SHARE_OR_COINCIDENCE,
            "D13 frame word",
        ),
    ],
    ids=["a-time-word", "a-verdict-word", "a-share-word", "a-coincidence-word"],
)
def test_a_word_of_a_split_list_is_refused_once_and_under_its_own_rule(
    text: str, cites: tuple[str, ...], rules: tuple[str, ...], rule: str
) -> None:
    found = said(text, cites)

    own = [line for line in found if line.startswith(rules)]
    assert len(own) == 1 and own[0].startswith(rule)
    # only a coincidence word is told that the frames of D13 may hold it
    assert ("outside the frames of D13" in own[0]) is (rule == "D13 frame word")


def test_a_hypothesis_that_cites_a_lifecycle_entry_may_write_a_hypothesis_only_form() -> None:
    text = (
        "A change in cohort quality is one hypothesis for the 5,589 inactive players on 2026-11-29."
    )
    fields = {"section": "reasons", "kind": "hypothesis", "cause_kind": "release_content"}

    found = said(text, (CHURNED, ACTIVE_BEFORE), **fields, **LIFECYCLE)

    assert found == []


def test_churn_as_well_as_churned_needs_the_late_arriving_data_check() -> None:
    text = "The churn of 5,589 of the 5,997 players active on 2026-11-22 is stated."

    found = said(text, (CHURNED, ACTIVE_BEFORE), **LIFECYCLE)

    assert refused(found, "D19 churn without the check")


def test_a_sentence_that_writes_mix_effects_is_read_as_if_it_quoted_one() -> None:
    found = said("The change of -7.99% shows purely mix effects.", (CHANGE,))

    assert refused(found, "D10 refused phrase")


@pytest.mark.parametrize(
    ("row", "change", "ledger", "start", "is_refused"),
    [
        pytest.param(
            CONTRAST,
            {
                "text": CONTRAST["text"].replace("before.", "before, which distinguishes the two."),
                "cites": NO_RETENTION,
            },
            None,
            IN_WORDS + STEM,
            True,
            id="a-stem-word-is-read-beside-a-contrast-cite-alone",
        ),
        pytest.param(
            TOTAL,
            {**ON_6W, "cites": [*TOTAL["cites"], CONTRAST_CITE]},
            None,
            IN_WORDS,
            True,
            id="the-phrase-is-refused-beside-a-contrast",
        ),
        pytest.param(
            TOTAL,
            {
                "text": BINOMIAL_ONLY,
                "cites": [c for c in TOTAL["cites"] if "newcombe" not in c and "looks" not in c],
            },
            None,
            "D19 binomial noise only: it needs ",
            True,
            id="binomial-noise-only-opens-its-own-line",
        ),
        pytest.param(
            TOTAL,
            {"cites": NO_INTERVAL_LEVEL},
            None,
            IN_WORDS
            + "the interval entries of the declared segment cited (interval_level not cited)",
            True,
            id="distinguishable-needs-the-interval-level-entry",
        ),
        pytest.param(
            TOTAL,
            {},
            lambda: put(fixture("case").ledger, HIGH_END, "0.000000", 0.0),  # -3.92 to 0.00 pp
            IN_WORDS,
            True,
            id="an-interval-that-ends-at-0-as-printed-holds-0",
        ),
        pytest.param(
            TOTAL,
            {**ON_6W, "cites": LOW_END_OF_W1_HIGH_END_OF_W0},
            retention_of_w1_withheld,
            IN_WORDS,
            False,
            id="a-withheld-low-end-beside-a-held-high-end-of-another-window-says-nothing",
        ),
        pytest.param(
            TOTAL,
            {
                "text": TOTAL["text"].replace(
                    "is distinguishable", "is never in the table distinguishable"
                )
            },
            None,
            IN_WORDS,
            False,
            id="a-negator-four-words-before-the-phrase-is-not-read",
        ),
    ],
)
def test_the_d19_phrases_are_read_at_their_contrast_interval_and_negator_edges(
    row: dict[str, Any],
    change: dict[str, Any],
    ledger: Callable[[], Ledger] | None,
    start: str,
    is_refused: bool,
) -> None:
    """The row's sentence with `change` applied, on its fixture's ledger or on `ledger()`."""
    found = lines(row, None if ledger is None else ledger(), **change)

    assert refused(found, start) is is_refused


def test_a_looks_phrase_needs_the_m_entry_as_well_as_the_k_entry() -> None:
    assert refused(said("3 of 7 looks exceeded.", (LOOKS_K,), **RANGE), FORM)


def test_an_absence_form_reads_only_the_onset_day_count_of_the_candidates_it_cites() -> None:
    text = "No listed event is dated on 2026-11-23, the onset of iOS daily active players."
    cites = [candidates("n_on_onset_day"), candidates("n_in_L"), CAVEAT]  # the count in L is 2

    found = claims(text, cites, zero=0, **WHERE)

    assert not refused(found, "D13 absence form")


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
