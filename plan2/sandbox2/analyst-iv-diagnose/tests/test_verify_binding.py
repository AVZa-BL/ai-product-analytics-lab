"""D5, D9 and D11: a sentence's typed fields, its words and the entries it cites agree.

The rows of the contract that the case can type are in tests/data/rules/binding.json and are run
by test_rules.py. Here are the rules that need entries the case does not hold (a segment's range,
an event, an age, the installs, a share of another sign), which are put into its ledger, and the
rules that the rows do not reach: windows `none`, the sign of a share, the entries a prediction
reads. A sentence is built by hand, and each case says one thing and asserts the phrase that
starts the problem line, which is what a row of the rules asserts.
"""

from __future__ import annotations

import dataclasses
import functools
from typing import Any

import pytest

from analyst_iv_diagnose.draft import MAX_PROBLEM_LINES, DraftReport, Sentence
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_binding import check_binding
from tests.recipes import LedgerRecipe, Put, apply
from tests.rules_harness import fixture

M = "Daily active players"
D1 = "D1 retention of installs"
EV5 = "ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update"
EV6 = "ev6 | 2026-11-26 | holiday | country=US | US Thanksgiving: the Thanksgiving holiday"
IOS = "platform=iOS"
ANDROID = "platform=Android"
US = "country=US"


def split(seg: str, stat: str, *, dim: str = "platform", metric: str = M, **keys: str) -> str:
    return make("split", metric=metric, win="W1", dim=dim, seg=seg, stat=stat, **keys)


def rng(seg: str, stat: str, win: str = "W1") -> str:
    return make("range", metric=M, win=win, seg=seg, stat=stat)


def installs(seg: str) -> str:
    return make("installs", win="W1", dim="platform", seg=seg, stat="change_pct")


def retention(stat: str, seg: str = "all") -> str:
    return make("retention", metric=D1, win="W1", age="1", seg=seg, stat=stat)


MOVE = make("movement", metric=M, win="W1", seg="all", stat="change_pct")
LOOKS = make("looks", stat="m")
EVENT5 = make("event", ev="ev5", stat="description")
EVENT6 = make("event", ev="ev6", stat="description")
RELATION = make("relation", metric=M, win="W1", seg=IOS, ev="ev5", stat="lag_start")
NEW_FROM_DEFINITION = retention("definition")


def put(location: str, text: str, value: float | None = None, unit: Any = None) -> Put:
    return Put(location=location, text=text, value=value, unit=unit)


# What the case does not hold and these rules read: two events, the segment's own range, the
# installs, and a retention metric with its age.
EXTRA = (
    put(EVENT5, EV5),
    put(EVENT6, EV6),
    put(make("event", ev="ev6", stat="start"), "2026-11-26"),
    put(RELATION, "4", 4.0),
    put(NEW_FROM_DEFINITION, "installs of the day, retained the next day"),
    put(retention("newcombe_low", IOS), "0.60", 0.6, "pp"),
    put(retention("newcombe_high", IOS), "5.23", 5.23, "pp"),
    put(
        make("lifecycle", metric=M, win="W1", seg=IOS, stat="new_change_pct"),
        "-8.1",
        -8.1,
        "percent",
    ),
    put(split(IOS, "rate_change_pp", metric=D1, age="1"), "1.51", 1.51, "pp"),
    put(installs(IOS), "-49.40", -49.4, "percent"),
    put(rng(IOS, "current"), "-12.07", -12.07, "percent"),
    put(rng(IOS, "n"), "12", 12.0),
    put(rng(IOS, "median"), "0.58", 0.58, "percent"),
    put(rng(IOS, "p_min"), "0.0769", 0.0769),
)
# The same ledger with one entry changed, for a rule that reads its sign or its size.
VARIANTS = {
    "rich": (),
    "iOS falls less than it holds": (put(split(IOS, "share_of_change"), "-5.0", -5.0, "percent"),),
    "iOS holds more than it moved": (put(split(IOS, "share_base"), "120.0", 120.0, "percent"),),
    "iOS holds as much as it moved": (put(split(IOS, "share_base"), "107.5", 107.5, "percent"),),
    "iOS holds nothing": (put(split(IOS, "share_of_change"), "0.0", 0.0, "percent"),),
    "no platform rose": (put(split(ANDROID, "own_change_pct"), "-1.00", -1.0, "percent"),),
    "a group beyond the top segments": (
        put(split("platform=(other)", "own_change_pct"), "1.00", 1.0, "percent"),
    ),
}


