import pytest

from analyst_iv.ledger import Ledger
from analyst_iv.referee_bridge import RefereeRefused, ledger_from_report, run_referee


def test_the_planted_problems_reach_the_ledger_and_no_effect_is_published(fixture_dir, spec_path):
    report = run_referee(spec_path, fixture_dir, "hybrid_offer_page", "2026-06-30T00:00:00Z")
    ledger = Ledger()
    ledger_from_report(report, ledger)

    def value(key):
        return ledger.by_key(key)[0].value

    assert value("referee.verdict") == "invalid"
    assert value("assigned.control") == 997 and value("n_arms") == 3
    blockers = {e.key for e in ledger if e.key.startswith("finding.blocker.")}
    assert blockers == {"finding.blocker.RES-001", "finding.blocker.RES-002"}  # Task 9 cites both
    assert value("effect.readable") is False
    assert not [e for e in ledger if e.key.startswith("effect.") and e.key != "effect.readable"]
    assert {e.trust for e in ledger} == {"computed"}


def test_referee_refusing_the_data_stops_the_run(spec_path, tmp_path):
    with pytest.raises(RefereeRefused, match="experiment"):
        run_referee(spec_path, tmp_path, "hybrid_offer_page")
