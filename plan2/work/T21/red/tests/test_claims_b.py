"""The rules of the second part of the words check: verdict and fit words, direction, share words,
the lemma tables of the closed world and the words of premise agreement.

The forms of the lists are asserted by tests/test_each_form.py and the example sentences by
tests/data/rules/claims_b.json; this file holds what those do not: where a form is allowed (a fit
word by kind and section, a share word by kind and cites, a cause word by the text and the kind of
a cited event, by the class of the sentence's cause kind and by the short name of a check), what a
direction word is read against and in which order, and what the agree and disagree words need.
It reads the lemma table once more from tests/data/forms/claims_b.json, whose records of the
closed world carry the cause kind of their lemma. The sentences are typed by hand on the case's
ledger, through the helpers of tests/test_verify_claims.py, with a hand-made entry added where a
rule needs one (an event, a rate term, what a gate leaves unread).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from analyst_iv_diagnose.ledger import Fact, Ledger
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_claims import WORD_CLASSES
from tests.rules_harness import fixture
from tests.test_verify_claims import (
    CHANGE,
    METRIC,
    OWN_IOS,
    PARAGRAPH,
    put,
    refused,
    said,
)

ANDROID = "platform=Android"
FORMS = Path(__file__).parent / "data" / "forms" / "claims_b.json"


def split_of(segment: str, stat: str) -> str:
    return make("split", metric=METRIC, win="W1", dim="platform", seg=segment, stat=stat)


def movement(stat: str) -> str:
    return make("movement", metric=METRIC, win="W1", seg="all", stat=stat)


def premise(stat: str) -> str:
    return make("premise", stat=stat)


OWN_ANDROID = split_of(ANDROID, "own_change_pct")
SHARE_IOS = split_of("platform=iOS", "share_base")
CONTRIBUTION = split_of("platform=iOS", "contribution_pp")
SHARE_OF_CHANGE = split_of("platform=iOS", "share_of_change")


def fact(location: str, text: str, value: float | None = None) -> Fact:
    return Fact(
        label="", text=text, file="case.csv", location=location, trust="computed", value=value
    )


def held(*facts: Fact) -> Ledger:
    """The ledger of the case with these hand-made entries added."""
    return fixture("case").ledger.extended(list(facts))


def event(kind: str, text: str, scope: str = "all", ev: str = "ev9") -> Fact:
    return fact(
        make("event", ev=ev, stat="description"), f"{ev} | 2026-11-20 | {kind} | {scope} | {text}"
    )


RELEASE = event("release", "iOS 3.4: a new tutorial and an SDK update")
OFFERS = event("campaign", "Spring offers", ev="ev8")
IN_A_SEASON = event("release", "iOS 3.5: a new page", scope="season=holiday", ev="ev7")
CHANGE_OF_TRACKING = event("tracking_change", "Renamed events")
RATE_CHANGE = fact(split_of("platform=iOS", "rate_change_pp"), "-1.20 pp", -1.2)
DEFINITION = fact(
    make("retention", metric=METRIC, win="W1", age="D1", seg="all", stat="definition"),
    "D1 retention of installs: players active on the day after the install",
)
CHECK_DEFINITION = make("check", name="definition_or_tracking_change", stat="state")
CHECK_PARTIAL = make("check", name="partial_window", stat="state")
UNREAD = make("gate", ev="ev9", stat="unread")


def test_the_classes_of_this_part_hold_the_forms_of_their_lists_and_no_other() -> None:
    found = {
        name: (WORD_CLASSES[name].rules, len(WORD_CLASSES[name].forms))
        for name in (
            "verdict",
            "direction",
            "share_coincidence",
            "closed_world",
            "premise_agreement",
        )
    }

    assert found == {
        "verdict": (("D14", "D15"), 42),
        "direction": (("D6",), 21),
        "share_coincidence": (("D9", "D13"), 7),
        "closed_world": (("D12",), 95),
        "premise_agreement": (("D18",), 10),
    }


@pytest.mark.parametrize(
    ("form", "fields", "is_refused"),
    [
        ("is consistent with", {}, True),
        ("is consistent with", {"section": "coincides", "kind": "coincides"}, False),
        ("fits", {"section": "coincides", "kind": "coincides"}, True),
        ("matches", {"section": "premise"}, False),
        ("agrees with", {"section": "premise"}, False),
        ("matches", {}, True),
        ("agrees with", {}, True),
    ],
)
def test_a_fit_word_is_refused_unless_its_kind_or_section_allows_it(
    form: str, fields: dict[str, str], is_refused: bool
) -> None:
    text = f"iOS daily active players fell 12.07%, which {form} the brief."

    assert refused(said(text, **fields), "D15 fit word") is is_refused


@pytest.mark.parametrize(
    ("fields", "cites", "start"),
    [
        ({"kind": "accounts"}, (CONTRIBUTION, SHARE_OF_CHANGE, CHANGE), None),
        ({"kind": "accounts"}, (CHANGE,), "D9 share word without a split"),
        (
            {"kind": "hypothesis", "section": "reasons"},
            (CONTRIBUTION, CHANGE),
            "D9 share word in kind hypothesis",
        ),
    ],
)
def test_a_share_word_stands_only_in_kind_accounts_with_a_split_cited(
    fields: dict[str, str], cites: tuple[str, ...], start: str | None
) -> None:
    found = said("iOS accounts for -8.59 pp of the -7.99% change.", cites, **fields)

    assert (found == []) if start is None else refused(found, start)


# A direction word is read against the figure right after it, else the order of `from A to B`,
# else a cited rate term, else the change entry of the declared segment.
DIRECTION = [
    pytest.param("iOS fell -12.07%.", (OWN_IOS,), {}, False, id="a-signed-figure-agrees"),
    pytest.param("iOS rose -12.07%.", (OWN_IOS,), {}, True, id="a-signed-figure-disagrees"),
    pytest.param("iOS declined 12.07%.", (OWN_IOS,), {}, False, id="an-unread-word-agrees"),
    pytest.param("iOS increased 12.07%.", (OWN_IOS,), {}, True, id="an-unread-word-disagrees"),
    pytest.param("iOS rose 12.07%.", (OWN_IOS,), {}, False, id="a-word-of-check-2-is-left-to-it"),
    pytest.param(
        "Daily active players fell from 5,688.7 to 5,234.4.",
        (movement("base"), movement("current")),
        {"segment": "all"},
        False,
        id="from-high-to-low-is-a-fall",
    ),
    pytest.param(
        "Daily active players rose from 5,688.7 to 5,234.4.",
        (movement("base"), movement("current")),
        {"segment": "all"},
        True,
        id="from-high-to-low-is-no-rise",
    ),
    pytest.param(
        "Android fell from 5,688.7 to 5,234.4.",
        (movement("base"), movement("current"), OWN_ANDROID),
        {"segment": ANDROID},
        False,
        id="the-order-of-from-to-comes-before-the-segment",
    ),
    pytest.param(
        "iOS is the only platform that fell.",
        (OWN_IOS, OWN_ANDROID),
        {},
        False,
        id="an-enumeration-reads-the-named-segment",
    ),
    pytest.param(
        "Android is the only platform that fell.",
        (OWN_IOS, OWN_ANDROID),
        {"segment": ANDROID},
        True,
        id="an-enumeration-of-the-wrong-segment",
    ),
    pytest.param(
        "iOS fell; its share of the base total is 28.8%.",
        (OWN_IOS, SHARE_IOS),
        {},
        False,
        id="the-segments-change-is-cited",
    ),
    pytest.param(
        "iOS fell; its share of the base total is 28.8%.",
        (SHARE_IOS,),
        {},
        True,
        id="the-segments-change-is-not-cited",
    ),
    pytest.param(
        "iOS daily active players are 12.07% lower.",
        (OWN_IOS,),
        {},
        False,
        id="lower-beside-a-figure-agrees",
    ),
    pytest.param(
        "iOS daily active players are 12.07% higher.",
        (OWN_IOS,),
        {},
        True,
        id="higher-beside-a-figure-disagrees",
    ),
    pytest.param(
        "iOS fell -12.07%, which is not a rise.",
        (OWN_IOS,),
        {},
        False,
        id="a-noun-apart-from-the-figure-before-it-is-no-direction",
    ),
    pytest.param(
        "iOS fell; its share of the base total is 28.8%.",
        (RATE_CHANGE.location, SHARE_IOS),
        {"facts": [RATE_CHANGE]},
        False,
        id="the-rate-change-of-the-segment-is-its-change",
    ),
    pytest.param(
        "iOS rose; its share of the base total is 28.8%.",
        (RATE_CHANGE.location, SHARE_IOS),
        {"facts": [RATE_CHANGE]},
        True,
        id="the-rate-change-of-the-segment-is-read-against-the-word",
    ),
    pytest.param(
        "iOS has a higher share of the base total.",
        (OWN_IOS, SHARE_IOS),
        {},
        False,
        id="higher-elsewhere-is-no-direction",
    ),
    pytest.param(
        "Android fall: its share of the base total is 28.8%.",
        (OWN_ANDROID,),
        {"segment": ANDROID},
        False,
        id="fall-elsewhere-is-a-noun",
    ),
]


@pytest.mark.parametrize(("text", "cites", "fields", "is_refused"), DIRECTION)
def test_a_direction_word_is_read_against_the_figure_the_order_or_the_segment(
    text: str, cites: tuple[str, ...], fields: dict[str, str], is_refused: bool
) -> None:
    fields = dict(fields)
    extra = fields.pop("facts", [])

    found = said(text, cites, ledger=held(*extra), **fields)

    assert refused(found, "D6 direction") is is_refused


@pytest.mark.parametrize("word", ["rose", "fell"])
def test_a_direction_word_disagrees_with_a_change_of_zero(word: str) -> None:
    ledger = put(fixture("case").ledger, OWN_IOS, "0.00%", 0.0)

    found = said(
        f"iOS {word}; its share of the base total is 28.8%.", (OWN_IOS, SHARE_IOS), ledger=ledger
    )

    assert refused(found, "D6 direction")


@pytest.mark.parametrize(
    ("terms", "is_refused"),
    [
        ((0.0045, 0.0091), False),
        ((0.0045, -0.0091), True),
        ((), True),
    ],
    ids=["every-term-rose", "one-term-fell", "no-term-cited"],
)
def test_a_direction_word_of_the_reversal_form_is_read_against_every_cited_rate_term(
    terms: tuple[float, ...], is_refused: bool
) -> None:
    segments = ("platform=iOS", ANDROID)
    facts = [
        fact(split_of(seg, "rate_term_pp"), f"{value * 100:+.2f} pp", value)
        for seg, value in zip(segments, terms, strict=False)
    ]
    cites = (CHANGE, *(f.location for f in facts))

    found = said("The rate rose in iOS and in Android.", cites, ledger=held(*facts), segment="all")

    assert refused(found, "D6 direction") is is_refused


@pytest.mark.parametrize(
    ("text", "cites", "start"),
    [
        ("The release is dated 2026-11-20.", (RELEASE.location,), None),
        ("The tutorials are dated 2026-11-20.", (RELEASE.location,), None),
        ("The SDKs and the updates are dated 2026-11-20.", (RELEASE.location,), None),
        ("An offer is dated 2026-11-20.", (OFFERS.location,), None),
        ("The build shipped on 2026-11-20.", (RELEASE.location,), "D12 cause word ("),
        ("A holiday is dated 2026-11-20.", (IN_A_SEASON.location,), "D12 cause word ("),
        ("The tutorial is dated 2026-11-20.", (), "D12 cause word without an event ("),
        (
            "The tutorial is dated 2026-11-20.",
            (premise("cause_text"),),
            "D12 cause word without an event (",
        ),
    ],
    ids=[
        "a-word-of-the-kind",
        "another-form-of-a-lemma-of-the-text",
        "two-lemmas-of-the-text",
        "a-form-that-the-text-does-not-hold",
        "a-lemma-that-the-event-does-not-hold",
        "the-scope-of-the-event-is-not-its-text",
        "no-event-is-cited",
        "another-entry-that-holds-the-word",
    ],
)
def test_a_cause_word_is_allowed_when_a_cited_event_holds_a_form_of_its_lemma(
    text: str, cites: tuple[str, ...], start: str | None
) -> None:
    ledger = held(RELEASE, OFFERS, IN_A_SEASON)

    found = said(text, (OWN_IOS, *cites), ledger=ledger)

    assert (found == []) if start is None else refused(found, start)


def test_a_cause_word_is_read_in_the_kind_of_a_cited_event_with_its_underscore_a_space() -> None:
    found = said(
        "A tracking change is dated 2026-11-20.",
        (OWN_IOS, CHANGE_OF_TRACKING.location),
        ledger=held(CHANGE_OF_TRACKING),
    )

    assert found == []


@pytest.mark.parametrize(
    ("kind", "cause_kind", "word", "is_refused"),
    [
        ("hypothesis", "campaign", "promotion", False),
        ("acts", "release_content", "tutorial", False),
        ("hypothesis", "campaign", "release", True),
        ("describes", "campaign", "promotion", True),
        ("hypothesis", None, "promotion", True),
    ],
)
def test_a_cause_word_is_allowed_in_a_hypothesis_or_an_act_of_its_own_cause_kind(
    kind: str, cause_kind: str | None, word: str, is_refused: bool
) -> None:
    text = f"A {word} is one hypothesis for the iOS fall of -12.07%."

    found = said(text, section="reasons", kind=kind, cause_kind=cause_kind)

    assert refused(found, "D12 cause word") is is_refused


CLOSED = [
    record for record in json.loads(FORMS.read_text())["forms"] if record["class"] == "closed_world"
]
CAUSE_KINDS = tuple(dict.fromkeys(record["cause_kind"] for record in CLOSED))


@pytest.mark.parametrize("record", CLOSED, ids=lambda record: record["form"])
def test_a_form_belongs_to_the_class_of_its_lemma_and_to_no_other(record: dict[str, str]) -> None:
    own = record["cause_kind"]
    other = CAUSE_KINDS[(CAUSE_KINDS.index(own) + 1) % len(CAUSE_KINDS)]
    text = f"The {record['form']} is one hypothesis for the iOS fall of -12.07%."

    def refusal(cause_kind: str) -> bool:
        found = said(text, section="reasons", kind="hypothesis", cause_kind=cause_kind)
        return refused(found, "D12 cause word")

    assert (refusal(own), refusal(other)) == (False, True)


@pytest.mark.parametrize(
    ("cites", "unread", "start"),
    [
        ((CHECK_DEFINITION,), None, None),
        ((CHECK_PARTIAL,), None, "D12 cause word"),
        ((UNREAD,), "definition or tracking change, late-arriving data", None),
        ((UNREAD,), "nothing", "D12 cause word"),
    ],
    ids=["check-cited", "another-check-cited", "listed-as-unread", "nothing-unread"],
)
def test_the_short_name_of_a_check_is_allowed_when_the_check_is_cited_or_unread(
    cites: tuple[str, ...], unread: str | None, start: str | None
) -> None:
    ledger = held(*([fact(UNREAD, unread)] if unread else []))

    found = said("The check definition or tracking change could not be run.", cites, ledger=ledger)

    assert (found == []) if start is None else refused(found, start)


STATE = "no: the brief says 9%; the computed change is -7.99%"
AGREE = "The brief's 8% agrees with the computed -7.99% at its rounding."
DIFFER = "The brief's 8% differs from the computed -7.99%."


@pytest.mark.parametrize(
    ("text", "cites", "fields", "start"),
    [
        (
            "The brief is right that daily active players fell.",
            (PARAGRAPH, premise("direction_agrees"), CHANGE),
            {},
            None,
        ),
        (AGREE, (premise("size_agrees"), CHANGE, DEFINITION.location), {}, None),
        (
            AGREE,
            (premise("size_agrees"), CHANGE),
            {"size_agrees": STATE},
            "D18 agree word against no",
        ),
        (DIFFER, (premise("size_agrees"), CHANGE), {"size_agrees": STATE}, None),
        (
            AGREE,
            (PARAGRAPH, premise("other_metric_agrees"), CHANGE),
            {},
            "D18 agree or disagree words",
        ),
        (AGREE, (PARAGRAPH, CHANGE), {}, "D18 agree or disagree words"),
        (
            AGREE,
            (premise("size_agrees"), premise("cause_event"), CHANGE),
            {},
            "D18 agree or disagree words",
        ),
        (AGREE, (premise("size_agrees"), OWN_IOS), {}, "D18 agree or disagree words"),
        (
            AGREE,
            (premise("size_agrees"), CHANGE),
            {"section": "where"},
            "D18 agree or disagree words",
        ),
    ],
    ids=[
        "direction-agrees-is-yes",
        "the-retention-definition-is-allowed",
        "an-agree-word-against-no",
        "a-disagree-word-with-no",
        "a-state-that-is-not-yes-or-no",
        "no-agreement-entry",
        "the-cause-is-cited",
        "a-split-is-cited",
        "not-a-premise-sentence",
    ],
)
def test_an_agree_or_disagree_word_needs_the_state_of_a_cited_agreement_in_a_premise_sentence(
    text: str, cites: tuple[str, ...], fields: dict[str, Any], start: str | None
) -> None:
    ledger = held(DEFINITION)
    if "size_agrees" in fields:
        ledger = put(ledger, premise("size_agrees"), fields.pop("size_agrees"))

    found = said(text, cites, ledger=ledger, **{"section": "premise", "segment": "all"} | fields)

    assert (found == []) if start is None else refused(found, start)
