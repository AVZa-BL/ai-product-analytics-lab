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


# --- A report in each verdict, built from the golden and kept consistent ----------------------


def variant(drop=(), states=None, add=(), **evidence):
    """The golden with some findings dropped or added (by the catalogue's own `Rule.finding`), the
    states of its KPIs set, and counts, blocking rules, groups and verdict made to follow."""
    report = copy.deepcopy(REPORT)
    rules = {rule.id: rule for rule in RELEASE_RULES}
    findings = [f for f in report["findings"] if f["rule_id"] not in drop]
    for rule_id, found in add:
        made = rules[rule_id].finding(found)
        findings.append(
            {
                "rule_id": rule_id,
                "severity": made.severity,
                "title": made.title,
                "evidence": found,
                "why_it_matters": made.why_it_matters,
                "remediation": made.remediation,
                "references": list(made.references),
            }
        )
    rank = {"blocker": 0, "warning": 1, "info": 2}
    report["findings"] = sorted(findings, key=lambda f: (rank[f["severity"]], f["rule_id"]))
    for kpi in report["kpis"]:
        kpi["state"] = (states or {}).get(kpi["kpi"], kpi["state"])
    blockers = [f["rule_id"] for f in report["findings"] if f["severity"] == "blocker"]
    report["counts"] = {s: sum(f["severity"] == s for f in report["findings"]) for s in rank}
    report["blocking_rule_ids"] = blockers
    report["blocking_groups"] = {
        "data": [r for r in blockers if r in ("REL-001", "REL-002", "REL-003", "REL-004")],
        "harm": [r for r in blockers if r == "REL-011"],
    }
    kinds = {k["state"] for k in report["kpis"]}
    report["verdict"] = (
        "invalid"
        if report["blocking_groups"]["data"]
        else "breach"
        if "breach" in kinds
        else "watch"
        if "watch" in kinds
        else "clear"
        if "as_expected" in kinds
        else "too_early"
    )
    return report


ALL = {k["kpi"]: "as_expected" for k in REPORT["kpis"]}
GAP = (
    "REL-002",
    {
        "kpis": [{"kpi": "dau", "days_missing": 1, "first_missing": ["2026-03-05"]}],
        "pre_period_days": 56,
    },
)


@pytest.mark.parametrize(
    ("report", "verdict"),
    [
        (variant(drop=("REL-011",), states={**ALL, "d7_retention": "watch"}), "watch"),
        (variant(drop=("REL-011",), states=ALL), "clear"),
        (variant(drop=("REL-011",), states={k: "too_early" for k in ALL}), "too_early"),
        (variant(drop=("REL-011",), states={k: "not_readable" for k in ALL}), "too_early"),
        (variant(add=(GAP,)), "invalid"),
    ],
)
def test_a_consistent_report_of_every_verdict_passes_and_a_wrong_verdict_does_not(
    report: dict, verdict: str
) -> None:
    assert report["verdict"] == verdict
    check_release_report(copy.deepcopy(report))
    for wrong in {"breach", "watch", "clear", "too_early", "invalid"} - {verdict}:
        tampered = copy.deepcopy(report)
        tampered["verdict"] = wrong
        with pytest.raises(ReportError, match="verdict"):
            check_release_report(tampered)


def test_a_number_that_is_not_finite_is_refused_wherever_it_is() -> None:
    for place in ("spec", "findings", "kpis"):
        report = copy.deepcopy(REPORT)
        node = report[place][0] if place != "spec" else report["spec"]
        node["x"] = [{"y": float("nan")}]
        with pytest.raises(ReportError, match="not finite"):
            check_release_report(report)


# --- What the pages print ---------------------------------------------------------------------


def test_numbers_print_with_separators_and_without_trailing_zeros(capsys, tmp_path) -> None:
    report = copy.deepcopy(REPORT)
    entry = report["findings"][0]["evidence"]["kpis"][0]
    entry.update(
        {"days": 1234, "estimate": 100.0, "low": 0.5, "high": -0.0489444444, "tolerance": 3}
    )
    entry["outside_days"] = True  # a bool is not a number to print
    _, out, _ = page(capsys, tmp_path, "what should we do next?", report)

    line = next(ln for ln in out.splitlines() if ln.startswith("  KPI d7_retention: registered"))
    assert "readable days: 1,234" in line and "change against the baseline: 100;" in line
    assert "lower end of the 95% interval: 0.5;" in line
    assert "upper end of the 95% interval: -0.0489444;" in line
    assert "registered tolerance: 3;" in line and "days outside the band" not in line


