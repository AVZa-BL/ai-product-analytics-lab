"""Readings of the gate line that the other gate tests leave unsaid: condition 1 when no check is
left unchecked, condition 2 beside an unusual base window, condition 7 when no rival is read or
when the rival's prediction is refused, and a rival that has one source. File set A, as in
test_gate_states."""

from __future__ import annotations

import pytest

from analyst_iv_diagnose import tables
from analyst_iv_diagnose.locations import make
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

PASSED = [
    put(make("check", name=name, stat="state"), "passed")
    for name in (
        "partial_window",
        "late_arriving_data",
        "definition_or_tracking_change",
        "players_tie_out",
    )
]
BASE_BEYOND_ALL = put(make("range", metric=M, win="W0", seg="all", stat="position"), "beyond_all")
INSTALLS_UP = put(
    make("installs", win="W1", dim="platform", seg="platform=iOS", stat="change_pct"), "15.00"
)


@pytest.mark.parametrize(
    ("puts", "number", "reading"),
    [
        pytest.param(PASSED, 1, "  1 pass", id="no-check-left-to-name"),
        pytest.param(
            [BASE_BEYOND_ALL],
            2,
            "  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window beyond_all"
            " (base_window_unusual)",
            id="an-unusual-base-window",
        ),
        pytest.param(
            [FAILED_CHECK], 7, "  7 order; rival acquisition: not read", id="no-rival-read"
        ),
        pytest.param(
            [INSTALLS_UP],
            7,
            "  7 order; rival acquisition: new_players_move_with_movement does_not_fit"
            " (iOS installs +15.00%)",
            id="a-refused-rival-needs-no-sentence",
        ),
    ],
)
def test_the_gate_line_reads_these_conditions_of_ev5(puts, number, reading):
    lines = tables.gate_line(gates_with(*puts), "ev5", final=False)

    assert numbered(lines, number) == reading


def test_a_rival_with_one_source_names_it_alone(tmp_path):
    rival = gate_of(row_run(tmp_path, PUSH).gates, "ev5").rival

    assert rival.endswith(
        "ev7 (campaign): new_players_move_with_movement cannot_say (new players were not read);"
        " discharged only by a read_source of marketing_calendar"
    )
