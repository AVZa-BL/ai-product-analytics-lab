"""The reversal form of D10, the definition entry of D19 and the window of an event frame (check 3).

Each case takes a sentence of the rules that is met, changes one thing, and asserts the phrase that
starts the problem line, which is what a row of the rules asserts.
"""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.locations import make
from tests.recipes import LEDGER, LedgerRecipe, Put
from tests.rules_harness import run
from tests.test_event_frames import FILTER, LAG, binding, filter_frame, refused
from tests.test_retention_words import met, unmet

D1 = "D1 retention of installs"
REVERSAL = met("D10-reversal")


def cited(stat: str, seg: str = "all") -> str:
    """The cite of the reversal sentence that is this statistic (of this segment)."""
    return next(c for c in REVERSAL["cites"] if f'stat="{stat}"' in c and f'seg="{seg}"' in c)


CHANGE = cited("change_pp")
MIX = cited("mix_effect_pp")
RATE = cited("rate_effect_pp")
FLAG = cited("reversal")
TERMS = [cited("rate_term_pp", "platform=iOS"), cited("rate_term_pp", "platform=Android")]


def without(*gone: str) -> list[str]:
    return [c for c in REVERSAL["cites"] if c not in gone]


@pytest.mark.parametrize(
    "cites",
    [
        without(CHANGE),
        [c.replace('stat="change_pp"', 'stat="current"') for c in REVERSAL["cites"]],
        without(FLAG),
        without(FLAG, RATE),
    ],
    ids=[
        "no overall change",
        "another statistic of the movement",
        "no reversal entry",
        "no reversal entry and one effect",
    ],
)
def test_the_reversal_form_needs_the_change_the_reversal_entry_and_both_effects(
    cites: list[str],
) -> None:
    assert unmet(REVERSAL, cites=cites, ok=False, why="D10 reversal form") is None


def test_the_effects_of_the_reversal_form_are_those_of_the_split_of_its_reversal_entry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    effects = {
        stat: make("split", metric=D1, win="W1", dim="country", seg="all", age="1", stat=stat)
        for stat in ("mix_effect_pp", "rate_effect_pp")
    }
    puts = tuple(Put(location=at, text="0.010000", value=0.01) for at in effects.values())
    monkeypatch.setitem(LEDGER, "country_effects", LedgerRecipe(put=puts))

    # the effects of the country split beside the reversal entry of the platform split
    found = unmet(
        REVERSAL,
        fixture="country_effects",
        cites=[*without(MIX, RATE), *effects.values()],
        ok=False,
        why="D10 reversal form",
    )

    assert found is None


@pytest.mark.parametrize("verb", ["rose", "fell"])
def test_a_rate_term_of_zero_is_no_contradiction_of_the_direction_word_of_the_reversal_form(
    verb: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    zeros = tuple(Put(location=at, text="0.000000", value=0.0) for at in TERMS)
    monkeypatch.setitem(LEDGER, "terms_of_zero", LedgerRecipe(put=zeros))
    text = REVERSAL["text"].replace("the rate rose in both", f"the rate {verb} in both")
    row = {**REVERSAL, "fixture": "terms_of_zero", "text": text}

    # D6 reads a zero against both words; the reversal form of D10 refuses only a term that is
    # of the other sign
    found = [f"{problem.code} {problem.message}" for problem in run(row)]

    assert [line for line in found if line.startswith("D10 reversal form")] == []


def test_a_retention_sentence_cites_the_definition_entry_and_no_other_of_the_retention() -> None:
    row = met("D19-binding")
    cohort = make("retention", metric=D1, win="W1", seg="all", age="1", stat="cohort_size_current")
    cites = [c for c in row["cites"] if 'stat="definition"' not in c] + [cohort]

    found = unmet(row, cites=cites, ok=False, why="D19 the definition entry is not cited")

    assert found is None


@pytest.mark.parametrize(
    ("text", "cites", "what"),
    [
        ("iOS 3.4 precedes the onset of iOS by 4 days.", LAG, "the lag"),
        (f"iOS 3.4 {filter_frame()}.", FILTER, "the events within L days before the onset"),
    ],
    ids=["the lag of a relation", "the counts of the candidates"],
)
def test_a_frame_reads_the_entries_of_the_window_that_its_sentence_declares(
    text: str, cites: list[str], what: str
) -> None:
    # the relations and the candidates are written for W1 only, so a sentence of W0 reads none
    found = binding(text, cites, windows="W0")

    assert refused(found, f"D13 frame slot: {what} has no entry")
