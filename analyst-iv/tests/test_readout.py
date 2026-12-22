import json

import pytest

from analyst_iv.cli import main
from analyst_iv.documents import Document
from analyst_iv.draft import DraftResult
from analyst_iv.ledger import Ledger
from analyst_iv.proposers import ProposerError, ReplayProposer, Response
from analyst_iv.readout import run_readout
from analyst_iv.referee_bridge import ledger_from_report, run_referee
from analyst_iv.report import build_report, render_markdown
from analyst_iv.verify import Sentence

AS_OF = "2026-06-30T00:00:00Z"


def good_draft(fixture_dir, spec_path):
    ledger = Ledger()
    ledger_from_report(run_referee(spec_path, fixture_dir, "hybrid_offer_page", AS_OF), ledger)
    eid = lambda key: ledger.by_key(key)[0].id  # noqa: E731
    row = lambda section, text, key, **x: {  # noqa: E731
        "section": section, "text": text, "cites": [eid(key)],
        "kind": x.get("kind"), "test": x.get("test"), "action": x.get("action"),
    }
    return {"sentences": [
        row("observations", "RES-001 flags a sample ratio mismatch between the arms.",
            "finding.blocker.RES-001"),
        row("observations", "Control was assigned 997 players.", "assigned.control"),
        row("observations", "RES-002 flags fewer players than the registered sample size.",
            "finding.blocker.RES-002"),
        row("reasons", "The arms are not the size the allocation promised.",
            "finding.blocker.RES-001", kind="supported"),
        row("conclusions", "The comparison is invalid, so no effect is reported.",
            "referee.verdict"),
        row("recommendations", "Hold the readout until the assignment counts are explained.",
            "referee.verdict", action="hold"),
    ]}


def run(fixture_dir, spec_path, tmp_path, proposer, **extra):
    return run_readout(data_dir=fixture_dir, experiment_id="hybrid_offer_page", out_dir=tmp_path,
                       proposer=proposer, spec_path=spec_path, as_of=AS_OF, **extra)


def test_end_to_end_on_the_planted_fixture(fixture_dir, spec_path, tmp_path):
    result = run(fixture_dir, spec_path, tmp_path,
                 ReplayProposer({"draft": [good_draft(fixture_dir, spec_path)]}))
    assert (result.status, result.exit_code) == ("ok", 0)
    assert "invalid" in (tmp_path / "readout.md").read_text(encoding="utf-8")
    data = json.loads((tmp_path / "readout.json").read_text(encoding="utf-8"))
    assert data["status"] == "ok" and data["referee_verdict"] == "invalid"
    assert {s["section"] for s in data["sentences"]} == {
        "observations", "reasons", "conclusions", "recommendations"}


def test_a_ship_recommendation_against_an_invalid_verdict_is_dropped(
    fixture_dir, spec_path, tmp_path
):
    draft = good_draft(fixture_dir, spec_path)
    draft["sentences"].append({"section": "recommendations", "text": "Ship the variant.",
                               "cites": ["E1"], "kind": None, "test": None, "action": "ship"})
    result = run(fixture_dir, spec_path, tmp_path, ReplayProposer({"draft": [draft] * 3}))
    assert (result.status, result.exit_code) == ("partial", 1)
    assert result.report["dropped"][0]["text"] == "Ship the variant."
    data = json.loads((tmp_path / "readout.json").read_text(encoding="utf-8"))
    assert data["dropped"][0]["problems"]


def test_an_uncovered_blocker_is_partial_and_written_down(fixture_dir, spec_path, tmp_path):
    draft = good_draft(fixture_dir, spec_path)
    draft["sentences"] = [s for s in draft["sentences"] if "RES-002" not in s["text"]]
    result = run(fixture_dir, spec_path, tmp_path, ReplayProposer({"draft": [draft] * 3}))
    assert (result.status, result.exit_code) == ("partial", 1)
    data = json.loads((tmp_path / "readout.json").read_text(encoding="utf-8"))
    assert data["uncovered_blockers"] == ["RES-002"]
    assert "RES-002" in (tmp_path / "readout.md").read_text(encoding="utf-8")


def test_cli_replay_run(fixture_dir, spec_path, tmp_path):
    replay = tmp_path / "replay.json"
    replay.write_text(json.dumps({"draft": [good_draft(fixture_dir, spec_path)]}), encoding="utf-8")
    code = main(["readout", "--data", str(fixture_dir), "--experiment-id", "hybrid_offer_page",
                 "--spec", str(spec_path), "--as-of", AS_OF, "--replay", str(replay),
                 "--out", str(tmp_path / "out")])
    assert code == 0 and (tmp_path / "out" / "readout.md").exists()


def test_referee_refusal_is_exit_two_and_writes_no_report(spec_path, tmp_path):
    result = run_readout(data_dir=tmp_path, experiment_id="x", out_dir=tmp_path / "o",
                         proposer=ReplayProposer({}), spec_path=spec_path)
    assert (result.status, result.exit_code) == ("needs_answers", 2)
    assert not (tmp_path / "o" / "readout.md").exists()


class Broken:
    def __init__(self, response=None, error=None):
        self.response, self.error = response, error

    def propose(self, request):
        if self.error:
            raise self.error
        return self.response


