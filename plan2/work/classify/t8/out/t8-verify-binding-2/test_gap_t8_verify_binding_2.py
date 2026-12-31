"""Gaps of verify_binding.py that test_verify_binding.py leaves open: the zero of an enumeration,
the total's range, the kind that a prediction needs, the entries named by the effects line and the
shares of the declared segment. Same helpers and ledger as test_verify_binding.py."""

from __future__ import annotations

import pytest

from tests.test_verify_binding import (
    ANDROID,
    D1,
    IOS,
    VARIANTS,
    ledger,
    lines,
    put,
    rng,
    split,
)

# Two more ledgers of that file's: a platform whose own change is exactly 0.
VARIANTS["Android holds still"] = (put(split(ANDROID, "own_change_pct"), "0.00", 0.0, "percent"),)
VARIANTS["iOS holds still"] = (put(split(IOS, "own_change_pct"), "0.00", 0.0, "percent"),)


@pytest.mark.parametrize(
    ("text", "declared", "variant"),
    [
        ("iOS is the only platform that fell.", IOS, "Android holds still"),
        ("Android is the only platform that rose.", ANDROID, "iOS holds still"),
    ],
    ids=["fell", "rose"],
)
def test_a_platform_that_did_not_move_has_neither_fallen_nor_risen(
    text: str, declared: str, variant: str
) -> None:
    """The zero is on neither side: a segment at 0 does not break `the only one that fell|rose`."""
    cites = [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")]

    found = lines(text, cites, variant=variant, segment=declared)

    assert [line for line in found if line.startswith("D5 enumeration")] == []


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
