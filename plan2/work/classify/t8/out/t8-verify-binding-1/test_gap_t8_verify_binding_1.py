"""Gaps of check 3 (verify_binding) that the neighbouring tests leave open: the small words of an
apposition, an event named in another case, the effects of a split, the entries an enumeration
reads, and the words of a problem line that the model is sent back.

Built on the helpers of tests/test_verify_binding.py.
"""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose.locations import make
from tests.test_verify_binding import (
    ANDROID,
    D1,
    EVENT5,
    IOS,
    MOVE,
    NEW_FROM_DEFINITION,
    VARIANTS,
    M,
    lines,
    put,
    split,
)

EVENT_SENTENCE = {"section": "coincides", "kind": "coincides", "metric": None, "event": "ev5"}


@pytest.mark.parametrize("apposition", ["the new tutorial", "a tutorial on SDK update"])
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
    assert said == [
        "D5 text names an event that is not the declared one: ev6; the sentence declares ev5"
    ]


def test_a_sentence_that_quotes_a_rate_effect_cites_the_mix_effect_too() -> None:
    found = lines(
        "By platform, D1 retention of installs has a marginal rate effect of +0.91 pp.",
        [split("all", "rate_effect_pp", metric=D1, age="1"), NEW_FROM_DEFINITION],
        metric=D1,
        segment="all",
        age=1,
    )

    assert [line for line in found if line.startswith("D10 both effects")] != []


# A retention split at an age that has the headline's metric (the retention is named as the
# headline is) and a group beyond the top segments: the headline's enumeration does not read it.
VARIANTS["a retention split beyond the top segments under the headline's metric"] = (
    put(split("platform=(other)", "rate_change_pp", metric=M, age="1"), "1.00", 1.0, "pp"),
)


def test_an_enumeration_reads_the_split_of_the_headline_and_no_split_at_an_age() -> None:
    found = lines(
        "iOS is the only platform that fell.",
        [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")],
        variant="a retention split beyond the top segments under the headline's metric",
        segment=IOS,
    )

    assert found == []


def test_an_enumeration_reads_only_the_own_change_of_each_segment() -> None:
    """The contribution of iOS (a fall, in points) is no second segment that fell."""
    found = lines(
        "iOS is the only platform that fell.",
        [
            split(IOS, "own_change_pct"),
            split(ANDROID, "own_change_pct"),
            split(IOS, "contribution_pp"),
        ],
        segment=IOS,
    )

    assert found == []


@pytest.mark.parametrize(
    ("verb", "variant"), [("rose", "rich"), ("fell", "no platform rose")], ids=["rose", "fell"]
)
def test_the_enumeration_sign_line_says_the_verb_the_sentence_wrote(
    verb: str, variant: str
) -> None:
    """iOS fell, so it is not the only one that rose; in the other ledger Android fell too."""
    found = lines(
        f"iOS is the only platform that {verb}.",
        [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")],
        variant=variant,
        segment=IOS,
    )

    said = [line for line in found if line.startswith("D5 enumeration sign")]
    assert [line.partition(": ")[2].partition(":")[0] for line in said] == [
        f"{IOS} is not the only one that {verb}"
    ]


@pytest.mark.parametrize(
    ("text", "cites", "fields", "phrase", "tail"),
    [
        (
            "The change is -7.99%.",
            [MOVE],
            {"metric": None, "segment": "all"},
            "D5 metric differs",
            "the sentence declares none",
        ),
        (
            "iOS 3.4 is dated 2026-11-19.",
            [EVENT5, make("parameters", name="n_min", stat="value")],
            EVENT_SENTENCE,
            "D5 family not allowed",
            "is a parameters entry other than its L, the only one that coincides cites",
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
