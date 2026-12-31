"""A gap that mutation of `tables.gate_line` found: a condition that reads nothing."""

from __future__ import annotations

from analyst_iv_diagnose import tables
from tests.test_gate_states import numbered, row_run


def test_a_condition_that_reads_nothing_prints_its_state_alone(tmp_path):
    """A tracking change has no prediction to fit but `none`, which is never read, so condition 6
    has no reading: the line holds its state and no `; ` after it."""
    gates = row_run(tmp_path, "2026-11-20,,tracking_change,all,,SDK rename: events renamed").gates

    lines = tables.gate_line(gates, "ev7", final=False)

    assert numbered(lines, 6) == "  6 pass"
