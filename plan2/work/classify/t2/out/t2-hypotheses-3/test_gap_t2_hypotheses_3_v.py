"""The rate fits of a segment at the edges the cases of test_gate_states_retention do not reach.

The entries are written here as in test_gate_states_retention, whose helpers are reused.
"""

from __future__ import annotations

from analyst_iv_diagnose.hypotheses import fit
from analyst_iv_diagnose.locations import parse
from tests.test_gate_states_retention import (
    IOS,
    RATE,
    TOO_FEW,
    ledger_of,
    read,
    segment_rows,
    term_rows,
)


def test_a_segment_with_a_rate_change_and_a_state_but_no_interval_is_cannot_say():
    """A segment with no installs in the base window has a rate change of 0 and a cell with a
    state, and the cell has no Newcombe interval: the fit refuses, it does not read the interval."""
    interval = {"newcombe_low", "newcombe_high", "interval_level"}
    rows = [
        row
        for row in segment_rows("0.000000", "-0.010000", "0.010000")
        if parse(row[0]).keys["stat"] not in interval
    ]

    result = read(RATE, *rows, event=None)

    assert (result.state, result.unread) == ("cannot_say", TOO_FEW)


def test_the_rate_term_of_a_headline_that_did_not_move_is_not_of_its_sign_and_names_what_it_read():
    """A net change of 0 has no sign to share: the term does not fit it, whatever the term is, and
    the fit names the movement and the term, in that order."""
    ledger = ledger_of(*term_rows("0.002000", net="0.000000"))

    result = fit(ledger, RATE, scope=IOS, event=None, headline_kind="retention")

    assert result.state == "does_not_fit"
    assert result.reads == tuple(entry.id for entry in ledger)