@functools.cache
def ledger(variant: str) -> Ledger:
    case = fixture("case")
    rich = apply(case.ledger, LedgerRecipe(put=EXTRA), windows=case.windows)
    return apply(rich, LedgerRecipe(put=VARIANTS[variant]), windows=case.windows)


def lines(text: str, cites: list[str], *, variant: str = "rich", **fields: Any) -> list[str]:
    """The problem lines of one sentence whose fields are those of a sentence about the total in
    the current window, with the fields given changed; `cites` are locations."""
    entries = ledger(variant)
    ids = {entry.location: entry.id for entry in entries}
    base: dict[str, Any] = {
        "id": "S1",
        "section": "where",
        "kind": "describes",
        "metric": M,
        "windows": "W1",
        "segment": None,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": None,
        "action": None,
    }
    sentence = Sentence(**{**base, **fields}, text=text, cites=tuple(ids[c] for c in cites))
    closed = dataclasses.replace(
        fixture("case").closed,
        events=("ev5", "ev6"),
        segments=(
            *fixture("case").closed.segments,
            "tier=free",
            "platform=iOS;tier=Gold",
            "region=EMEA",
        ),
    )
    found = check_binding(DraftReport(sentences=(sentence,)), entries, closed)
    return [f"{problem.code} {problem.message}" for problem in found]


