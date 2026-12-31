"""The fits that read the headline movement: the entries the installs fit reads, what the installs
fit and the contrast decide on a movement of no sign (a headline that rounds to `0.00`) or of a
unit of points, and a rate fit whose movement is withheld. Entries are written here, as in
test_gate_states_retention.py.
"""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.hypotheses import fit
from analyst_iv_diagnose.locations import family_of, make, parse
from tests.test_gate_states_retention import (
    IOS,
    NEW,
    RATE,
    M,
    contrast,
    installs_rows,
    ledger_of,
    movement,
    read,
    retention_table,
)


def test_the_installs_fit_reads_the_movement_then_the_installs_change_then_its_timing():
    ledger = ledger_of(*installs_rows("-49.40", days=("2026-11-23", "7")))
    ids = {(family_of(e.location), parse(e.location).keys["stat"]): e.id for e in ledger}

    result = fit(ledger, NEW, scope=IOS, event=None, headline_kind="additive")

    assert result.reads == tuple(
        ids[key]
        for key in [
            ("movement", "change_pct"),
            ("installs", "change_pct"),
            ("installs", "first_day_below_base"),
            ("installs", "days_below_base"),
            ("window", "length_days"),
        ]
    )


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


def test_a_contrast_is_cannot_say_against_a_movement_with_no_sign():
    rows = [movement("0.00"), *retention_table(IOS), *contrast("0.030000", "0.010000", "0.050000")]

    result = read(RATE, *rows)

    assert result.state == "cannot_say"


def test_a_rate_is_cannot_say_when_the_movement_of_the_headline_is_withheld():
    result = read(RATE, movement(""), *retention_table(IOS), event=None)

    assert result.state == "cannot_say"
