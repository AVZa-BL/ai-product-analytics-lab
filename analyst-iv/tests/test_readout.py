import json
import os
from dataclasses import asdict
from pathlib import Path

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
    assert "RES\\-002" in (tmp_path / "readout.md").read_text(encoding="utf-8")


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
    assert not (tmp_path / "o" / "readout.json").exists()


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
    assert not (tmp_path / "readout.md").exists() and not (tmp_path / "readout.json").exists()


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
    ("<script>alert(1)</script>", r"\<script\>alert\(1\)\<\/script\>"),
    ("[x](http://evil)", r"\[x\]\(http\:\/\/evil\)"),
    ("| a | b |", r"\| a \| b \|"),
    ("# Heading", r"\# Heading"),
    ("`code` & *bold* _it_ ![i](u)", r"\`code\` \& \*bold\* \_it\_ \!\[i\]\(u\)"),
    ("a\nb # c", r"a b \# c"),
    ("\\| x", r"\\\| x"),
    ("~~s~~", r"\~\~s\~\~"),
    ("\x1bc", r"\?c"),
    ("\x08\u202e", r"\?\?"),
    ("See https://evil.example/login", r"See https\:\/\/evil\.example\/login"),
    ("- item", r"\- item"),
    ("1. item", r"1\. item"),
    ("$x$", r"\$x\$"),
]


def _report(sentence, *, mapping=(), dropped=(), ledger=None, uncovered=(), verdict="invalid"):
    return build_report(
        ledger=ledger or Ledger(),
        draft=DraftResult(kept=(sentence,), dropped=dropped, uncovered=uncovered,
                          repairs_used=0, model=None),
        mapping_rows=tuple(mapping), referee_verdict=verdict,
    )


@pytest.mark.parametrize(("raw", "escaped"), HOSTILE)
def test_model_text_cannot_create_markup_anywhere_in_the_report(raw, escaped):
    ledger = Ledger()
    ledger.add(key="finding.blocker.RES-009", label=raw, value=raw, source=raw, trust="parsed",
               unit=raw)
    reason = Sentence(section="reasons", text=raw, cites=(raw,), kind="hypothesis", test=raw)
    advice = Sentence(section="recommendations", text="Hold.", cites=(), action=raw)
    dropped = ((Sentence(section="observations", text=raw, cites=()), (raw,)),)
    mapping = [{"path": raw, "value": raw, "kind": raw, "source": raw}]
    report = _report(reason, mapping=mapping, dropped=dropped, ledger=ledger,
                     uncovered=("RES-009",), verdict=raw)
    report["sentences"].append({**asdict(advice)})
    lines = render_markdown(report).splitlines()
    assert f"Referee verdict: **{escaped}**. Status: **partial**." in lines
    assert f"- {escaped} _(hypothesis; test: {escaped})_ [{escaped}]" in lines
    assert f"- Hold\\. _(action: {escaped})_ []" in lines
    assert f"- {escaped} ({escaped})" in lines
    assert f"- RES\\-009: {escaped}" in lines
    assert f"| {escaped} | {escaped} | {escaped} | {escaped} |" in lines
    assert f"| E1 | {escaped} | {escaped} | {escaped} | parsed |" in lines
    assert {x for x in lines if x.startswith("#")} == {
        "# Experiment readout", "## Observations", "## Reasons", "## Conclusions",
        "## Recommendations", "## Referee blockers the text does not cover",
        "## Not supported (removed)", "## Mapping from inputs to the Referee spec",
        "## Evidence"}


def test_a_draft_with_no_kept_sentence_is_never_ok():
    draft = DraftResult(kept=(), dropped=(), uncovered=(), repairs_used=0, model=None)
    report = build_report(ledger=Ledger(), draft=draft, mapping_rows=(), referee_verdict="clear")
    assert report["status"] == "partial"


@pytest.mark.parametrize("sentence", [
    Sentence(section="reasons", text="A.", cites=(), kind="supported", test="STRAY"),
    Sentence(section="observations", text="A.", cites=(), test="STRAY", action="STRAY"),
])
def test_a_test_or_action_is_shown_only_where_it_belongs(sentence):
    assert "STRAY" not in render_markdown(_report(sentence))


def _no_output(out):
    return not [p for p in Path(out).iterdir() if p.name != "spec.yaml"]