# (text, cites, fields, the phrase that starts the one problem it gives, or None for none)
CASES: dict[str, tuple[str, list[str], dict[str, Any], str | None]] = {
    # windows: a sentence that declares none is not checked against the windows of its cites
    "windows none is silent": (
        "The base window moved 0.14%.",
        [rng("all", "current", "W0")],
        {"section": "range", "windows": None, "segment": "all"},
        None,
    ),
    # metrics: the installs have none, a retention metric beside the headline is a second one
    "installs beside the headline": (
        "iOS installs fell 49.40% while iOS daily active players fell 12.07%.",
        [installs(IOS), split(IOS, "own_change_pct")],
        {"segment": IOS},
        None,
    ),
    "a second metric": (
        "iOS D1 retention of installs rose 1.51 pp.",
        [split(IOS, "rate_change_pp", metric=D1, age="1")],
        {"segment": IOS, "age": 1},
        "D5 metric differs",
    ),
    "no metric declared": (
        "The change is -7.99%.",
        [MOVE],
        {"metric": None, "segment": "all"},
        "D5 metric differs",
    ),
    "a relation carries the headline's metric": (
        "iOS 3.4 precedes the onset of iOS by 4 days.",
        [EVENT5, RELATION],
        {
            "section": "coincides",
            "kind": "coincides",
            "metric": D1,
            "segment": IOS,
            "event": "ev5",
        },
        None,
    ),
    # event and age
    "another event": (
        "iOS 3.4 is dated 2026-11-19.",
        [EVENT5],
        {"section": "coincides", "kind": "coincides", "metric": None, "event": "ev6"},
        "D5 event differs",
    ),
    "the event is not carried": (
        "The total fell 7.99%.",
        [MOVE],
        {"segment": "all", "event": "ev5"},
        "D5 declared event not carried",
    ),
    "the scope of the event carries the segment": (
        "iOS 3.4 is dated 2026-11-19.",
        [EVENT5],
        {
            "section": "coincides",
            "kind": "coincides",
            "metric": None,
            "windows": None,
            "segment": IOS,
            "event": "ev5",
        },
        None,
    ),
    "the age agrees": (
        "D1 retention is defined on installs.",
        [NEW_FROM_DEFINITION],
        {"metric": D1, "segment": "all", "age": 1},
        None,
    ),
    "the age differs": (
        "D1 retention is defined on installs.",
        [NEW_FROM_DEFINITION],
        {"metric": D1, "segment": "all"},
        "D5 age differs",
    ),
    # the words of the text
    "text names another segment": (
        "Android fell 12.07%.",
        [split(IOS, "own_change_pct")],
        {"segment": IOS},
        "D5 text names a segment that is not the declared one",
    ),
    "a value that is a word, in prose": (
        "iOS fell 12.07% in the free group.",
        [split(IOS, "own_change_pct")],
        {"segment": IOS},
        None,
    ),
    "a value that only a crossed cell holds": (
        "iOS fell 12.07% in the Gold tier.",
        [split(IOS, "own_change_pct")],
        {"segment": IOS},
        "D5 text names a segment that is not the declared one",
    ),
    "a capital value is not read in lower case": (
        "iOS fell 12.07%, which tells us little.",
        [split(IOS, "own_change_pct")],
        {"segment": IOS},
        None,
    ),
    "a value that is a word, in back ticks": (
        "iOS fell 12.07% in the `free` group.",
        [split(IOS, "own_change_pct")],
        {"segment": IOS},
        "D5 text names a segment that is not the declared one",
    ),
    "text names another event": (
        "US Thanksgiving is dated 2026-11-26.",
        [EVENT5],
        {"section": "coincides", "kind": "coincides", "metric": None, "event": "ev5"},
        "D5 text names an event that is not the declared one",
    ),
    "text names an event id": (
        "ev5 shipped.",
        [MOVE],
        {"segment": "all"},
        "D5 text names an event that is not the declared one",
    ),
    "an event entry and no event declared": (
        "It is dated 2026-11-19.",
        [EVENT5],
        {"section": "coincides", "kind": "coincides", "metric": None},
        "D5 event differs",
    ),
    "the date of another event is no name": (
        "iOS fell 12.07% on 2026-11-26.",
        [split(IOS, "own_change_pct")],
        {"segment": IOS},
        None,
    ),
    "an event name holds a segment value": (
        "iOS 3.4 is dated 2026-11-19.",
        [EVENT5],
        {"section": "coincides", "kind": "coincides", "metric": None, "event": "ev5"},
        None,
    ),
    # enumerations: the other sign, and a dimension that has more segments than are listed
    "the only platform that rose": (
        "Android is the only platform that rose.",
        [split(ANDROID, "own_change_pct"), split(IOS, "own_change_pct")],
        {"segment": ANDROID},
        None,
    ),
    "the declared platform is not the one that rose": (
        "iOS is the only platform that rose.",
        [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")],
        {"segment": IOS, "variant": "no platform rose"},
        "D5 enumeration sign",
    ),
    "an enumeration without the declared segment": (
        "iOS is the only platform that fell.",
        [split(ANDROID, "own_change_pct")],
        {"segment": IOS},
        "D5 enumeration incomplete",
    ),
    "an enumeration with a hidden character": (
        "Android is the only plat\u200bform that fell.",
        [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")],
        {"segment": ANDROID},
        "D5 enumeration sign",
    ),
    # D10 and D19: the words that bind are found in the text as it is read, a hidden character
    # inside a word does not hide one
    "a hidden character in audience": (
        "The aud\u200bience fell 12.07%.",
        [split(IOS, "own_change_pct")],
        {"segment": IOS},
        "D10 shares",
    ),
    "a hidden character in mix effect": (
        "A m\u200bix effect of -2.99 pp.",
        [],
        {"segment": "all"},
        "D10 both effects",
    ),
    "hidden characters in the dimension and in marginal": (
        "By plat\u200bform, D1 retention of installs has a marg\u200binal mix effect of -2.99 pp "
        "and a rate effect of +0.91 pp.",
        [
            split("all", "mix_effect_pp", metric=D1, age="1"),
            split("all", "rate_effect_pp", metric=D1, age="1"),
            NEW_FROM_DEFINITION,
        ],
        {"metric": D1, "segment": "all", "age": 1},
        None,
    ),
    "an age written N-day with a non-breaking hyphen": (
        "D1 retention of installs fell 2.08 pp; the 7\u2011day figure fell more.",
        [NEW_FROM_DEFINITION],
        {"metric": D1, "segment": "all", "age": 1},
        "D19 the age is written N-day",
    ),
    # D11: the range of a segment is the segment's own entry
    "the range of the total, no segment declared": (
        "The change is -7.99%.",
        [rng("all", "current")],
        {"section": "range", "segment": None},
        None,
    ),
    "the range of a segment": (
        "The change of -12.07% is larger than all 12 earlier iOS changes, measured from the median "
        "of the 12 and this change, 0.58%; the smallest p this check can give with 12 earlier "
        "changes is 0.0769.",
        [rng(IOS, "current"), rng(IOS, "n"), rng(IOS, "median"), rng(IOS, "p_min"), LOOKS],
        {"section": "range", "segment": IOS},
        None,
    ),
    "the range of the total for a segment": (
        "The change of -9.79% is larger than all 12 earlier US changes, measured from the median "
        "of the 12 and this change, 0.23%; the smallest p this check can give with 12 earlier "
        "changes is 0.0769.",
        [rng("all", "current"), rng("all", "n"), rng("all", "median"), rng("all", "p_min"), LOOKS],
        {"section": "range", "segment": US},
        "D11 no range entry for the segment",
    ),
}


@pytest.mark.parametrize("name", CASES)
def test_a_sentence_is_bound_to_the_entries_it_cites(name: str) -> None:
    text, cites, fields, phrase = CASES[name]

    found = lines(text, cites, **fields)

    if phrase is None:
        assert found == []
    else:
        assert [line for line in found if line.startswith(phrase)] != []


# A segment's name as a sentence may write it: the text, the segment it declares and the value it
# names. A name is found in any case when it has four letters or more or a lower-case letter, only
# as written when it is short and in capitals (`row` and `us` are words), and no hidden character
# hides it.
NAMES = [
    ("android fell 12.07%.", IOS, "Android"),
    ("ANDROID fell 12.07%.", IOS, "Android"),
    ("An\u200bdroid fell 12.07%.", IOS, "Android"),
    ("An\u00addroid fell 12.07%.", IOS, "Android"),
    ("ios fell 12.07%.", ANDROID, "iOS"),
    ("U\u200bS fell 12.07%.", IOS, "US"),
    ("emea fell 12.07%.", IOS, "EMEA"),
    ("iOS fell 12.07% in a row.", IOS, None),
]


@pytest.mark.parametrize(("text", "declared", "named"), NAMES)
def test_a_segment_is_named_however_it_is_written(
    text: str, declared: str, named: str | None
) -> None:
    found = lines(text, [split(declared, "own_change_pct")], segment=declared)

    said = [line for line in found if line.startswith("D5 text names a segment")]
    assert said == (
        []
        if named is None
        else [
            f"D5 text names a segment that is not the declared one: {named}; the sentence "
            f"declares {declared}"
        ]
    )


@pytest.mark.parametrize(
    ("text", "declared", "negated"),
    [
        ("Non-iOS fell 12.07%.", IOS, True),
        ("Non-i\u200bOS fell 12.07%.", IOS, True),
        ("Non-US fell 12.07%.", US, True),
        ("All platforms but iOS fell 12.07%.", IOS, True),
        ("Everything except iOS fell 12.07%.", IOS, True),
        ("Everything except for iOS fell 12.07%.", IOS, True),
        ("The total excluding iOS fell 12.07%.", IOS, True),
        ("The total minus iOS fell 12.07%.", IOS, True),
        ("The total without iOS fell 12.07%.", IOS, True),
        ("Everything other than iOS fell 12.07%.", IOS, True),
        ("Other-than-iOS fell 12.07%.", IOS, True),
        ("The total apart from iOS fell 12.07%.", IOS, True),
        ("Players not iOS fell 12.07%.", IOS, True),
        ("iOS did not rise; it fell 12.07%.", IOS, False),
        ("All installs fell 7.99% but iOS fell 12.07%.", IOS, False),
    ],
)
def test_the_declared_segment_is_not_written_as_everything_else(
    text: str, declared: str, negated: bool
) -> None:
    dim = declared.partition("=")[0]
    found = lines(text, [split(declared, "own_change_pct", dim=dim)], segment=declared)

    said = [line for line in found if line.startswith("D5 text negates the declared segment")]
    assert bool(said) is negated


@pytest.mark.parametrize("other", ["d7", "Wk1", "W4", "\uff24\uff17", "D\u0667", "D\u200b7"])
def test_another_age_is_refused_in_whatever_spelling(other: str) -> None:
    text = f"D1 retention of installs fell 2.08 pp; {other} retention fell more."

    found = lines(text, [NEW_FROM_DEFINITION], metric=D1, segment="all", age=1)

    assert [line for line in found if line.startswith("D19 two ages")] != []


def test_an_iso_week_is_no_age() -> None:
    text = "D1 retention of the installs of 2026-W47 is defined on installs."

    assert lines(text, [NEW_FROM_DEFINITION], metric=D1, segment="all", age=1) == []


SHARE = split(IOS, "share_of_change")
BASE = split(IOS, "share_base")
CONTRIBUTION = split(IOS, "contribution_pp")
# (text, cites, the ledger, the phrase of its problem or None). The sentences are of kind accounts.
SHARES = {
    "accounts for a share of the net change's sign": (
        "iOS accounts for -8.59 pp of the -7.99% change.",
        [CONTRIBUTION, SHARE, MOVE],
        "rich",
        None,
    ),
    "accounts for a share of the other sign": (
        "iOS accounts for -8.59 pp of the -7.99% change.",
        [CONTRIBUTION, SHARE, MOVE],
        "iOS falls less than it holds",
        "D9 share sign",
    ),
    "offsets a share of the net change's sign": (
        "iOS offsets part of the fall.",
        [SHARE],
        "rich",
        "D9 share sign",
    ),
    "offsets a share of the other sign": (
        "iOS offsets part of the fall.",
        [SHARE],
        "iOS falls less than it holds",
        None,
    ),
    "concentrated without the base share": (
        "The fall is concentrated in iOS, which holds 107.5% of the net change.",
        [SHARE],
        "rich",
        "D9 base share not cited",
    ),
    "concentrated in a segment under its base share": (
        "The fall is concentrated in iOS, which holds 107.5% of the net change.",
        [SHARE, BASE],
        "iOS holds more than it moved",
        "D9 share not above its base",
    ),
    "concentrated in a segment at its base share": (
        "The fall is concentrated in iOS, which holds 107.5% of the net change.",
        [SHARE, BASE],
        "iOS holds as much as it moved",
        "D9 share not above its base",
    ),
    "accounts for a share of nothing": (
        "iOS accounts for -8.59 pp of the -7.99% change.",
        [CONTRIBUTION, SHARE, MOVE],
        "iOS holds nothing",
        "D9 share sign",
    ),
    "offsets a share of nothing": (
        "iOS offsets part of the fall.",
        [SHARE],
        "iOS holds nothing",
        "D9 share sign",
    ),
    "concentrated without the share written": (
        "The fall is concentrated in iOS.",
        [SHARE, BASE],
        "rich",
        "D9 share not stated",
    ),
    "no share": (
        "iOS fell 12.07%.",
        [split(IOS, "own_change_pct")],
        "rich",
        "D9 no share cited",
    ),
    "shares of two dimensions": (
        "iOS accounts for -8.59 pp of the -7.99% change.",
        [SHARE, split(US, "share_of_change", dim="country")],
        "rich",
        "D9 shares of two dimensions",
    ),
    "the share of another segment": (
        "iOS accounts for -8.59 pp of the -7.99% change.",
        [split(US, "share_of_change", dim="country")],
        "rich",
        "D9 share of another segment",
    ),
}


@pytest.mark.parametrize("name", SHARES)
def test_a_sentence_that_accounts_cites_a_share_of_the_sign_its_words_need(name: str) -> None:
    text, cites, variant, phrase = SHARES[name]

    found = lines(text, cites, variant=variant, section="where", kind="accounts", segment=IOS)

    if phrase is None:
        assert found == []
    else:
        assert [line for line in found if line.startswith(phrase)] != []


@pytest.mark.parametrize(
    ("text", "fields"),
    [
        ("iOS accounts for -8.59 pp of the -7.99% change.", {"event": "ev5"}),
        ("iOS 3.4 accounts for -8.59 pp of the -7.99% change.", {}),
    ],
    ids=["an event declared", "an event named"],
)
def test_a_sentence_that_accounts_names_no_event(text: str, fields: dict[str, Any]) -> None:
    found = lines(text, [CONTRIBUTION, SHARE, MOVE], kind="accounts", segment=IOS, **fields)

    assert [line for line in found if line.startswith("D9 event")] != []


@pytest.mark.parametrize(
    "text",
    [
        "iOS accounts for the fall.",
        "iOS ac\u200bcounts for the fall.",
        "The fall is concentrated in iOS.",
        "Android offsets part of the fall.",
    ],
)
def test_the_split_words_are_written_by_a_sentence_of_kind_accounts_only(text: str) -> None:
    found = lines(text, [split(IOS, "own_change_pct")], kind="describes", segment=IOS)

    assert [line for line in found if line.startswith("D9 split words")] != []


LIFECYCLE = make("lifecycle", metric=M, win="W1", seg=IOS, stat="new_change_pct")
# (what is predicted, an entry it reads)
READS = [
    ("segment_holds_movement", split(IOS, "share_of_change")),
    ("rate_moves_with_movement", retention("newcombe_low", IOS)),
    ("rate_moves_with_movement", retention("newcombe_high", IOS)),
    ("rate_moves_with_movement", split(IOS, "rate_change_pp", metric=D1, age="1")),
    ("new_players_move_with_movement", installs(IOS)),
    ("new_players_move_with_movement", LIFECYCLE),
]


@pytest.mark.parametrize(("predicts", "reads"), READS)
def test_a_hypothesis_cites_the_entries_its_prediction_reads(predicts: str, reads: str) -> None:
    fields = {
        "section": "reasons",
        "kind": "hypothesis",
        "segment": IOS,
        "age": 1,
        "predicts": predicts,
    }

    unread = lines("x", [split(IOS, "own_change_pct")], **fields)
    read = lines("x", [split(IOS, "own_change_pct"), reads], **fields)

    assert [line.split(":")[0] for line in unread] == ["D5 prediction not read"]
    assert read == []


@pytest.mark.parametrize(
    "fields",
    [
        {"segment": ANDROID, "predicts": "segment_holds_movement"},
        {"segment": IOS, "predicts": "none"},
        {"segment": IOS, "predicts": "rate_moves_with_movement", "age": 2},
        {"segment": IOS, "predicts": "segment_holds_movement", "windows": "W0"},
        {"segment": IOS, "predicts": "segment_holds_movement", "event": "ev5"},
    ],
    ids=["a withheld share", "nothing predicted", "another age", "the base window", "an event"],
)
def test_a_hypothesis_is_asked_only_for_what_is_written_for_its_scope(
    fields: dict[str, Any],
) -> None:
    cites = [split(fields["segment"], "own_change_pct")]
    if fields.get("event"):
        cites += [EVENT5, RELATION]

    found = lines("x", cites, section="reasons", kind="hypothesis", **fields)

    assert [line for line in found if line.startswith("D5 prediction not read")] == []


def test_the_entries_that_a_prediction_does_not_read_are_of_the_declared_metric() -> None:
    fields = {"section": "reasons", "kind": "hypothesis", "segment": IOS, "age": 1}
    cites = [split(IOS, "own_change_pct"), retention("newcombe_low", IOS)]

    found = lines("x", cites, predicts="segment_holds_movement", **fields)

    assert [line for line in found if line.startswith("D5 metric differs")] != []


def test_a_cut_dimension_is_one_problem_for_an_enumeration() -> None:
    cites = [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")]

    found = lines(
        "iOS is the only platform that fell.",
        cites,
        variant="a group beyond the top segments",
        segment=IOS,
    )

    assert len([line for line in found if line.startswith("D5 enumeration incomplete")]) == 1


@pytest.mark.parametrize(("moves", "said"), [(2, 20), (3, MAX_PROBLEM_LINES + 1)])
def test_a_sentence_says_twenty_lines_at_most_and_counts_the_rest(moves: int, said: int) -> None:
    """Six entries of a family the section does not cite, of a segment and a window that it does
    not declare, give three lines each; each movement entry of the other window gives one."""
    stats = ("base", "current", "change", "own_change_pct", "contribution_pp", "rank")
    cites = [split(IOS, stat) for stat in stats]
    cites += [make("movement", metric=M, win="W1", seg="all", stat=s) for s in stats[:moves]]

    found = lines("x", cites, section="what_moved", segment="all", windows="W0")

    assert len(found) == said
    assert ("more (not listed" in found[-1]) == (moves == 3)
