import sys

import pytest

from analyst_iv.ledger import Ledger
from analyst_iv.referee_bridge import (
    RefereeFailed,
    RefereeRefused,
    ledger_from_report,
    run_referee,
)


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


@pytest.mark.parametrize("flag", ["-h", "--help"])
def test_a_dash_led_id_or_folder_is_data_not_an_option(fixture_dir, spec_path, tmp_path,
                                                       monkeypatch, flag):
    with pytest.raises(RefereeRefused):
        run_referee(spec_path, fixture_dir, flag)
    monkeypatch.chdir(tmp_path)
    with pytest.raises(RefereeRefused):
        run_referee(spec_path, flag, "hybrid_offer_page")


def test_refusal_keeps_its_lines_and_an_internal_failure_is_fixed_text(
    spec_path, tmp_path, monkeypatch
):
    with pytest.raises(RefereeRefused) as refused:
        run_referee(spec_path, tmp_path, "hybrid_offer_page")
    assert refused.value.lines and all(refused.value.lines)

    def crash(argv):
        print("Traceback secret-token", file=sys.stderr)
        return 3

    monkeypatch.setattr("analyst_iv.referee_bridge.referee_main", crash)
    with pytest.raises(RefereeFailed) as failed:
        run_referee(spec_path, tmp_path, "x")
    assert "secret-token" not in str(failed.value)


def _report(verdict):
    return {
        "verdict": verdict, "counts": {"blocker": 1, "warning": 0, "info": 0},
        "findings": [{"rule_id": "RES-002", "severity": "blocker", "title": "t"}],
        "population": {"assigned": {"control": 5, "b": 5}, "analysed": {"control": 5, "b": 5}},
        "effect": {"readable": True, "metric": "m", "arms": [{"arm": "b", "difference": 0.4}]},
    }


@pytest.mark.parametrize(("verdict", "published"), [("invalid", False), ("caution", True)])
def test_an_invalid_verdict_publishes_no_effect_whatever_its_cause(verdict, published):
    ledger = Ledger()
    ledger_from_report(_report(verdict), ledger)
    assert bool(ledger.by_key("effect.b.difference")) is published
    assert ledger.by_key("effect.readable")[0].value is published
