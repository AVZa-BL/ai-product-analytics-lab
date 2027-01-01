"""Pins of check_binding (verify_binding.py) that the rest of the suite left unpinned: the lines of
D5, D9, D10 and D11 and what they tell the model, the reversal form of D10, the definition entry of
D19, the windows, series and lines of the frames of D13, the cap on the lines of a sentence and the
quotation of a brief paragraph.
"""

from __future__ import annotations

import dataclasses
from typing import Any

import pytest

from analyst_iv_diagnose import verify_binding
from analyst_iv_diagnose.draft import DraftReport, Sentence, more_lines
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_binding import check_binding
from tests.recipes import LEDGER, LedgerRecipe, Put, apply
from tests.rules_harness import fixture, run, typed
from tests.test_event_frames import (
    FILTER,
    LAG,
    STATEMENT,
    binding,
    filter_frame,
    refused,
    sentence,
)
from tests.test_event_frames import ledger as frames_ledger
from tests.test_retention_words import CONTRAST, met, unmet
from tests.test_verify_binding import (
    ANDROID,
    D1,
    EVENT5,
    IOS,
    MOVE,
    M,
    ledger,
    put,
    rng,
    split,
)

D7 = "D7 retention of installs"
EVENT_SENTENCE = {"section": "coincides", "kind": "coincides", "metric": None, "event": "ev5"}
OWN_CHANGES = [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")]
REVERSAL = met("D10-reversal")
# The statement of the whole (the `all` series): the relation of ev5 is held for iOS and `all` only.
TOTAL = STATEMENT.replace("iOS installs fell 49.40%", "All installs fell 31.48%")


def still(seg: str) -> Put:
    """A segment whose own change is exactly 0."""
    return put(split(seg, "own_change_pct"), "0.00", 0.0, "percent")


def bound(
    text: str,
    cites: list[str],
    *,
    variant: str = "rich",
    extra: tuple[Put, ...] = (),
    **fields: Any,
) -> list[str]:
    """The problem lines of one sentence about the headline, on the ledger of test_verify_binding
    (its `variant`) with the entries of `extra` put in; a cite is a location of that ledger or,
    when it is none, an id as written."""
    case = fixture("case")
    entries = apply(ledger(variant), LedgerRecipe(put=extra), windows=case.windows)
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
    one = Sentence(**{**base, **fields}, text=text, cites=tuple(ids.get(c, c) for c in cites))
    closed = dataclasses.replace(
        case.closed,
        events=("ev5", "ev6"),
        segments=(*case.closed.segments, "tier=free", "platform=iOS;tier=Gold", "region=EMEA"),
    )
    found = check_binding(DraftReport(sentences=(one,)), entries, closed)
    return [f"{problem.code} {problem.message}" for problem in found]


# --- D5, D9, D10 and D11: what a line says and when it is given --------------------------------


@pytest.mark.parametrize(
    "apposition", ["the new tutorial", "a tutorial on SDK update"], ids=["the", "on"]
)
def test_an_apposition_may_use_the_small_words_that_join_the_events_own(apposition: str) -> None:
    """`the` and `on` are small words: iOS 3.4's description holds neither."""
    found = bound(f"iOS 3.4, {apposition}, is dated 2026-11-19.", [EVENT5], **EVENT_SENTENCE)

    assert found == []


@pytest.mark.parametrize(
    ("text", "cites", "fields", "phrase", "said"),
    [
        pytest.param(
            "us thanksgiving is dated 2026-11-26.",
            [EVENT5],
            EVENT_SENTENCE,
            "D5 text names an event",
            "ev6",
            id="an-event-named-by-its-name-in-another-case",
        ),
        pytest.param(
            "EV6 is dated 2026-11-26.",
            [EVENT5],
            EVENT_SENTENCE,
            "D5 text names an event",
            "ev6",
            id="an-event-named-by-its-id-in-another-case",
        ),
        pytest.param(
            "The change is -7.99%.",
            [MOVE],
            {"metric": None, "segment": "all"},
            "D5 metric differs",
            "declares none",
            id="a-declared-field-that-is-none",
        ),
        pytest.param(
            "iOS 3.4 is dated 2026-11-19.",
            [EVENT5, make("parameters", name="n_min", stat="value")],
            EVENT_SENTENCE,
            "D5 family not allowed",
            "other than its L",
            id="the-one-entry-a-section-cites",
        ),
        pytest.param(
            "iOS is the only platform that rose.",
            OWN_CHANGES,
            {"segment": IOS},
            "D5 enumeration sign",
            "not the only one that rose",
            id="the-verb-of-an-enumeration-that-rose",
        ),
        pytest.param(
            "iOS is the only platform that fell.",
            OWN_CHANGES,
            {"segment": IOS, "variant": "no platform rose"},
            "D5 enumeration sign",
            "not the only one that fell",
            id="the-verb-of-an-enumeration-that-fell",
        ),
    ],
)
def test_a_problem_line_tells_the_model_what_it_declared_and_what_is_allowed(
    text: str, cites: list[str], fields: dict[str, Any], phrase: str, said: str
) -> None:
    found = bound(text, cites, **fields)

    (line,) = [line for line in found if line.startswith(phrase)]
    assert said in line


@pytest.mark.parametrize(
    ("text", "cites", "fields", "phrase", "given"),
    [
        pytest.param(
            "The audience shifted toward iOS.",
            [split(ANDROID, "share_base"), split(ANDROID, "share_current")],
            {"segment": IOS},
            "D10 shares",
            True,
            id="the-two-shares-are-those-of-the-declared-segment",
        ),
        pytest.param(
            "Android offsets part of the fall.",
            [
                split(ANDROID, "share_of_change"),
                split(ANDROID, "share_of_change", dim="platform=Android"),
            ],
            {
                "kind": "accounts",
                "segment": ANDROID,
                "extra": (
                    put(
                        split(ANDROID, "share_of_change", dim="platform=Android"),
                        "5.0",
                        5.0,
                        "percent",
                    ),
                ),
            },
            "D9 share sign",
            True,
            id="the-words-are-read-against-the-first-share-that-is-not-withheld",
        ),
        pytest.param(
            "The change of -12.07% is larger than all 12 earlier changes.",
            [rng(IOS, "current")],
            {"section": "range", "segment": "all"},
            "D11",
            False,
            id="a-sentence-about-the-total-is-asked-for-no-range-of-a-segment",
        ),
        pytest.param(
            "x",
            [split(IOS, "own_change_pct")],
            {"kind": "describes", "segment": IOS, "predicts": "segment_holds_movement"},
            "D5 prediction not read",
            False,
            id="only-a-hypothesis-is-asked-for-the-entries-its-prediction-reads",
        ),
        pytest.param(
            "iOS is the only platform that fell.",
            OWN_CHANGES,
            {
                "segment": IOS,
                "extra": (
                    put(
                        split("platform=(other)", "rate_change_pp", metric=M, age="1"),
                        "1.00",
                        1.0,
                        "pp",
                    ),
                ),
            },
            "D5 enumeration",
            False,
            id="a-true-enumeration-no-split-at-an-age-is-read",
        ),
        pytest.param(
            "iOS is the only platform that fell.",
            [*OWN_CHANGES, split(IOS, "contribution_pp")],
            {"segment": IOS},
            "D5 enumeration",
            False,
            id="a-true-enumeration-only-the-own-change-of-a-segment-is-read",
        ),
        pytest.param(
            "iOS is the only platform that fell.",
            OWN_CHANGES,
            {"segment": IOS, "extra": (still(ANDROID),)},
            "D5 enumeration",
            False,
            id="a-true-enumeration-a-segment-at-zero-has-not-fallen",
        ),
        pytest.param(
            "Android is the only platform that rose.",
            OWN_CHANGES,
            {"segment": ANDROID, "extra": (still(IOS),)},
            "D5 enumeration",
            False,
            id="a-true-enumeration-a-segment-at-zero-has-not-risen",
        ),
    ],
)
def test_a_line_is_given_only_where_its_rule_reads(
    text: str, cites: list[str], fields: dict[str, Any], phrase: str, given: bool
) -> None:
    found = bound(text, cites, **fields)

    assert any(line.startswith(phrase) for line in found) is given


@pytest.mark.parametrize(
    "cites",
    [[], [split("all", "rate_effect_pp", metric=D1, age="1")]],
    ids=["none", "a-rate-effect"],
)
def test_the_effects_line_names_the_entries_the_sentence_cites(cites: list[str]) -> None:
    """A rate effect cited alone is refused; the line ends with the ids cited, or `none`."""
    ids = {entry.location: entry.id for entry in ledger("rich")}

    found = bound("A rate effect of +0.91 pp.", cites, metric=D1, segment="all", age=1)

    (said,) = [line for line in found if line.startswith("D10 both effects")]
    assert said.endswith(f"it cites {', '.join(ids[c] for c in cites) or 'none'}")


# --- D10: the reversal form --------------------------------------------------------------------


def cited(stat: str, seg: str = "all") -> str:
    """The cite of the reversal sentence that is this statistic (of this segment)."""
    return next(c for c in REVERSAL["cites"] if f'stat="{stat}"' in c and f'seg="{seg}"' in c)


def without(*gone: str) -> list[str]:
    return [c for c in REVERSAL["cites"] if c not in gone]


# the effects of the country split, beside the reversal entry of the platform split
COUNTRY_EFFECTS = [
    make("split", metric=D1, win="W1", dim="country", seg="all", age="1", stat=stat)
    for stat in ("mix_effect_pp", "rate_effect_pp")
]


@pytest.mark.parametrize(
    "change",
    [
        pytest.param(
            {"cites": [c.replace('stat="change_pp"', 'stat="current"') for c in REVERSAL["cites"]]},
            id="another-statistic-of-the-movement",
        ),
        pytest.param({"cites": without(cited("reversal"))}, id="no-reversal-entry"),
        pytest.param(
            {"cites": without(cited("reversal"), cited("rate_effect_pp"))},
            id="no-reversal-entry-and-one-effect",
        ),
        pytest.param(
            {
                "fixture": "country_effects",
                "cites": [
                    *without(cited("mix_effect_pp"), cited("rate_effect_pp")),
                    *COUNTRY_EFFECTS,
                ],
            },
            id="the-effects-of-another-split-than-the-reversal-entry's",
        ),
    ],
)
def test_the_reversal_form_needs_the_change_the_reversal_entry_and_both_effects_of_its_split(
    change: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    puts = tuple(Put(location=at, text="0.010000", value=0.01) for at in COUNTRY_EFFECTS)
    monkeypatch.setitem(LEDGER, "country_effects", LedgerRecipe(put=puts))

    assert unmet(REVERSAL, ok=False, why="D10 reversal form", **change) is None


def test_a_rate_term_of_zero_is_no_contradiction_of_the_word_rose_of_the_reversal_form(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    terms = (cited("rate_term_pp", "platform=iOS"), cited("rate_term_pp", "platform=Android"))
    zeros = tuple(Put(location=at, text="0.000000", value=0.0) for at in terms)
    monkeypatch.setitem(LEDGER, "terms_of_zero", LedgerRecipe(put=zeros))
    row = {**REVERSAL, "fixture": "terms_of_zero"}

    # D6 reads a zero against both words; the reversal form of D10 refuses only a term that is
    # of the other sign
    found = [f"{problem.code} {problem.message}" for problem in run(row)]

    assert "rose in both" in row["text"]
    assert [line for line in found if line.startswith("D10 reversal form")] == []


# --- D19: the definition entry and the metrics that the ledger defines -------------------------


def test_a_retention_sentence_cites_the_definition_entry_and_no_other_of_the_retention() -> None:
    row = met("D19-binding")
    cohort = make("retention", metric=D1, win="W1", seg="all", age="1", stat="cohort_size_current")
    cites = [c for c in row["cites"] if 'stat="definition"' not in c] + [cohort]

    found = unmet(row, cites=cites, ok=False, why="D19 the definition entry is not cited")

    assert found is None


@pytest.mark.parametrize(
    ("kept", "said"),
    [
        pytest.param(("definition",), True, id="a-metric-with-a-definition-entry"),
        pytest.param(("newcombe_low", "newcombe_high"), False, id="a-metric-with-none"),
    ],
)
def test_a_retention_metric_is_one_the_ledger_defines_by_a_definition_entry(
    kept: tuple[str, ...], said: bool
) -> None:
    """D19 reads a sentence about D7 and its age only when the ledger holds D7's definition."""

    def entry(stat: str) -> Put:
        return put(make("retention", metric=D7, win="W1", age="7", seg="all", stat=stat), "x")

    found = bound("x", [MOVE], extra=tuple(entry(stat) for stat in kept), metric=D7, age=7)

    assert any(line.startswith("D19") for line in found) is said


# --- D13: the window, the series and the slots that a frame reads ------------------------------


@pytest.mark.parametrize(
    ("text", "cites", "fields", "phrase"),
    [
        pytest.param(
            "iOS 3.4 precedes the onset of iOS by 4 days.",
            LAG,
            {"windows": "W0"},
            "D13 frame slot: the lag has no entry",
            id="the-lag-of-a-relation-is-written-for-W1-only",
        ),
        pytest.param(
            f"iOS 3.4 {filter_frame()}.",
            FILTER,
            {"windows": "W0"},
            "D13 frame slot: the events within L days before the onset has no entry",
            id="the-counts-of-the-candidates-are-written-for-W1-only",
        ),
        pytest.param(
            "iOS 3.4 is dated 2026-11-20, 2 days after the onset of iOS.",
            LAG,
            {"lag": -2},
            "D13 frame slot: the date is 2026-11-20",
            id="the-date-of-an-f6-frame-is-the-date-of-the-event",
        ),
    ],
)
def test_a_frame_is_refused_where_the_entry_of_a_slot_is_not_the_one_it_reads(
    text: str, cites: list[str], fields: dict[str, Any], phrase: str
) -> None:
    assert refused(binding(text, cites, **fields), phrase)


@pytest.mark.parametrize(
    ("text", "cites", "fields"),
    [
        pytest.param(
            f"iOS 3.4 {filter_frame()}.", FILTER, {"windows": None}, id="filter-with-no-window"
        ),
        pytest.param(
            f"{STATEMENT}.",
            [],
            {"windows": None, "event": None, "kind": "describes", "section": "where"},
            id="statement-of-no-event-with-no-window",
        ),
        pytest.param(
            f"iOS 3.4 {filter_frame(installs=TOTAL)}.",
            FILTER,
            {"kind": "coincides", "segment": "platform=Android"},
            id="installs-clause-of-a-coincides-sentence",
        ),
        pytest.param(
            f"iOS 3.4 {filter_frame(installs=TOTAL)}.",
            FILTER,
            {"kind": "describes", "segment": "platform=Android"},
            id="installs-clause-of-a-describes-sentence",
        ),
    ],
)
def test_an_installs_statement_is_read_in_the_window_and_the_series_that_holds_it(
    text: str, cites: list[str], fields: dict[str, Any]
) -> None:
    """With no window declared it is read in W1; a segment with no relation of the event reads the
    `all` series, in the filter only."""
    assert binding(text, cites, **fields) == []


def test_the_contrast_frame_reads_the_contrast_of_the_event_for_a_sentence_of_no_segment() -> None:
    row = {**CONTRAST, "segment": "none"}
    held = fixture(row["fixture"])

    found = check_binding(typed(row), held.ledger, held.closed)

    assert [p for p in found if p.code == "D13"] == []


def test_an_installs_statement_whose_first_day_the_ledger_withholds_is_refused() -> None:
    held = frames_ledger()
    first_day = f'seg="{IOS}"|stat="first_day_below_base"'
    held = held.withhold(e.id for e in held if e.location.endswith(first_day))
    report = DraftReport(sentences=(sentence(f"iOS 3.4 {filter_frame()}.", FILTER, held),))

    found = check_binding(report, held, fixture("case").closed)

    assert refused(
        [f"{p.code} {p.message}" for p in found], "D13 frame slot: the first day has no entry"
    )


# --- D13: the lines that go back to the model --------------------------------------------------


@pytest.mark.parametrize(
    ("text", "cites", "phrase", "said"),
    [
        pytest.param(
            f"iOS 3.4 {filter_frame(installs='the installs were fine')}.",
            FILTER,
            "D13 installs clause",
            (
                "installs fell <x>%",
                "`the daily installs of the scope were not read`",
                "`the installs of the scope were not read`",
            ),
            id="an-unrecognised-installs-clause-is-told-the-three-shapes",
        ),
        pytest.param(
            "iOS 3.4.",
            LAG,
            "D13 frame:",
            ("no frame at all of D13",),
            id="nothing-after-the-name",
        ),
        pytest.param(
            "iOS 3.4 is dated 2026-11-19 and fell.",
            LAG,
            "D13 frame:",
            ("no frame of D13 stands at `fell`",),
            id="a-word-that-is-no-frame",
        ),
        pytest.param(
            "iOS 3.4 is dated 2026-11-19,",
            LAG,
            "D13 frame:",
            ("`,` follows a frame",),
            id="a-join-that-ends-the-sentence",
        ),
    ],
)
def test_a_refusal_of_a_frame_says_what_the_model_can_write_and_what_stands_where_it_fails(
    text: str, cites: list[str], phrase: str, said: tuple[str, ...]
) -> None:
    (line,) = [line for line in binding(text, cites) if line.startswith(phrase)]

    for fragment in said:
        assert fragment in line


def test_an_apposition_that_no_comma_closes_is_read_to_the_last_of_its_words() -> None:
    """With no second comma the apposition runs to the end, and its last word is read whole."""
    found = binding("iOS 3.4, a release.", cites=FILTER)

    assert refused(found, "D13 frame:")
    assert not refused(found, "D13 frame apposition")


# --- the cap on the lines of a sentence and the quotation of a brief paragraph -----------------


def test_the_line_that_counts_the_rest_says_how_many_and_has_the_code_of_the_first_left_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Six lines (four D5, then two D19) with room for four: the fifth is counted, as a D19."""
    cites = [MOVE, split(IOS, "own_change_pct")]
    fields = {"section": "what_moved", "metric": D1, "age": 1, "segment": "all"}
    whole = bound("x", cites, **fields)
    monkeypatch.setattr(verify_binding, "MAX_PROBLEM_LINES", 4)

    found = bound("x", cites, **fields)

    assert [line.split(" ")[0] for line in whole] == ["D5"] * 4 + ["D19"] * 2
    assert found == [*whole[:4], f"D19 {more_lines(2)}"]


@pytest.mark.parametrize(
    ("text", "cites", "names_event"),
    [
        pytest.param(
            'The log says "iOS 3.4: new tutorial and SDK update".',
            [EVENT5],
            True,
            id="a-quotation-of-a-cited-event-is-checked-like-any-text",
        ),
        pytest.param("x", ["E999"], False, id="a-cite-the-ledger-lacks-is-for-the-evidence-check"),
    ],
)
def test_only_a_cited_brief_paragraph_lends_its_words_to_a_quotation(
    text: str, cites: list[str], names_event: bool
) -> None:
    """A quotation of another cited entry is read as text; an id the ledger lacks is no crash."""
    found = bound(text, cites)

    assert any(line.startswith("D5 text names an event") for line in found) is names_event
