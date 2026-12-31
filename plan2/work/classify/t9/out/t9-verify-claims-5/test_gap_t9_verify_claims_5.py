"""Gaps of the words check that the rest of the suite left open: which rule names a coincidence
word, the two hypothesis-only forms beside a lifecycle entry, `churn` beside `churned`, the plural
`mix effects`, and the interval entries that `distinguishable` needs.
"""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.locations import make
from tests.test_retention_words import IN_WORDS, TOTAL, unmet
from tests.test_verify_claims import refused, said

PLAYERS = "Active players in the window"
LIFECYCLE = {"metric": PLAYERS, "windows": "W1", "segment": "all", "base": "daypair"}
CHURNED = make("lifecycle", metric=PLAYERS, win="W1", seg="all", stat="churned")
ACTIVE_BEFORE = make("lifecycle", metric=PLAYERS, win="W1", seg="all", stat="active_before")
CHANGE_ALL = make("movement", metric="Daily active players", win="W1", seg="all", stat="change_pct")
SHARE = make(
    "split",
    metric="Daily active players",
    win="W1",
    dim="platform",
    seg="platform=iOS",
    stat="share_of_change",
)


@pytest.mark.parametrize("word", ["coincides with", "is one of", "precedes"])
def test_a_coincidence_word_outside_kind_accounts_is_a_frame_word_and_no_share_word(
    word: str,
) -> None:
    found = said(f"iOS {word} -8.59 pp of the -7.99% change.", (SHARE,))

    assert refused(found, "D13 frame word in kind describes")
    assert not refused(found, "D9")


@pytest.mark.parametrize("form", ["cohort quality", "the release hit everyone"])
def test_a_hypothesis_that_cites_a_lifecycle_entry_may_write_a_hypothesis_only_form(
    form: str,
) -> None:
    text = f"A change in {form} is one hypothesis for the 5,589 inactive players on 2026-11-29."
    fields = {"section": "reasons", "kind": "hypothesis", "cause_kind": "release_content"}

    found = said(text, (CHURNED, ACTIVE_BEFORE), **fields, **LIFECYCLE)

    assert found == []


def test_churn_as_well_as_churned_needs_the_late_arriving_data_check() -> None:
    text = "The churn of 5,589 of the 5,997 players active on 2026-11-22 is stated."

    found = said(text, (CHURNED, ACTIVE_BEFORE), **LIFECYCLE)

    assert refused(found, "D19 churn without the check")


def test_a_sentence_that_writes_mix_effects_is_read_as_if_it_quoted_one() -> None:
    found = said("The change of -7.99% shows purely mix effects.", (CHANGE_ALL,))

    assert refused(found, "D10 refused phrase")


def test_distinguishable_needs_the_interval_level_entry_cited_beside_the_two_ends() -> None:
    cites = [cite for cite in TOTAL["cites"] if 'stat="interval_level"' not in cite]
    assert len(cites) == len(TOTAL["cites"]) - 1
    why = IN_WORDS + "the interval entries of the declared segment cited (interval_level not cited)"

    assert unmet(TOTAL, cites=cites, ok=False, why=why) is None
