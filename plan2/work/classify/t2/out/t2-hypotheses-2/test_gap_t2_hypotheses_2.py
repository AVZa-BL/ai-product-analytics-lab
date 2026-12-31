"""The fits that read the headline movement: what the installs fit and the contrast decide on a
movement of no size or no sign, and the entries a fit reads. Entries are written here, as in
test_gate_states_retention.py.
"""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.hypotheses import fit
from analyst_iv_diagnose.locations import family_of, make, parse
from tests.test_gate_states_retention import (
    IOS,
    NEW,
    NO_ZERO,
    RATE,
    TOO_FEW,
    M,
    contrast,
    installs_rows,
    ledger_of,
    movement,
    read,
    retention_table,
)


@pytest.mark.parametrize(
    ("rows", "reads"),
    [
        pytest.param(
            installs_rows("-49.40", days=("2026-11-23", "7")),
            [
                ("movement", "change_pct"),
                ("installs", "change_pct"),
                ("installs", "first_day_below_base"),
                ("installs", "days_below_base"),
                ("window", "length_days"),
            ],
            id="a-fit-with-its-timing",
        ),
        pytest.param(
            installs_rows("-9.99"),
            [("movement", "change_pct"), ("installs", "change_pct")],
            id="under-the-move-floor",
        ),
    ],
)
def test_the_installs_fit_reads_the_movement_then_the_installs_change_then_its_timing(rows, reads):
    ledger = ledger_of(*rows)
    ids = {(family_of(e.location), parse(e.location).keys["stat"]): e.id for e in ledger}

    result = fit(ledger, NEW, scope=IOS, event=None, headline_kind="additive")

    assert result.reads == tuple(ids[key] for key in reads)


@pytest.mark.parametrize(
    ("stat", "net", "installs", "state"),
    [
        pytest.param("change_pct", "0.00", "-49.40", "does_not_fit", id="no-movement-no-sign"),
        pytest.param("change_pp", "-0.020846", "-10.00", "fits", id="a-movement-in-points"),
    ],
)
def test_the_installs_fit_the_sign_of_the_movement_whatever_its_size_or_unit(
    stat, net, installs, state
):
    headline = (make("movement", metric=M, win="W1", seg="all", stat=stat), net)

    result = read(NEW, headline, *installs_rows(installs)[1:], event=None)

    assert result.state == state


@pytest.mark.parametrize(
    ("net", "change", "low", "high"),
    [
        pytest.param("0.00", "0.030000", "0.010000", "0.050000", id="no-movement"),
        pytest.param("-7.99", "0.000000", "-0.010000", "0.010000", id="no-change-of-the-rate"),
    ],
)
def test_a_contrast_or_a_movement_with_no_sign_is_neither_the_same_sign_nor_the_opposite(
    net, change, low, high
):
    result = read(RATE, movement(net), *retention_table(IOS), *contrast(change, low, high))

    assert (result.state, result.unread) == ("cannot_say", NO_ZERO)


def test_a_rate_is_cannot_say_when_the_movement_of_the_headline_is_withheld():
    result = read(RATE, movement(""), *retention_table(IOS), event=None)

    assert (result.state, result.unread) == ("cannot_say", TOO_FEW)
