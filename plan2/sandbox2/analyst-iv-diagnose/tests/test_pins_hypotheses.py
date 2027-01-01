"""Pins the fits that read the headline movement, which the rest of the suite left unpinned: the
entry the net change is read from, the sign of a movement that is small, in points or zero, the
entries a fit names as read, and a rate fit whose entries are missing."""

from __future__ import annotations

from datetime import date

import pytest

from analyst_iv_diagnose.hypotheses import fit, rivals
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.readers.changelog import Event, Scope
from tests.test_gate_states_retention import (
    IOS,
    NEW,
    RATE,
    TOO_FEW,
    M,
    contrast,
    installs_rows,
    ledger_of,
    movement,
    read,
    retention_table,
    segment_rows,
    term_rows,
)
from tests.test_lifecycle_pipeline import new_players_fit


def test_acquisition_is_read_in_the_scope_of_an_event_that_has_no_relation():
    """An event with no cell in the breakdown still has the installs of its scope read."""
    event = Event(
        id="ev9",
        start=date(2026, 11, 20),
        end=date(2026, 11, 20),
        end_given=False,
        kind="release",
        scope=Scope(pairs=(("platform", "iOS"),)),
        rollout_share=None,
        text="iOS 3.4: a new tutorial",
        name="iOS 3.4",
    )
    ledger = ledger_of(*installs_rows("-49.40"))  # the headline fell, the installs of iOS with it

    found = [(r.ev, r.fit.state, r.fit.unread) for r in rivals(ledger, event, (event,))]

    assert found == [("acquisition", "fits", None)]


@pytest.mark.parametrize(
    ("stat", "net", "installs", "state"),
    [
        pytest.param(
            "change", "10468.9", "-49.40", "does_not_fit", id="a-headline-with-no-percent"
        ),
        pytest.param("change_pp", "-0.020846", "-10.00", "fits", id="a-movement-in-points"),
    ],
)
def test_the_installs_fit_the_sign_of_the_movement_whichever_entry_and_unit_it_has(
    stat, net, installs, state
):
    headline = (make("movement", metric=M, win="W1", seg="all", stat=stat), net)

    result = read(NEW, headline, *installs_rows(installs)[1:], event=None)

    assert result.state == state


def test_new_players_move_with_a_headline_that_moved_by_less_than_one_percent():
    """One new player more of ten, against a rise of 0.50%: the sign decides, not its product."""
    _, found = new_players_fit((11, 10, "10.00"), movement="0.50")

    assert (found.state, found.unread) == ("fits", None)


@pytest.mark.parametrize(
    ("predicts", "rows", "options", "state"),
    [
        pytest.param(
            NEW, installs_rows("-49.40", net="0.00"), {"event": None}, "does_not_fit", id="installs"
        ),
        pytest.param(
            RATE,
            [movement("0.00"), *retention_table(IOS), *contrast("0.03", "0.01", "0.05")],
            {},
            "cannot_say",
            id="contrast",
        ),
        pytest.param(
            RATE,
            term_rows("0.002000", net="0.000000"),
            {"event": None, "kind": "retention"},
            "does_not_fit",
            id="rate-term",
        ),
    ],
)
def test_a_headline_that_did_not_move_has_no_sign_for_a_fit_to_share(
    predicts, rows, options, state
):
    assert read(predicts, *rows, **options).state == state


@pytest.mark.parametrize(
    ("predicts", "kind", "rows", "keys"),
    [
        pytest.param(
            NEW,
            "additive",
            installs_rows("-49.40", days=("2026-11-23", "7")),
            [
                ("movement", "change_pct"),
                ("installs", "change_pct"),
                ("installs", "first_day_below_base"),
                ("installs", "days_below_base"),
                ("window", "length_days"),
            ],
            id="installs",
        ),
        pytest.param(
            RATE,
            "retention",
            term_rows("-0.002000"),
            [("movement", "change_pp"), ("split", "rate_term_pp")],
            id="rate-term",
        ),
    ],
)
def test_a_fit_names_the_entries_it_read_in_the_order_it_read_them(predicts, kind, rows, keys):
    ledger = ledger_of(*rows)
    ids = {(family_of(e.location), parse(e.location).keys["stat"]): e.id for e in ledger}

    result = fit(ledger, predicts, scope=IOS, event=None, headline_kind=kind)

    assert result.reads == tuple(ids[key] for key in keys)


INTERVAL = {"newcombe_low", "newcombe_high", "interval_level"}


@pytest.mark.parametrize(
    "rows",
    [
        pytest.param([movement(""), *retention_table(IOS)], id="the-movement-is-withheld"),
        pytest.param(
            [  # installs in the current window only: a rate change of 0, a cell, no interval
                row
                for row in segment_rows("0.000000", "-0.010000", "0.010000")
                if parse(row[0]).keys["stat"] not in INTERVAL
            ],
            id="a-cell-with-no-interval",
        ),
    ],
)
def test_the_rate_of_a_segment_is_cannot_say_when_an_entry_it_reads_is_missing(rows):
    result = read(RATE, *rows, event=None)

    assert (result.state, result.unread) == ("cannot_say", TOO_FEW)