def test_a_failing_rerun_leaves_no_stale_readout(fixture_dir, spec_path, tmp_path):
    ok = run(fixture_dir, spec_path, tmp_path,
             ReplayProposer({"draft": [good_draft(fixture_dir, spec_path)]}))
    assert ok.status == "ok" and (tmp_path / "readout.md").exists()
    assert run(fixture_dir, spec_path, tmp_path, ReplayProposer({})).status == "error"
    assert _no_output(tmp_path)


@pytest.mark.parametrize("stage", ["write", "replace"])
def test_a_failure_while_publishing_leaves_neither_file(
    fixture_dir, spec_path, tmp_path, monkeypatch, stage
):
    real_write, real_replace, calls = Path.write_text, os.replace, []

    def write(self, *args, **kwargs):
        if stage == "write" and self.name.endswith("json.tmp"):
            raise OSError("disk full")
        return real_write(self, *args, **kwargs)

    def replace(src, dst):
        calls.append(dst)
        if stage == "replace" and len(calls) == 2:
            raise OSError("cannot move")
        return real_replace(src, dst)

    monkeypatch.setattr(Path, "write_text", write)
    monkeypatch.setattr("analyst_iv.readout.os.replace", replace)
    result = run(fixture_dir, spec_path, tmp_path,
                 ReplayProposer({"draft": [good_draft(fixture_dir, spec_path)]}))
    assert (result.status, result.exit_code) == ("error", 3)
    assert _no_output(tmp_path)


def _cli(fixture_dir, spec_path, tmp_path, *extra, spec=True):
    argv = ["readout", "--data", str(fixture_dir), "--experiment-id", "hybrid_offer_page",
            "--as-of", AS_OF, "--out", str(tmp_path / "out"), *extra]
    return main(argv + ["--spec", str(spec_path)] if spec else argv)


def test_cli_partial_run_exits_one_and_names_what_exists(
    fixture_dir, spec_path, tmp_path, capsys
):
    draft = good_draft(fixture_dir, spec_path)
    draft["sentences"] = [s for s in draft["sentences"] if "RES-002" not in s["text"]]
    replay = tmp_path / "replay.json"
    replay.write_text(json.dumps({"draft": [draft] * 3}), encoding="utf-8")
    code = _cli(fixture_dir, spec_path, tmp_path, "--replay", str(replay))
    err = capsys.readouterr().err
    assert code == 1 and "Referee blockers the text does not cover" in err
    assert "Not supported" not in err


def test_cli_prints_referee_violations_one_per_line(tmp_path, spec_path, capsys):
    replay = tmp_path / "r.json"
    replay.write_text("{}", encoding="utf-8")
    code = main(["readout", "--data", str(tmp_path), "--experiment-id", "x", "--spec",
                 str(spec_path), "--replay", str(replay), "--out", str(tmp_path / "o")])
    err = capsys.readouterr().err
    assert code == 2 and "Referee refused the input" in err
    assert all(line.startswith(("analyst-iv", "  - ")) for line in err.splitlines())


def test_cli_an_unreadable_replay_is_exit_two(fixture_dir, spec_path, tmp_path):
    assert _cli(fixture_dir, spec_path, tmp_path, "--replay", str(tmp_path / "nope.json")) == 2


def test_cli_a_bad_document_is_exit_two(fixture_dir, tmp_path, capsys):
    code = main(["readout", "--data", str(fixture_dir), "--experiment-id", "x",
                 "--doc", str(tmp_path / "missing.txt"), "--out", str(tmp_path / "o")])
    assert code == 2 and "missing.txt" in capsys.readouterr().err


def test_cli_spec_and_doc_are_exclusive(fixture_dir, spec_path, tmp_path, capsys):
    brief = tmp_path / "b.txt"
    brief.write_text("A test.", encoding="utf-8")
    code = _cli(fixture_dir, spec_path, tmp_path, "--doc", str(brief))
    assert code == 2 and "--spec" in capsys.readouterr().err


def test_cli_out_that_is_a_file_is_exit_two(fixture_dir, spec_path, tmp_path, capsys):
    (tmp_path / "out").write_text("x", encoding="utf-8")
    code = _cli(fixture_dir, spec_path, tmp_path)
    assert code == 2 and "not a folder" in capsys.readouterr().err
