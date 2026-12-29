"""The slots of the contrast frame, the installs clause (D13), the words of D10 and the retention
words of the prompt.

The rows of the contract that the case and its variants can type are in tests/data/rules and are
run by test_rules.py, and the refused forms of the word lists by test_each_form.py. Here are the
rules that the rows do not reach: each slot of the contrast frame read against its entry, the
installs clause of the filter read against what the ledger holds, the three words of a shift in
the mix, and the two forms of D10 that need an entry of the case to read otherwise (a reversal that
reads no, a share that did not rise).
A case changes one thing of a row that is met, on the fixture its row names, and asserts the phrase
that starts the problem line, which is what a row of the rules asserts.
"""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose.draft import build_request
from analyst_iv_diagnose.verify_binding import check_binding
from tests.recipes import LEDGER, LedgerRecipe, Put, Where, apply
from tests.rules_harness import fixture, load_rows, refusal, run, typed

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
