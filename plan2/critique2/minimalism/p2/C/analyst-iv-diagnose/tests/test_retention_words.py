"""The slots of the contrast frame, the installs clause (D13), the words of D10 and the retention
words of the prompt.

The rows of the contract that the case and its variants can type are in tests/data/rules and are
run by test_rules.py, and the refused forms of the word lists by test_each_form.py. Here are the
rules that the rows do not reach: each slot of the contrast frame read against its entry, the
installs clause of the filter read against what the ledger holds and each figure of the installs
statement read against its entry, the age that a sentence writes on a ledger of two ages, the three
words of a shift in the mix, and the two forms of D10 that need an entry of the case to read
otherwise (a reversal that reads no, a share that did not rise).
A case changes one thing of a row that is met, on the fixture its row names, and asserts the phrase
that starts the problem line, which is what a row of the rules asserts.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from analyst_iv_diagnose.draft import build_request
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_binding import check_binding
from analyst_iv_diagnose.verify_claims import check_claims
from tests.case_data import edited, file_set
from tests.recipes import DATA, LEDGER, Data, LedgerRecipe, Put, Where, apply
from tests.rules_harness import fixture, id_of, load_rows, refusal, run, typed

ROWS = load_rows()


def met(id_: str, *, fixture_name: str | None = None) -> dict[str, Any]:
    """The Pass row of a rule: the sentence of the contract, on the fixture of its row."""
    return next(
        row
        for row in ROWS.values()
        if row["id"] == id_ and row["ok"] and fixture_name in (None, row["fixture"])
    )


def unmet(row: dict[str, Any], **change: Any) -> str | None:
    """Why the row, with these fields changed, is not met (None when it is). A cite that the
    fixture's ledger lacks is left out, so that one sentence can be put to several fixtures."""
    wanted = {**row, **change}
    held = {entry.location for entry in fixture(wanted["fixture"]).ledger}
    wanted["cites"] = [cite for cite in wanted["cites"] if cite in held]
    return refusal(wanted, run(wanted))


CONTRAST = met("D13-contrast")
SLOTS = {
    "the rate from the event": ("retaining 45.57%", "retaining 45.58%", "D13 frame slot"),
    "the rate before it": ("against 42.65%", "against 42.66%", "D13 frame slot"),
    "the days a side": ("in the 7 days", "in the 6 days", "D13 frame slot"),
    "the date of the event": ("from 2026-11-19", "from 2026-11-20", "D13 frame slot"),
    "the series": ("has iOS installs", "has Android installs", "D13 frame slot"),
    "the age": ("at D1 from", "at D7 from", "D13 frame slot"),
    "day after a figure above 1": ("7 days before", "7 day before", "D13 frame day"),
}


@pytest.mark.parametrize("name", SLOTS)
def test_a_slot_of_the_contrast_frame_that_is_not_its_entrys_is_refused(name: str) -> None:
    old, new, phrase = SLOTS[name]
    text = CONTRAST["text"]
    assert old in text

    assert unmet(CONTRAST, text=text.replace(old, new), ok=False, why=phrase) is None


# The three clauses that the installs of a filter may end in, and the one that each ledger allows:
# the statement where the days are read, `the daily installs` where only the weeks are (7-day
# cohorts), `the installs` where no entry of the installs is.
CLAUSES = {
    "statement": "iOS installs fell 49.40% and were below the same weekday of the base week on 7 "
    "of the 7 days, first on 2026-11-23",
    "daily": "the daily installs of the scope were not read",
    "none": "the installs of the scope were not read",
}
ALLOWED = {"case": "statement", "weekcohorts": "daily", "noretention": "none"}


@pytest.mark.parametrize("clause", CLAUSES)
@pytest.mark.parametrize("name", ALLOWED)
def test_the_installs_clause_is_the_one_that_the_ledger_allows(name: str, clause: str) -> None:
    row = met("D13", fixture_name="case")
    text = row["text"].replace(CLAUSES["statement"], CLAUSES[clause])
    assert text.count(CLAUSES[clause]) == 1
    right = ALLOWED[name] == clause

    # the clause that the ledger allows is met; any other is refused
    assert unmet(row, fixture=name, text=text, ok=right, why="D13 installs clause") is None


