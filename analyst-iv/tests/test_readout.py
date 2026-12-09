import json

from analyst_iv.cli import main
from analyst_iv.ledger import Ledger
from analyst_iv.proposers import ReplayProposer
from analyst_iv.readout import run_readout
from analyst_iv.referee_bridge import ledger_from_report, run_referee

AS_OF = "2026-06-30T00:00:00Z"


def good_draft(fixture_dir, spec_path):
    ledger = Ledger()
    ledger_from_report(run_referee(spec_path, fixture_dir, "hybrid_offer_page", AS_OF), ledger)
    eid = lambda key: ledger.by_key(key)[0].id  # noqa: E731
    row = lambda section, text, key, **x: {  # noqa: E731
        "section": section,
        "text": text,
        "cites": [eid(key)],
        "kind": x.get("kind"),
        "test": x.get("test"),
        "action": x.get("action"),
    }
    return {
        "sentences": [
            row(
                "observations",
                "RES-001 flags a sample ratio mismatch between the arms.",
                "finding.blocker.RES-001",
            ),
            row("observations", "Control was assigned 997 players.", "assigned.control"),
            row(
                "observations",
                "RES-002 flags fewer players than the registered sample size.",
                "finding.blocker.RES-002",
            ),
            row(
                "reasons",
                "The arms are not the size the allocation promised.",
                "finding.blocker.RES-001",
                kind="supported",
            ),
            row(
                "conclusions",
                "The comparison is invalid, so no effect is reported.",
                "referee.verdict",
            ),
            row(
                "recommendations",
                "Hold the readout until the assignment counts are explained.",
                "referee.verdict",
                action="hold",
            ),
        ]
    }


def test_end_to_end_on_the_planted_fixture(fixture_dir, spec_path, tmp_path):
    result = run_readout(
        data_dir=fixture_dir,
        experiment_id="hybrid_offer_page",
        out_dir=tmp_path,
        proposer=ReplayProposer({"draft": [good_draft(fixture_dir, spec_path)]}),
        spec_path=spec_path,
        as_of=AS_OF,
    )
    assert (result.status, result.exit_code) == ("ok", 0)
    assert "invalid" in (tmp_path / "readout.md").read_text(encoding="utf-8")
    data = json.loads((tmp_path / "readout.json").read_text(encoding="utf-8"))
    assert data["status"] == "ok" and data["referee_verdict"] == "invalid"
    assert {s["section"] for s in data["sentences"]} == {
        "observations",
        "reasons",
        "conclusions",
        "recommendations",
    }


def test_a_ship_recommendation_against_an_invalid_verdict_is_dropped(
    fixture_dir, spec_path, tmp_path
):
    draft = good_draft(fixture_dir, spec_path)
    draft["sentences"].append(
        {
            "section": "recommendations",
            "text": "Ship the variant.",
            "cites": ["E1"],
            "kind": None,
            "test": None,
            "action": "ship",
        }
    )
    result = run_readout(
        data_dir=fixture_dir,
        experiment_id="hybrid_offer_page",
        out_dir=tmp_path,
        proposer=ReplayProposer({"draft": [draft] * 3}),
        spec_path=spec_path,
        as_of=AS_OF,
    )
    assert (result.status, result.exit_code) == ("partial", 1)
    assert result.report["dropped"][0]["text"] == "Ship the variant."


def test_cli_replay_run(fixture_dir, spec_path, tmp_path):
    replay = tmp_path / "replay.json"
    replay.write_text(json.dumps({"draft": [good_draft(fixture_dir, spec_path)]}), encoding="utf-8")
    code = main(
        [
            "readout",
            "--data",
            str(fixture_dir),
            "--experiment-id",
            "hybrid_offer_page",
            "--spec",
            str(spec_path),
            "--as-of",
            AS_OF,
            "--replay",
            str(replay),
            "--out",
            str(tmp_path / "out"),
        ]
    )
    assert code == 0 and (tmp_path / "out" / "readout.md").exists()


def test_referee_refusal_is_exit_two_and_writes_no_report(spec_path, tmp_path):
    result = run_readout(
        data_dir=tmp_path,
        experiment_id="x",
        out_dir=tmp_path / "o",
        proposer=ReplayProposer({}),
        spec_path=spec_path,
    )
    assert (result.status, result.exit_code) == ("needs_answers", 2)
    assert not (tmp_path / "o" / "readout.md").exists()
