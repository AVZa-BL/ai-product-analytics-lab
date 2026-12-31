"""The range view of a run in which no entry says the headline's range."""

from dataclasses import asdict

from analyst_iv_diagnose.gates import compute_gates
from tests.test_gate_actions import without_range
from tests.test_log_pipeline import case


def test_a_range_that_no_entry_says_has_no_history_and_no_unusual_base():
    """The view that diagnosis.json writes says n 0 and a base window that is not unusual."""
    prepared = case()

    gates = compute_gates(
        without_range(prepared.ledger), header=prepared.header, events=(), has_brief=False
    )

    assert asdict(gates.range) == {
        "position": "cannot_be_judged",
        "n": 0,
        "p_min": None,
        "base_position": "cannot_be_judged",
        "base_window_unusual": False,
    }