@pytest.mark.parametrize("clause", ["statement", "daily"])
def test_the_clause_reads_the_installs_of_the_series_of_the_frame_and_not_those_of_another(
    clause: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # the days of the whole and of Android are in the ledger; the days of iOS, the series, are not
    gone = Where(
        families=("installs",),
        seg="platform=iOS",
        stats=("first_day_below_base", "days_below_base"),
    )
    monkeypatch.setitem(LEDGER, "ios_weeks_only", LedgerRecipe(remove=(gone,)))
    row = met("D13", fixture_name="case")
    text = row["text"].replace(CLAUSES["statement"], CLAUSES[clause])

    found = unmet(
        row, fixture="ios_weeks_only", text=text, ok=clause == "daily", why="D13 installs clause"
    )

    assert found is None


# The figures of the installs statement that are not those of its entries, in the filter, on its own
# and in an action. Where other entries are cited each is a figure that one of them holds (6 events
# are listed, 14 is L, the event is dated 2026-11-19), so that the figures of D2 do not refuse it;
# the percent is the whole's.
FIGURES = {
    "the days below the base week": ("on 7 of the 7", "on 6 of the 7", "D13 frame slot: the days"),
    "the days of the window": ("of the 7 days", "of the 14 days", "D13 frame slot: the days of"),
    "the first day": ("first on 2026-11-23", "first on 2026-11-19", "D13 frame slot: the first"),
    "the percent": ("fell 49.40%", "fell 31.48%", "D13 frame slot: the percent"),
}


@pytest.mark.parametrize(
    "id_", ["D13", "D13-installs", "A1"], ids=["in the filter", "on its own", "in an action"]
)
@pytest.mark.parametrize("name", FIGURES)
def test_a_figure_of_the_installs_statement_that_is_not_its_entrys_is_refused(
    id_: str, name: str
) -> None:
    old, new, phrase = FIGURES[name]
    row = met(id_, fixture_name="case")
    assert row["text"].count(old) == 1

    assert unmet(row, text=row["text"].replace(old, new), ok=False, why=phrase) is None


# A ledger of two ages: its metric is `D1 retention of installs` for each, so the age of a sentence
# is the one it declares, and the D1 of the label is no age of a sentence that declares D7.
SEVEN = "D7 retention of installs was not yet observable for the cohort of 4,411 installs."


@pytest.mark.parametrize(
    ("text", "ok", "why"),
    [
        (SEVEN, True, ""),
        (SEVEN.replace("D7", "D1"), False, "D19 the age written is D1"),
    ],
    ids=["D7", "the D1 of the label"],
)
def test_a_sentence_writes_the_age_it_declares_on_a_ledger_of_two_ages(
    text: str, ok: bool, why: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    ages = edited(
        file_set("B"),
        "header",
        lambda header: header.replace("retention.ages: 1", "retention.ages: 1, 7"),
        tmp_path,
    )
    monkeypatch.setitem(DATA, "two_ages", lambda: Data(files=ages))
    metric = "D1 retention of installs"
    cites = [
        make("retention", metric=metric, win="W1", seg="all", age="7", stat=stat)
        for stat in ("definition", "cohort_size_current")
    ]

    found = unmet(
        met("D19-binding"), fixture="two_ages", age="7", text=text, cites=cites, ok=ok, why=why
    )

    assert found is None


@pytest.mark.parametrize(
    "text",
    [
        "The audience of Android grew.",
        "The mix shift reached Android.",
        "The player base shifted toward Android.",
    ],
)
def test_each_word_of_a_shift_in_the_mix_needs_the_two_shares_of_its_segment(text: str) -> None:
    row = next(r for r in ROWS.values() if r["why"] == "D10 shares")

    assert unmet(row, text=text) is None


@pytest.mark.parametrize(
    ("id_", "why", "stat", "text", "value", "phrase"),
    [
        ("D10-reversal", "", "reversal", "no", None, "D10 reversal form"),
        ("D10", "D10 shifted toward a falling share", "share_current", "61.7", 61.7, "D10 shifted"),
    ],
    ids=["the reversal entry reads no", "the share did not rise"],
)
def test_the_reversal_form_and_shifted_toward_need_what_their_entries_read(
    id_: str, why: str, stat: str, text: str, value: float | None, phrase: str
) -> None:
    row = next(r for r in ROWS.values() if r["id"] == id_ and r["why"] == why)
    case = fixture(row["fixture"])
    edited = next(c for c in row["cites"] if f'stat="{stat}"' in c)
    ledger = apply(
        case.ledger,
        LedgerRecipe(put=(Put(location=edited, text=text, value=value),)),
        windows=case.windows,
    )

    found = check_binding(typed(row), ledger, case.closed)

    assert [p for p in found if f"{p.code} {p.message}".startswith(phrase)] != []


# `distinguishable from sampling noise` and its negation are read against what the sentence cites:
# the interval (both ends on one side of 0, as the printed text says and the gate reads it), the
# segment that the interval is of, and the state of the cell that it comes from. TOTAL is the
# sentence of the contract (the interval of the total leaves out 0), SEGMENT the same of iOS, whose
# interval holds 0, with `not`.
TOTAL = next(r for r in ROWS.values() if r["ok"] and "is distinguishable from" in r["text"])
SEGMENT = met("D19w-segment")
THE_TOTALS = [
    cite.replace('|dim="platform"|seg="platform=iOS"', '|seg="all"')
    if cite.startswith("retention|")
    else cite
    for cite in SEGMENT["cites"]
]
IN_WORDS = "D19 distinguishable from sampling noise: it needs "
READ_AGAINST = {
    "the negation against an interval that leaves out 0": (
        TOTAL,
        {"text": TOTAL["text"].replace("is distinguishable", "is not distinguishable")},
        "an interval that holds 0",
    ),
    "the negation, hyphenated": (
        TOTAL,
        {"text": TOTAL["text"].replace("is distinguishable", "is not-distinguishable")},
        "an interval that holds 0",
    ),
    "the wording against an interval that holds 0": (
        SEGMENT,
        {"text": SEGMENT["text"].replace("is not distinguishable", "is distinguishable")},
        "an interval that leaves out 0",
    ),
    "the interval of the total beside a sentence of iOS": (
        SEGMENT,
        {
            "text": SEGMENT["text"]
            .replace("is not distinguishable", "is distinguishable")
            .replace("-1.54 to +4.56 pp at the 97.5%", "-3.92 to -0.24 pp at the 95%"),
            "cites": THE_TOTALS,
        },
        "the interval entries of the declared segment cited",
    ),
    "the negation, in a cell that is provisional": (
        SEGMENT,
        {"fixture": "lag1", "text": SEGMENT["text"].replace("3 of 7", "2 of 4")},
        "an observable cell",
    ),
}


@pytest.mark.parametrize("name", READ_AGAINST)
def test_a_distinguishable_sentence_is_read_against_its_interval_its_segment_and_its_cell(
    name: str,
) -> None:
    row, change, needs = READ_AGAINST[name]

    assert unmet(row, **change, ok=False, why=IN_WORDS + needs) is None


def test_the_negation_is_refused_against_an_interval_above_0_as_against_one_below_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ends = {"newcombe_low": "0.002390", "newcombe_high": "0.039204"}
    puts = tuple(
        Put(
            location=next(c for c in TOTAL["cites"] if f'stat="{stat}"' in c),
            text=t,
            value=float(t),
        )
        for stat, t in ends.items()
    )
    monkeypatch.setitem(LEDGER, "above_zero", LedgerRecipe(put=puts))
    text = TOTAL["text"].replace("is distinguishable", "is not distinguishable")

    found = unmet(
        TOTAL,
        fixture="above_zero",
        text=text,
        ok=False,
        why=IN_WORDS + "an interval that holds 0",
    )

    assert found is None


def test_a_withheld_end_of_the_interval_says_nothing_of_its_sign() -> None:
    case = fixture("case")
    ends = [id_of(case.ledger, cite) for cite in TOTAL["cites"] if 'stat="newcombe_' in cite]
    held = case.ledger.withhold(ends)

    found = check_claims(typed(TOTAL), held, case.closed, case.gates)

    assert [p for p in found if p.message.startswith("distinguishable from sampling noise")] == []


@pytest.mark.parametrize("slots", ["7 of 3", "3 of 3", "7 of 7"])
def test_the_two_numbers_of_a_looks_phrase_are_the_looks_k_and_m_in_that_order(slots: str) -> None:
    assert TOTAL["text"].count("3 of 7 looks") == 1  # the looks k is 3 and the looks m is 7

    found = unmet(
        TOTAL,
        text=TOTAL["text"].replace("3 of 7 looks", f"{slots} looks"),
        ok=False,
        why="D8 range phrase form",
    )

    assert found is None


# A sentence that writes `mix effect` or `rate effect` is about one, whatever it cites: it cites
# both effects of a split as a sentence that quotes one does (here it cites none), and the words of
# D10 are refused in it. The brief's own words are not the sentence's.
NO_EFFECT = "The change of -2.08 pp in D1 retention of installs {}."
WRITES = {
    "a mix effect": ("is a mix effect", "D10 both effects"),
    "a rate effect": ("is a rate effect", "D10 both effects"),
    "plural and capitals": ("has two Mix Effects", "D10 both effects"),
    "a word of the list": ("is purely a Rate Effect", "D10 refused phrase"),
    "a word of the list, plural": ("shows purely rate effects", "D10 refused phrase"),
}


@pytest.mark.parametrize("name", WRITES)
def test_a_sentence_that_writes_a_mix_or_a_rate_effect_is_read_as_if_it_quoted_one(
    name: str,
) -> None:
    words, phrase = WRITES[name]
    row = met("D10")
    cites = [cite for cite in row["cites"] if "_effect_pp" not in cite]

    found = unmet(row, text=NO_EFFECT.format(words), cites=cites, ok=False, why=phrase)

    assert found is None


def test_the_words_of_the_brief_that_a_premise_sentence_quotes_are_not_its_own(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    row = next(
        r for r in ROWS.values() if r["ok"] and r["text"].startswith('The brief asks "is it')
    )
    case = fixture("case")
    brief = next(e for e in case.ledger if e.location == "paragraph 2")
    asks = Put(location="paragraph 2", text=brief.text.replace("is it real", "is it a mix effect"))
    monkeypatch.setitem(LEDGER, "asks_mix", LedgerRecipe(put=(asks,)))

    text = row["text"].replace("is it real", "is it a mix effect")

    found = unmet(row, fixture="asks_mix", text=text)

    assert found is None


def test_the_prompt_teaches_the_age_the_definition_and_the_two_effects() -> None:
    case = fixture("case")

    system = build_request(case.ledger, case.gates, case.closed).system

    for fragment in (
        "a sentence about a retention metric declares its age and cites the definition entry",
        "write the age as D<N>, never N-day",
        "cites both effects of one split, names the dimension and says marginal",
        "although the rate rose in both <noun>",
        "the installs statement, or says that the installs were not read",
    ):
        assert fragment in system
