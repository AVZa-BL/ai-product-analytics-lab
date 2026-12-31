"""Gaps of the lists of the words check that no other test reaches: which word a problem names,
the agree words of D18, a noun that is read beside a figure only, the statistics that hold the
change of a segment, the second five time words and the fit words apart from the verdict words."""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.locations import make
from tests.test_claims_b import DEFINITION, held, premise
from tests.test_verify_claims import CHANGE, METRIC, OWN_IOS, PARAGRAPH, names, refused, said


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


@pytest.mark.parametrize(
    ("kind", "text"),
    [
        ("describes", "iOS fell 12.07% when the page came."),
        ("coincides", "iOS fell 12.07% once the page came on 2026-11-19."),
    ],
    ids=["no-date-in-a-describing-sentence", "a-date-in-a-kind-that-refuses-the-first-five"],
)
def test_a_time_word_of_the_second_five_is_refused_in_every_kind_and_in_no_other_way(
    kind: str, text: str
) -> None:
    found = said(text, kind=kind)

    lines = [line for line in found if line.startswith("D6 time word")]
    assert len(lines) == 1 and "is refused in every kind" in lines[0]


def test_a_verdict_word_is_no_fit_word() -> None:
    found = said("iOS fell 12.07%, which confirms the brief.", (OWN_IOS,))

    assert refused(found, "D14 verdict word") and not refused(found, "D15")
