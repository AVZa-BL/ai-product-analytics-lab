"""The narration layer on a release report: the check, the pages, and what it will not do."""

import copy
import json
import re
from pathlib import Path

import pytest

from referee.narration.command import narrate
from referee.narration.facts import ReportError, split_sentences
from referee.narration.release import check_release_report
from referee.rules.release import RELEASE_RULES

GOLDEN = Path(__file__).parent / "golden" / "season-11-update.json"
REPORT = json.loads(GOLDEN.read_text(encoding="utf-8"))
SENTENCE = re.compile(r"^\s*\[(REL-\d{3})\.(why|do)\.(\d+)\] ")


def page(capsys, tmp_path: Path, question: str | None = None, report=None, extra=()):
    path = tmp_path / "report.json"
    path.write_text(json.dumps(report or REPORT), encoding="utf-8")
    status = narrate(str(path), question, *extra)
    captured = capsys.readouterr()
    return status, captured.out, captured.err


def test_the_golden_release_report_passes_the_check() -> None:
    check_release_report(copy.deepcopy(REPORT))


def edit(path: str, value):
    def change(report):
        node = report
        *parents, last = path.split(".")
        for part in parents:
            node = node[int(part)] if part.isdigit() else node[part]
        node[last] = value

    return change


@pytest.mark.parametrize(
    ("change", "fragment"),
    [
        (edit("kind", "results_review"), "kind"),
        (edit("referee_version", "9.9"), "referee_version"),
        (edit("verdict", "clear"), "verdict"),
        (edit("blocking_rule_ids", []), "blocking_rule_ids"),
        (edit("counts.blocker", 0), "counts"),
        (edit("blocking_groups.harm", []), "blocking_groups"),
        (edit("findings.0.why_it_matters", "Reassuring words."), "catalogue text differs"),
        (edit("findings.0.severity", "warning"), "catalogue text differs"),
        (edit("kpis.3.state", "as_expected"), "verdict"),
        (edit("kpis.0.state", "fine"), "state"),
        (edit("rules_run", ["REL-001"]), "rules_run"),
        (edit("findings", "none"), "findings"),
        (edit("findings.0.rule_id", "RES-001"), "not a REL rule"),
    ],
)
def test_a_report_that_disagrees_with_the_engine_is_refused(change, fragment: str) -> None:
    report = copy.deepcopy(REPORT)
    change(report)
    with pytest.raises(ReportError) as caught:
        check_release_report(report)
    assert fragment in "\n".join(caught.value.problems)


def test_findings_out_of_order_are_refused() -> None:
    report = copy.deepcopy(REPORT)
    report["findings"].reverse()
    with pytest.raises(ReportError, match="report order"):
        check_release_report(report)


def test_the_summary_is_the_fixed_frame_the_decision_and_catalogue_sentences(
    capsys, tmp_path: Path
) -> None:
    status, out, err = page(capsys, tmp_path)
    lines = out.splitlines()

    assert (status, err) == (0, "")
    assert lines[0].startswith("Report of release config_002, export taken 2026-06-30T00:00:00Z.")
    assert lines[1] == (
        "Verdict: breach. Blocking rules: REL-011. Findings: 1 blockers, 3 warnings, 1 info."
    )
    assert lines[3] == "Chosen by: a fixed rule in the code (everything this question permits)."
    assert out.count("The memo's other sections are not part of this page.") == 1
    assert lines[-1].startswith("Not a decision and not a gate.")
    # every sentence with an id is the catalogue's, whole
    catalogue = {}
    for rule in RELEASE_RULES:
        for kind, text in (("why", rule.why_it_matters), ("do", rule.remediation)):
            for n, sentence in enumerate(split_sentences(text), 1):
                catalogue[f"{rule.id}.{kind}.{n}"] = sentence
    seen = 0
    for line in lines:
        found = SENTENCE.match(line)
        if found:
            key = ".".join(found.groups())
            assert line.strip() == f"[{key}] {catalogue[key]}"
            seen += 1
    assert seen > 10


@pytest.mark.parametrize(
    ("question", "understood", "marker"),
    [
        ("should we roll back the release?", "does not answer", "does not decide whether to keep"),
        ("was it the novelty?", "does not answer", "before/after comparison"),
        ("what about Germany?", "does not answer", "only through the mix check, REL-013"),
        ("what should we do next?", "the next steps", "[REL-011.do.1]"),
        ("what was checked?", "what was checked", "REL-001 ran:"),
        ("Why does REL-011 fire?", "one rule explained", "[REL-011.why.1]"),
        ("explain REL-012", "one rule explained", "REL-012 ran and raised no finding."),
        ("explain REL-099", "one rule explained", "not one of the REL rules"),
        ("tell me a joke", "does not answer", "answers four kinds of question"),
        ("", "could not be read", "answers four kinds of question"),
    ],
)
def test_a_question_gets_its_fixed_page(capsys, tmp_path, question, understood, marker) -> None:
    status, out, _ = page(capsys, tmp_path, question)

    assert status == 0 and understood in out and marker in out
    assert not [ln for ln in out.splitlines() if len(question) >= 12 and question in ln]


def test_no_model_path_exists_for_a_release_report(capsys, tmp_path: Path) -> None:
    for extra in ((None, True), ("cat selection.json", False)):
        status, out, err = page(capsys, tmp_path, None, extra=extra)
        assert (status, out) == (2, "") and "narrated by code alone" in err


def test_a_value_from_the_export_cannot_act_on_the_page(capsys, tmp_path: Path) -> None:
    report = copy.deepcopy(REPORT)
    hostile = "x\x1b[2J‮\n# Injected"
    report["spec"]["release_id"] = hostile
    report["findings"][0]["evidence"]["kpis"][0]["kpi"] = hostile
    status, out, _ = page(capsys, tmp_path, "what should we do next?", report)

    assert status == 0 and "\x1b" not in out and "‮" not in out
    assert not [line for line in out.splitlines() if line.startswith("# Injected")]


def test_a_release_report_that_fails_the_check_is_status_two(capsys, tmp_path: Path) -> None:
    report = copy.deepcopy(REPORT)
    report["verdict"] = "clear"
    status, out, err = page(capsys, tmp_path, None, report)

    assert (status, out) == (2, "") and "cannot be used as a results report" in err
