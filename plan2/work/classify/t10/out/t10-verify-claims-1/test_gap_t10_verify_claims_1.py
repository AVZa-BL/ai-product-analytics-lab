"""Gaps of the words check (check 4), found by mutation: the `K of M looks exceeded` phrase, the
absence forms and `distinguishable from sampling noise`, each read at an edge that no other test
reaches.

A sentence is built from the helpers and rows of the neighbouring test files, with one thing
changed, and each case asserts the phrase that starts the problem line, as the rows of the rules
do.
"""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.verify_claims import check_claims
from tests.rules_harness import fixture, typed
from tests.test_event_frames import CAVEAT, WHERE, candidates, claims
from tests.test_retention_words import CONTRAST, IN_WORDS, STEM, TOTAL
from tests.test_verify_claims import FORM, LOOKS_K, RANGE, put, refused, said


def lines(row: dict[str, Any], held: Ledger | None = None, **change: Any) -> list[str]:
    """The lines of check 4 for the row's sentence with these fields changed, on the ledger of its
    fixture (or on `held`, which keeps its ids)."""
    row = {**row, **change}
    fx = fixture(row["fixture"])
    found = check_claims(typed(row), fx.ledger if held is None else held, fx.closed, fx.gates)
    return [f"{p.code} {p.message}" for p in found]


def test_a_looks_phrase_needs_the_m_entry_as_well_as_the_k_entry() -> None:
    """The `k` entry alone does not let `K of M looks exceeded` stand without a range entry."""
    assert refused(said("3 of 7 looks exceeded.", (LOOKS_K,), **RANGE), FORM)


def test_an_absence_form_reads_only_the_onset_day_count_of_the_candidates_it_cites() -> None:
    """Another count of the candidates, cited beside a 0 of the onset day, does not refuse it."""
    text = "No listed event is dated on 2026-11-23, the onset of iOS daily active players."
    cites = [candidates("n_on_onset_day"), candidates("n_in_L"), CAVEAT]  # the count in L is 2

    found = claims(text, cites, zero=0, **WHERE)

    assert not refused(found, "D13 absence form")


@pytest.mark.parametrize(
    ("wording", "is_refused"),
    [("is distinguishable", True), ("is not distinguishable", False)],
    ids=["the wording against an interval that holds 0", "the negation against it"],
)
def test_an_interval_that_ends_at_0_as_printed_holds_0(wording: str, is_refused: bool) -> None:
    """An end printed 0.000000 leaves 0 in the interval, as the gates read it."""
    high = next(c for c in TOTAL["cites"] if 'stat="newcombe_high"' in c)
    ended = put(fixture("case").ledger, high, "0.000000", 0.0)  # from -3.92 pp to 0.00 pp
    text = TOTAL["text"].replace("is distinguishable", wording)

    found = lines(TOTAL, ended, text=text)

    assert refused(found, IN_WORDS) is is_refused


def test_a_withheld_low_end_beside_a_held_high_end_of_another_window_says_nothing() -> None:
    """A failed partial-window check withholds the retention entries of W1 and not those of W0."""
    case = fixture("retention6w")
    held = case.ledger.withhold(
        [
            entry.id
            for entry in case.ledger
            if family_of(entry.location) == "retention"
            and parse(entry.location).keys.get("win") == "W1"
        ]
    )
    cites = [  # the low end of W1 (withheld) and the high end of W0 (held)
        c.replace('win="W1"', 'win="W0"') if c.endswith('stat="newcombe_high"') else c
        for c in TOTAL["cites"]
    ]
    text = TOTAL["text"].replace("3 of 7", "5 of 10")

    found = lines(TOTAL, held, fixture="retention6w", text=text, cites=cites)

    assert not refused(found, IN_WORDS)


@pytest.mark.parametrize(
    ("between", "is_refused"),
    [("in the", True), ("in the table", False)],
    ids=["the negator is the third word before", "the negator is the fourth word before"],
)
def test_a_negator_is_read_within_three_words_before_the_phrase_and_no_further(
    between: str, is_refused: bool
) -> None:
    """`never` stands in the three words before `distinguishable`, or one word further back."""
    text = TOTAL["text"].replace("is distinguishable", f"is never {between} distinguishable")

    found = lines(TOTAL, text=text)

    assert refused(found, IN_WORDS) is is_refused


def test_a_sentence_that_cites_a_contrast_and_no_retention_entry_is_read_for_the_stem() -> None:
    """A word of the stem `distinguish` stands in no sentence that cites a contrast entry."""
    cites = [c for c in CONTRAST["cites"] if not c.startswith("retention|")]
    text = CONTRAST["text"].replace("before.", "before, which distinguishes the two.")

    found = lines(CONTRAST, text=text, cites=cites)

    assert refused(found, IN_WORDS + STEM)


def test_distinguishable_from_sampling_noise_is_refused_beside_a_contrast() -> None:
    """The interval of a contrast is its own: the phrase stands in no sentence that cites one."""
    cites = [*TOTAL["cites"], next(c for c in CONTRAST["cites"] if c.startswith("contrast|"))]
    text = TOTAL["text"].replace("3 of 7", "5 of 10")  # the looks of the retention6w run

    found = lines(TOTAL, fixture="retention6w", text=text, cites=cites)

    assert refused(found, IN_WORDS)


def test_a_sentence_of_binomial_noise_only_names_that_phrase_as_its_fault() -> None:
    """Without the words `distinguishable`, the line opens with `binomial noise only`."""
    cites = [c for c in TOTAL["cites"] if "newcombe" not in c and "looks" not in c]
    text = (
        "The change of -2.08 pp in D1 retention of installs has a Newcombe interval of -3.92 to "
        "-0.24 pp at the 95% level (binomial noise only)."
    )

    found = lines(TOTAL, text=text, cites=cites)

    assert refused(found, "D19 binomial noise only: it needs ")