@pytest.mark.parametrize("proposer", [
    Broken(error=RuntimeError("boom sk-secret")),
    Broken(error=ProposerError("the API returned HTTP 500")),
    Broken(response=Response(text=None)),
    ReplayProposer({}),
], ids=["other-exception", "proposer-error", "no-text", "replay-exhausted"])
def test_a_failing_proposer_is_exit_three_without_a_report_or_a_leak(
    fixture_dir, spec_path, tmp_path, proposer
):
    result = run(fixture_dir, spec_path, tmp_path, proposer)
    assert (result.status, result.exit_code) == ("error", 3)
    assert "sk-secret" not in json.dumps(result.report)
    assert not (tmp_path / "readout.md").exists()


def test_mapping_questions_are_exit_two_and_stop_before_the_referee(fixture_dir, tmp_path):
    reply = {"claims": [], "open_questions": ["Which arm is control?"]}
    result = run_readout(
        data_dir=fixture_dir, experiment_id="hybrid_offer_page", out_dir=tmp_path,
        proposer=ReplayProposer({"mapping": [reply]}),
        documents=(Document(name="brief.txt", text="A test."),),
    )
    assert (result.status, result.exit_code) == ("needs_answers", 2)
    assert "Which arm is control?" in result.report["questions"]
    assert not (tmp_path / "readout.md").exists()


def test_cli_reports_a_missing_key_plainly_and_never_calls_the_model(
    fixture_dir, spec_path, tmp_path, monkeypatch, capsys
):
    message = "no credentials found: set ANTHROPIC_API_KEY or use --replay"
    stub = Broken(error=ProposerError(message))
    monkeypatch.setattr("analyst_iv.cli.AnthropicProposer", lambda **_: stub)
    code = main(["readout", "--data", str(fixture_dir), "--experiment-id", "hybrid_offer_page",
                 "--spec", str(spec_path), "--as-of", AS_OF, "--out", str(tmp_path / "out")])
    err = capsys.readouterr().err
    assert code == 3 and message in err and "Traceback" not in err


def test_cli_prints_no_control_characters_from_model_questions(
    fixture_dir, tmp_path, capsys
):
    replay = tmp_path / "replay.json"
    reply = {"claims": [], "open_questions": ["Which\x1b[31m arm?"]}
    replay.write_text(json.dumps({"mapping": [reply]}), encoding="utf-8")
    brief = tmp_path / "brief.txt"
    brief.write_text("A test.", encoding="utf-8")
    code = main(["readout", "--data", str(fixture_dir), "--experiment-id", "x", "--doc", str(brief),
                 "--replay", str(replay), "--out", str(tmp_path / "out")])
    err = capsys.readouterr().err
    assert code == 2 and "Which" in err and "\x1b" not in err


HOSTILE = [
    ("<script>alert(1)</script>", "&lt;script&gt;alert\\(1\\)&lt;/script&gt;"),
    ("[x](http://evil)", "\\[x\\]\\(http://evil\\)"),
    ("| a | b |", "\\| a \\| b \\|"),
    ("# Heading", "\\# Heading"),
    ("`code` & *bold* _it_ ![i](u)", "\\`code\\` &amp; \\*bold\\* \\_it\\_ \\!\\[i\\]\\(u\\)"),
]


def _report(sentence, *, mapping=(), dropped=(), ledger=None):
    return build_report(
        ledger=ledger or Ledger(),
        draft=DraftResult(kept=(sentence,), dropped=dropped, uncovered=(), repairs_used=0,
                          model=None),
        mapping_rows=tuple(mapping), referee_verdict="invalid",
    )


@pytest.mark.parametrize(("raw", "escaped"), HOSTILE)
def test_model_text_cannot_create_markup_anywhere_in_the_report(raw, escaped):
    ledger = Ledger()
    ledger.add(key="k", label=raw, value=raw, source=raw, trust="parsed")
    sentence = Sentence(section="reasons", text=raw, cites=("E1",), kind="hypothesis", test=raw)
    dropped = ((Sentence(section="observations", text=raw, cites=()), (raw,)),)
    mapping = [{"path": raw, "value": raw, "kind": "inferred", "source": raw}]
    lines = render_markdown(
        _report(sentence, mapping=mapping, dropped=dropped, ledger=ledger)
    ).splitlines()
    assert f"- {escaped} _(hypothesis; test: {escaped})_ [E1]" in lines
    assert f"- {escaped} (" + escaped + ")" in lines
    assert f"| {escaped} | {escaped} | inferred | {escaped} |" in lines
    assert f"| E1 | {escaped} | {escaped} |  | parsed |" in lines
    assert {x for x in lines if x.startswith("#")} == {
        "# Experiment readout", "## Observations", "## Reasons", "## Conclusions",
        "## Recommendations", "## Not supported (removed)",
        "## Mapping from inputs to the Referee spec", "## Evidence"}


@pytest.mark.parametrize("sentence", [
    Sentence(section="reasons", text="A.", cites=(), kind="supported", test="STRAY"),
    Sentence(section="observations", text="A.", cites=(), test="STRAY", action="STRAY"),
])
def test_a_test_or_action_is_shown_only_where_it_belongs(sentence):
    assert "STRAY" not in render_markdown(_report(sentence))
