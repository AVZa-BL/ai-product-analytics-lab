"""Pins what the rest of the suite left unpinned in gates.py: the range view of a run in which no
entry says the range, the reading of conditions 2 and 7 of a gate line at the cases the other gate
tests do not reach, and the source that `gate.rival` names when a rival has one."""

from __future__ import annotations

import pytest

from analyst_iv_diagnose import tables
from analyst_iv_diagnose.gates import compute_gates
from analyst_iv_diagnose.locations import make
from tests.test_gate_actions import without_range
from tests.test_gate_states import (
    FAILED_CHECK,
    PUSH,
    M,
    gate_of,
    gates_with,
    numbered,
    put,
    row_run,
)
from tests.test_log_pipeline import case

BASE_BEYOND_ALL = put(make("range", metric=M, win="W0", seg="all", stat="position"), "beyond_all")
INSTALLS_UP = put(
    make("installs", win="W1", dim="platform", seg="platform=iOS", stat="change_pct"), "15.00"
)


def test_a_range_that_no_entry_says_has_no_history_and_no_unusual_base() -> None:
    """diagnosis.json writes this view: n 0 (printed in condition 2) and no unusual base window."""
    prepared = case()
    gates = compute_gates(
        without_range(prepared.ledger), header=prepared.header, events=(), has_brief=False
    )
    assert (gates.range.n, gates.range.base_window_unusual) == (0, False)


@pytest.mark.parametrize(
    ("puts", "number", "ending"),
    [
        pytest.param([BASE_BEYOND_ALL], 2, "(base_window_unusual)", id="an-unusual-base-window"),
        pytest.param([FAILED_CHECK], 7, "rival acquisition: not read", id="no-rival-read"),
        # a rival whose installs rose is refused: nothing follows it, no sentence is asked for it
        pytest.param(
            [INSTALLS_UP],
            7,
            "does_not_fit (iOS installs +15.00%)",
            id="a-refused-rival-needs-no-sentence",
        ),
    ],
)
def test_the_gate_line_of_ev5_ends_its_condition_with_this(puts, number, ending) -> None:
    lines = tables.gate_line(gates_with(*puts), "ev5", final=False)
    assert numbered(lines, number).endswith(ending)


def test_a_rival_with_one_source_names_it_alone(tmp_path) -> None:
    rival = gate_of(row_run(tmp_path, PUSH).gates, "ev5").rival
    assert rival.endswith("read_source of marketing_calendar")
