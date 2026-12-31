"""The rate fits of a segment: what a part-read cell says, and what a rate term reads and decides.

The entries are written here as in test_gate_states_retention, whose helpers are reused.
"""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.hypotheses import fit
from analyst_iv_diagnose.locations import parse
from tests.test_gate_states_retention import (
    IOS,
    RATE,
    SAME_SIGN,
    TOO_FEW,
    ledger_of,
    read,
    segment_rows,
    term_rows,
)


@pytest.mark.parametrize(
    "unread_stat",
    ["rate_change_pp", "cell_state", "newcombe_low", "newcombe_high", "interval_level"],
)
def test_a_segment_with_one_figure_of_its_rate_fit_unread_is_cannot_say(unread_stat):
    """A cell that has no interval (or a split with no rate change) is read as cannot_say."""
    rows = [
        row
        for row in segment_rows("0.015096", "-0.015362", "0.045641")
        if parse(row[0]).keys["stat"] != unread_stat
    ]

    result = read(RATE, *rows, event=None)

    assert (result.state, result.unread) == ("cannot_say", TOO_FEW)


@pytest.mark.parametrize(
    ("net", "term", "state"),
    [
        pytest.param("-0.020000", "-0.002000", SAME_SIGN, id="same-sign"),
        pytest.param("-0.020000", "0.002000", "does_not_fit", id="opposite-sign"),
        pytest.param("-0.020000", "-0.001999", "cannot_say", id="under-the-floor"),
        pytest.param("0.000000", "0.002000", "does_not_fit", id="a-zero-movement-has-no-sign"),
    ],
)
def test_a_rate_term_reads_the_movement_and_the_term_and_a_zero_movement_is_not_the_same_sign(
    net, term, state
):
    """The fit names both entries it read, and a movement of 0 is not of the sign of any term."""
    ledger = ledger_of(*term_rows(term, net))

    result = fit(ledger, RATE, scope=IOS, event=None, headline_kind="retention")

    assert result.state == state
    assert result.reads == tuple(entry.id for entry in ledger)  # the movement, then the term
