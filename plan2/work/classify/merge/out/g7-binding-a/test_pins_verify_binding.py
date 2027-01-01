"""Behaviour of check 3 (verify_binding.py) that the rest of the suite left unpinned: the small
words of an apposition, an event named in another case, what an enumeration reads, the entries of
D9, D10 and D11, and the reversal form of D10. Built on the helpers of test_verify_binding.py."""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose.locations import make
from tests.recipes import LEDGER, LedgerRecipe, Put
from tests.test_retention_words import met, unmet
from tests.test_verify_binding import (
    ANDROID,
    D1,
    EVENT5,
    IOS,
    MOVE,
    NEW_FROM_DEFINITION,
    VARIANTS,
    M,
    ledger,
    lines,
    put,
    rng,
    split,
)

EVENT_SENTENCE = {"section": "coincides", "kind": "coincides", "metric": None, "event": "ev5"}
OWN_CHANGES = [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")]

# Ledgers of test_verify_binding.py's with one entry more: a retention split at an age under the
# headline's metric, with a group beyond the top segments; a platform whose own change is exactly
# 0; and a second share of one segment (the columns `platform` and `platform=Android` can write
# one segment string, and the share of `platform` is withheld).
VARIANTS["a retention split at an age beyond the top segments"] = (
    put(split("platform=(other)", "rate_change_pp", metric=M, age="1"), "1.00", 1.0, "pp"),
)
VARIANTS["Android holds still"] = (put(split(ANDROID, "own_change_pct"), "0.00", 0.0, "percent"),)
VARIANTS["iOS holds still"] = (put(split(IOS, "own_change_pct"), "0.00", 0.0, "percent"),)
VARIANTS["Android has a second share"] = (
    put(split(ANDROID, "share_of_change", dim="platform=Android"), "5.0", 5.0, "percent"),
)


@pytest.mark.parametrize(
    "apposition", ["the new tutorial", "a tutorial on SDK update"], ids=["the", "on"]
)
def test_an_apposition_may_use_the_small_words_that_join_the_events_own(apposition: str) -> None:
    """`the` and `on` are small words: iOS 3.4's description holds neither."""
    found = lines(f"iOS 3.4, {apposition}, is dated 2026-11-19.", [EVENT5], **EVENT_SENTENCE)

    assert found == []


@pytest.mark.parametrize(
    "text",
    ["us thanksgiving is dated 2026-11-26.", "EV6 is dated 2026-11-26."],
    ids=["the name", "the id"],
)
def test_an_event_is_named_in_any_case(text: str) -> None:
    found = lines(text, [EVENT5], **EVENT_SENTENCE)

    said = [line for line in found if line.startswith("D5 text names an event")]
    assert len(said) == 1
    assert "ev6" in said[0]


@pytest.mark.parametrize(
    ("text", "cites", "fields", "phrase", "tail"),
    [
        (
            "The change is -7.99%.",
            [MOVE],
            {"metric": None, "segment": "all"},
            "D5 metric differs",
            "declares none",
        ),
        (
            "iOS 3.4 is dated 2026-11-19.",
            [EVENT5, make("parameters", name="n_min", stat="value")],
            EVENT_SENTENCE,
            "D5 family not allowed",
            "other than its L",
        ),
    ],
    ids=["a field that is none", "the one entry a section cites"],
)
def test_a_problem_line_tells_the_model_what_it_declared_and_what_is_allowed(
    text: str, cites: list[str], fields: dict[str, Any], phrase: str, tail: str
) -> None:
    found = lines(text, cites, **fields)

    said = [line for line in found if line.startswith(phrase)]
    assert len(said) == 1
    assert tail in said[0]


@pytest.mark.parametrize(
    ("text", "segment", "variant", "cites"),
    [
        (
            "iOS is the only platform that fell.",
            IOS,
            "a retention split at an age beyond the top segments",
            OWN_CHANGES,
        ),
        (
            "iOS is the only platform that fell.",
            IOS,
            "rich",
            [*OWN_CHANGES, split(IOS, "contribution_pp")],
        ),
        ("iOS is the only platform that fell.", IOS, "Android holds still", OWN_CHANGES),
        ("Android is the only platform that rose.", ANDROID, "iOS holds still", OWN_CHANGES),
    ],
    ids=[
        "no split at an age is read",
        "only the own change of a segment is read",
        "a segment at zero has not fallen",
        "a segment at zero has not risen",
    ],
)
def test_an_enumeration_that_is_true_is_not_refused(
    text: str, segment: str, variant: str, cites: list[str]
) -> None:
    found = lines(text, cites, variant=variant, segment=segment)

    assert [line for line in found if line.startswith("D5 enumeration")] == []


@pytest.mark.parametrize(
    ("verb", "variant"), [("rose", "rich"), ("fell", "no platform rose")], ids=["rose", "fell"]
)
def test_the_enumeration_sign_line_says_the_verb_the_sentence_wrote(
    verb: str, variant: str
) -> None:
    """iOS fell, so it is not the only one that rose; in the other ledger Android fell too."""
    found = lines(
        f"iOS is the only platform that {verb}.",
        OWN_CHANGES,
        variant=variant,
        segment=IOS,
    )

    said = [line for line in found if line.startswith("D5 enumeration sign")]
    assert len(said) == 1
    assert f"not the only one that {verb}" in said[0]


def test_a_sentence_that_quotes_a_rate_effect_cites_the_mix_effect_too() -> None:
    found = lines(
        "By platform, D1 retention of installs has a marginal rate effect of +0.91 pp.",
        [split("all", "rate_effect_pp", metric=D1, age="1"), NEW_FROM_DEFINITION],
        metric=D1,
        segment="all",
        age=1,
    )

    assert len([line for line in found if line.startswith("D10 both effects")]) == 1


@pytest.mark.parametrize(
    "cited", [[], [split("all", "mix_effect_pp", metric=D1, age="1")]], ids=["none", "one"]
)
def test_the_effects_line_names_the_entries_the_sentence_cites(cited: list[str]) -> None:
    """The line that asks for both effects ends with the ids of the effects cited, or `none`."""
    ids = {entry.location: entry.id for entry in ledger("rich")}

    found = lines("A mix effect of -2.99 pp.", cited, metric=D1, segment="all", age=1)

    (said,) = [line for line in found if line.startswith("D10 both effects")]
    assert said.endswith(f"it cites {', '.join(ids[c] for c in cited) or 'none'}")


def test_the_two_shares_of_a_sentence_are_those_of_its_declared_segment() -> None:
    """`shifted toward` cites the share_base and share_current of the declared segment: the two of
    another segment are not them."""
    cites = [split(ANDROID, "share_base"), split(ANDROID, "share_current")]

    found = lines("The audience shifted toward iOS.", cites, segment=IOS)

    assert [line for line in found if line.startswith("D10 shares")] != []


def test_the_share_that_the_words_are_read_against_is_the_first_that_is_not_withheld() -> None:
    withheld = split(ANDROID, "share_of_change")
    second = split(ANDROID, "share_of_change", dim="platform=Android")

    found = lines(
        "Android offsets part of the fall.",
        [withheld, second],
        variant="Android has a second share",
        kind="accounts",
        segment=ANDROID,
    )

    assert [line for line in found if line.startswith("D9 share sign")] != []


def test_a_sentence_about_the_total_is_asked_for_no_range_of_a_segment() -> None:
    """D11 is for a segment: a sentence that declares `all` gets no `no range entry` line."""
    found = lines(
        "The change of -12.07% is larger than all 12 earlier changes.",
        [rng(IOS, "current")],
        section="range",
        segment="all",
    )

    assert [line for line in found if line.startswith("D11")] == []


def test_only_a_hypothesis_is_asked_for_the_entries_its_prediction_reads() -> None:
    """`predicts` in a sentence of another kind is D15's to refuse; D5 asks nothing of it."""
    found = lines(
        "x",
        [split(IOS, "own_change_pct")],
        kind="describes",
        segment=IOS,
        predicts="segment_holds_movement",
    )

    assert [line for line in found if line.startswith("D5 prediction not read")] == []


REVERSAL = met("D10-reversal")


def cite(stat: str, seg: str = "all") -> str:
    """The cite of the reversal sentence that is this statistic (of this segment)."""
    return next(c for c in REVERSAL["cites"] if f'stat="{stat}"' in c and f'seg="{seg}"' in c)


def without(*gone: str) -> list[str]:
    return [c for c in REVERSAL["cites"] if c not in gone]


@pytest.mark.parametrize(
    "cites",
    [
        without(cite("change_pp")),
        [c.replace('stat="change_pp"', 'stat="current"') for c in REVERSAL["cites"]],
        without(cite("reversal")),
        without(cite("reversal"), cite("rate_effect_pp")),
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
        cites=[
            *without(cite("mix_effect_pp"), cite("rate_effect_pp")),
            *effects.values(),
        ],
        ok=False,
        why="D10 reversal form",
    )

    assert found is None