def test_effect_numbers_are_withheld_beside_an_invalid_verdict_and_other_numbers_stay(
    capsys, tmp_path: Path
) -> None:
    report = variant(
        drop=("REL-011",),
        add=(
            GAP,
            (
                "REL-011",
                copy.deepcopy(REPORT["findings"][0]["evidence"])
                | {"kpis": [{**REPORT["findings"][0]["evidence"]["kpis"][0], "state": "possible"}]},
            ),
        ),
    )
    assert report["verdict"] == "invalid"
    _, out, _ = page(capsys, tmp_path, "what should we do next?", report)
    _, shown, _ = page(capsys, tmp_path, "what should we do next?")

    line = next(ln for ln in out.splitlines() if ln.startswith("  KPI d7_retention"))
    assert "registered tolerance: 0.03" in line and "readable days: 28" in line
    for label in ("change against the baseline", "interval"):
        assert label not in line and label in shown
    assert "KPI dau: days missing: 1" in out  # the gap's own numbers are not effects


def test_a_review_with_nothing_to_say_and_a_rule_that_did_not_fire(capsys, tmp_path) -> None:
    quiet = variant(drop=("REL-011", "REL-005", "REL-010", "REL-013", "REL-015"), states=ALL)
    check_release_report(copy.deepcopy(quiet))
    rollback = page(capsys, tmp_path, "should we ship it?", quiet)[1]
    causal = page(capsys, tmp_path, "was it the novelty?", quiet)[1]
    part = page(capsys, tmp_path, "what about Germany?", quiet)[1]
    summary = page(capsys, tmp_path, None, quiet)[1]
    checked = page(capsys, tmp_path, "what was checked?", REPORT)[1]

    assert "  none: the rules that ran raised no blocker or warning." in rollback
    assert "other releases in the window" not in causal and "before/after comparison" in causal
    assert "REL-013 warning" not in part and "no other breakdown" in part
    assert "The rules that ran raised no finding." in summary
    assert "REL-015 ran and raised an info finding" in checked  # not "a info"
    assert "REL-011 ran and raised a blocker finding" in checked


def test_a_question_about_why_is_answered_as_a_summary_even_if_it_names_a_results_rule(
    capsys, tmp_path: Path
) -> None:
    _, out, _ = page(capsys, tmp_path, "Why is the guardrail flagged?")

    assert "Question understood as: a summary of the review." in out
    assert "[REL-011.why.1]" in out


# --- Edges the mutation run found ------------------------------------------------------------


@pytest.mark.parametrize("key", ["findings", "kpis"])
def test_a_list_that_mixes_good_items_with_a_bad_one_is_refused(key: str) -> None:
    report = copy.deepcopy(REPORT)
    report[key].append("not an object")

    with pytest.raises(ReportError, match=f"{key}: not a list"):
        check_release_report(report)


def test_a_number_that_is_not_finite_in_a_plain_list_is_refused() -> None:
    report = copy.deepcopy(REPORT)
    report["spec"]["x"] = [1.0, float("inf")]

    with pytest.raises(ReportError, match="not finite"):
        check_release_report(report)


def test_a_compound_question_that_asks_for_a_decision_is_refused_not_answered(
    capsys, tmp_path: Path
) -> None:
    """The router keeps the intent of the answerable part of a refused question (next steps here);
    the page must still be the refusal, not the next steps."""
    _, out, _ = page(capsys, tmp_path, "Should we ship it, and what should we do next?")

    assert "Question understood as: a question this layer does not answer." in out
    assert "does not decide whether to keep, ship or roll back" in out
    assert "[REL-011.do.1]" not in out


def test_the_rollback_page_lists_what_blocks_or_warns_and_leaves_out_info(
    capsys, tmp_path: Path
) -> None:
    _, out, _ = page(capsys, tmp_path, "should we roll back?")
    listed = [ln for ln in out.splitlines() if ln.startswith("  REL-")]

    assert [ln.split()[0] for ln in listed] == ["REL-011", "REL-005", "REL-010", "REL-013"]
    assert not any("REL-015" in ln for ln in listed)  # an info finding is not a reason to hold


def test_a_report_without_an_export_time_says_so(capsys, tmp_path: Path) -> None:
    report = copy.deepcopy(REPORT)
    report["as_of"] = {"time": None, "source": None}
    _, out, _ = page(capsys, tmp_path, None, report)

    assert out.splitlines()[0] == "Report of release config_002, export taken not known."


def test_a_report_with_no_blocking_rule_says_none_in_its_frame(capsys, tmp_path: Path) -> None:
    quiet = variant(drop=("REL-011",), states={**ALL, "d7_retention": "watch"})
    _, out, _ = page(capsys, tmp_path, None, quiet)

    assert "Verdict: watch. Blocking rules: none. Findings: 0 blockers, 3 warnings, 1 info." in out


def test_a_compound_question_that_keeps_the_checked_intent_is_still_refused(
    capsys, tmp_path: Path
) -> None:
    _, out, _ = page(capsys, tmp_path, "Should we ship it, and what was checked?")

    assert "Question understood as: a question this layer does not answer." in out
    assert "does not decide whether to keep, ship or roll back" in out


def test_the_problems_listed_are_capped_but_all_of_them_are_counted() -> None:
    report = copy.deepcopy(REPORT)
    report["spec"]["x"] = [float("nan")] * 1_500

    with pytest.raises(ReportError) as caught:
        check_release_report(report)

    assert (len(caught.value.problems), caught.value.total) == (1_000, 1_500)
