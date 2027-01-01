"""Behaviour of the words check (check 4) that the rest of the suite left unpinned: the entries of
its word lists (agree words, direction nouns, change statistics, churn, mix effects, the interval
entries), which rule names a word, and the edges of the looks phrase, the absence forms and
`distinguishable from sampling noise`.
"""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.verify_claims import check_claims
from tests.rules_harness import fixture, typed
from tests.test_claims_b import DEFINITION, held, premise
from tests.test_event_frames import CAVEAT, WHERE, candidates, claims
from tests.test_retention_words import IN_WORDS, TOTAL, unmet
from tests.test_verify_claims import (
    CHANGE,
    FORM,
    LOOKS_K,
    METRIC,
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
SHARE = make(
    "split",
    metric=METRIC,
    win="W1",
    dim="platform",
    seg="platform=iOS",
    stat="share_of_change",
)


def lines(row: dict[str, Any], held_: Ledger | None = None, **change: Any) -> list[str]:
    """The lines of check 4 for the row's sentence with these fields changed, on the ledger of its
    fixture (or on `held_`, which keeps its ids)."""
    row = {**row, **change}
    fx = fixture(row["fixture"])
    found = check_claims(typed(row), fx.ledger if held_ is None else held_, fx.closed, fx.gates)
    return [f"{p.code} {p.message}" for p in found]


def test_a_problem_names_the_phrase_of_the_list_and_not_the_shorter_word_inside_it() -> None:
    found = said("The fall is a pure mix effect.", (OWN_IOS,))

    assert names(found, "pure mix") and not names(found, "pure")


@pytest.mark.parametrize("word", ["is correct", "matches"])
def test_every_agree_word_of_the_premise_is_met_by_an_agreement_that_says_yes(word: str) -> None:
    found = said(
        f"The brief {word} that daily active players fell.",
        (PARAGRAPH, premise("direction_agrees"), CHANGE),
        ledger=held(DEFINITION),
        section="premise",
        segment="all",
    )

    assert found == []


def test_rises_beside_no_figure_is_a_noun_and_no_direction() -> None:
    found = said("iOS rises: its share of the base total is 28.8%.", (OWN_IOS,))

    assert not refused(found, "D6 direction")


@pytest.mark.parametrize(
    "cite",
    [
        make("movement", metric=METRIC, win="W1", seg="all", stat="change"),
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
            (SHARE,),
            SHARE_OR_COINCIDENCE,
            "D9 share word",
        ),
        (
            "iOS coincides with -8.59 pp of the -7.99% change.",
            (SHARE,),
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


def test_distinguishable_needs_the_interval_level_entry_cited_beside_the_two_ends() -> None:
    cites = [cite for cite in TOTAL["cites"] if 'stat="interval_level"' not in cite]
    assert len(cites) == len(TOTAL["cites"]) - 1
    why = IN_WORDS + "the interval entries of the declared segment cited (interval_level not cited)"

    assert unmet(TOTAL, cites=cites, ok=False, why=why) is None


def test_a_looks_phrase_needs_the_m_entry_as_well_as_the_k_entry() -> None:
    assert refused(said("3 of 7 looks exceeded.", (LOOKS_K,), **RANGE), FORM)


def test_an_absence_form_reads_only_the_onset_day_count_of_the_candidates_it_cites() -> None:
    text = "No listed event is dated on 2026-11-23, the onset of iOS daily active players."
    cites = [candidates("n_on_onset_day"), candidates("n_in_L"), CAVEAT]  # the count in L is 2

    found = claims(text, cites, zero=0, **WHERE)

    assert not refused(found, "D13 absence form")


def test_an_interval_that_ends_at_0_as_printed_holds_0() -> None:
    high = next(c for c in TOTAL["cites"] if 'stat="newcombe_high"' in c)
    ended = put(fixture("case").ledger, high, "0.000000", 0.0)  # from -3.92 pp to 0.00 pp

    found = lines(TOTAL, ended)

    assert refused(found, IN_WORDS)


def test_a_withheld_low_end_beside_a_held_high_end_of_another_window_says_nothing() -> None:
    """A failed partial-window check withholds the retention entries of W1 and not those of W0."""
    case = fixture("retention6w")
    withheld = case.ledger.withhold(
        [
            entry.id
            for entry in case.ledger
            if family_of(entry.location) == "retention"
            and parse(entry.location).keys.get("win") == "W1"
        ]
    )
    cites = [  # the low end of W1 (withheld) and the high end of W0 (held)
        c.replace('win="W1"', 'win="W0"') if c.endswith('stat="newcombe_high"') else c
        for c in TOTAL["cites"]
    ]
    text = TOTAL["text"].replace("3 of 7", "5 of 10")

    found = lines(TOTAL, withheld, fixture="retention6w", text=text, cites=cites)

    assert not refused(found, IN_WORDS)


def test_a_negator_four_words_before_the_phrase_is_not_read() -> None:
    text = TOTAL["text"].replace("is distinguishable", "is never in the table distinguishable")

    found = lines(TOTAL, text=text)

    assert not refused(found, IN_WORDS)
