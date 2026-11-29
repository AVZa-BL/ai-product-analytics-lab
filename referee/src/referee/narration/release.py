"""The narration layer on a release report (design section 30, section 8, step R8, option A).

`python -m referee narrate REPORT` on the JSON of `review-release --format json`. The same
guarantee as for a results report (design 24.1), with no model anywhere: every word on the page is
a REL catalogue sentence whole and unchanged, a string written by code, a value of a report that
passed the check printed by code beside a label code wrote, or a sentence of the memo's Decision
section. There is no `--llm-command` for a release report: nothing here selects, so nothing here
can be wrong about what a selection chose.

What it answers: a summary (no question, or a summary question), the next steps, one REL rule
explained (a rule's id in the question), what was checked. Of what it refuses, three get a page of
their own: a decision to keep, ship or roll back (the blocking and watch rules by id and title),
a causal question (the fixed sentence that a before/after comparison cannot separate the release
from time, and REL-010's finding if it raised one), and a question about a part of the players
(REL-013, the mix, and that the report holds no other breakdown). Everything else gets one fixed
line. The existing router reads the question; it was frozen and scored on results-report
questions only, so how it routes a question about a release is NOT measured (docs/narration.md).
"""

from __future__ import annotations

import math
import re
from typing import Any

from referee import __version__
from referee.display import for_line
from referee.narration.facts import ReportError, split_sentences
from referee.narration.router import route
from referee.release_report import CAVEAT, render_release_memo
from referee.release_review import STATES
from referee.report import MEMO_HEADINGS, REPORT_VERSION
from referee.rules.release import RELEASE_RULES
from referee.rules.text import sig

_RULES = {rule.id: rule for rule in RELEASE_RULES}
_DATA_FIT = ("REL-001", "REL-002", "REL-003", "REL-004")
_HARM = ("REL-011",)
_SEVERITIES = ("blocker", "warning", "info")
_VERDICTS = ("invalid", "breach", "watch", "too_early", "clear")
_REL_ID = re.compile(r"\bREL-\d{3}\b", re.IGNORECASE)
_MAX_PROBLEMS = 1_000

# Numbers of a finding's `kpis` entries that may be printed, with the label code writes for each.
_LABELS = {
    "estimate": "change against the baseline",
    "low": "lower end of the 95% interval",
    "high": "upper end of the 95% interval",
    "days": "readable days",
    "tolerance": "registered tolerance",
    "outside_days": "days outside the band",
    "of_last": "of the last days",
    "mix": "mix component",
    "within": "within-segment component",
    "pre_rate": "rate before",
    "post_rate": "rate after",
    "per_week": "trend per week",
    "flat_estimate": "change against the flat baseline",
    "trend_adjusted_estimate": "change against the trend-adjusted baseline",
    "days_left_out": "days left out",
    "days_missing": "days missing",
    "readable_days": "readable days",
    "horizon_days": "days in the horizon",
}
_EFFECT_KEYS = frozenset({"estimate", "low", "high", "flat_estimate", "trend_adjusted_estimate"})


def check_release_report(report: Any) -> None:
    """Raise `ReportError` listing what is wrong with a release report, as the results check
    does: the kind and versions, finite numbers, the findings as the catalogue writes them, and
    the counts, states, verdict and blocking rules that the findings give."""
    problems: list[str] = []
    total = [0]

    def bad(text: str) -> None:
        total[0] += 1
        if len(problems) < _MAX_PROBLEMS:
            problems.append(text)

    if not isinstance(report, dict):
        raise ReportError(["the report is not a JSON object"])
    for key, wanted in (
        ("kind", "release"),
        ("report_version", REPORT_VERSION),
        ("referee_version", __version__),
    ):
        if report.get(key) != wanted or isinstance(report.get(key), bool):
            bad(f"{key}: not what this build of Referee writes")
    stack: list[Any] = [report]
    while stack:
        node = stack.pop()
        if isinstance(node, float) and not math.isfinite(node):
            bad("a number is not finite")
        elif isinstance(node, dict):
            stack.extend(node.values())
        elif isinstance(node, list):
            stack.extend(node)
    findings = report.get("findings")
    kpis = report.get("kpis")
    if not isinstance(findings, list) or not all(
        isinstance(f, dict) and isinstance(f.get("evidence"), dict) for f in findings
    ):
        bad("findings: not a list of findings")
        raise ReportError(problems, total[0])
    if not isinstance(kpis, list) or not all(isinstance(k, dict) for k in kpis):
        bad("kpis: not a list of KPIs")
        raise ReportError(problems, total[0])
    if report.get("rules_run") != sorted(_RULES):
        bad("rules_run: not the REL rules, sorted by ID")
    order = []
    for finding in findings:
        rule = _RULES.get(finding.get("rule_id"))
        if rule is None:
            bad("findings: a finding of a rule that is not a REL rule")
            continue
        made = rule.finding(finding["evidence"])
        if (
            finding.get("severity") != made.severity
            or finding.get("title") != made.title
            or finding.get("why_it_matters") != made.why_it_matters
            or finding.get("remediation") != made.remediation
            or finding.get("references") != list(made.references)
        ):
            bad(f"{rule.id}: the catalogue text differs: the report was made by another build")
        order.append((_SEVERITIES.index(made.severity), rule.id))
    if order != sorted(order) or len({o[1] for o in order}) != len(order):
        bad("findings: not in report order, or a rule repeated")
    ids = [f.get("rule_id") for f in findings]
    blockers = [f.get("rule_id") for f in findings if f.get("severity") == "blocker"]
    counts = {s: sum(f.get("severity") == s for f in findings) for s in _SEVERITIES}
    if report.get("counts") != counts:
        bad("counts: the findings do not give them")
    if report.get("blocking_rule_ids") != blockers:
        bad("blocking_rule_ids: the findings do not give them")
    if report.get("blocking_groups") != {
        "data": [r for r in blockers if r in _DATA_FIT],
        "harm": [r for r in blockers if r in _HARM],
    }:
        bad("blocking_groups: the findings do not give them")
    states = [k.get("state") for k in kpis]
    if any(s not in STATES for s in states):
        bad("kpis: a state that is not one of the five")
    if "REL-011" in ids:
        shown = any(
            e.get("state") == "shown"
            for f in findings
            if f.get("rule_id") == "REL-011"
            for e in f["evidence"].get("kpis", [])
            if isinstance(e, dict)
        )
        if shown != ("REL-011" in blockers):
            bad("REL-011: its severity does not follow its evidence")
    if set(blockers) & set(_DATA_FIT):
        wanted = "invalid"
    elif "breach" in states:
        wanted = "breach"
    elif "watch" in states:
        wanted = "watch"
    else:
        wanted = "clear" if "as_expected" in states else "too_early"
    if report.get("verdict") not in _VERDICTS or report.get("verdict") != wanted:
        bad("verdict: the findings and states do not give it")
    if problems:
        raise ReportError(problems, total[0])


# --- The page ---------------------------------------------------------------------------------


def _sentences(rule_id: str, kind: str) -> list[str]:
    rule = _RULES[rule_id]
    text = rule.why_it_matters if kind == "why" else rule.remediation
    return [f"[{rule_id}.{kind}.{n}] {s}" for n, s in enumerate(split_sentences(text), 1)]


def _number(value: int | float) -> str:
    """Integers with separators, floats to six significant digits without trailing zeros."""
    if isinstance(value, int):
        return f"{value:,}"
    text = sig(value, 6)
    return text.rstrip("0").rstrip(".") if "." in text else text


def _facts(finding: dict[str, Any], verdict: str) -> list[str]:
    """The numbers of a finding's KPI entries, each beside its label, the KPI's name through
    `for_line`. The changes and their intervals are left out when the verdict is invalid, so no
    number sits beside a review that could not be read."""
    lines = []
    for entry in finding["evidence"].get("kpis", []):
        shown = [
            f"{_LABELS[key]}: {_number(value)}"
            for key, value in entry.items()
            if key in _LABELS
            and isinstance(value, int | float)
            and not isinstance(value, bool)
            and not (verdict == "invalid" and key in _EFFECT_KEYS)
        ]
        if shown:
            lines.append(f"  KPI {for_line(str(entry['kpi']))}: " + "; ".join(shown))
    return lines


def _frame(report: dict[str, Any], understood: str) -> list[str]:
    counts, as_of = report["counts"], report["as_of"]
    blockers = report["blocking_rule_ids"]
    taken = "not known" if as_of["time"] is None else for_line(as_of["time"])
    return [
        f"Report of release {for_line(report['spec']['release_id'])}, export taken {taken}.",
        f"Verdict: {report['verdict']}. Blocking rules: {', '.join(blockers) or 'none'}. "
        f"Findings: {counts['blocker']} blockers, {counts['warning']} warnings, "
        f"{counts['info']} info.",
        f"Question understood as: {understood}.",
        "Chosen by: a fixed rule in the code (everything this question permits).",
        "",
    ]


def _decision(report: dict[str, Any]) -> list[str]:
    lines = render_release_memo(report).split("\n")
    first, second = (f"## {name}" for name in MEMO_HEADINGS[:2])
    if lines.count(first) != 1 or lines.count(second) != 1:
        raise ValueError("the memo does not hold its first two headings as one whole line each")
    section = lines[lines.index(first) + 1 : lines.index(second)]
    return [
        *"\n".join(section).strip("\n").split("\n"),
        "",
        "The memo's other sections are not part of this page.",
        "",
    ]


_FOOTER = (
    "Not a decision and not a gate. This page advises only; its exit status does not mean the "
    "release is fine."
)


def _finding_block(finding: dict[str, Any], kinds: tuple[str, ...], verdict: str) -> list[str]:
    rule_id = finding["rule_id"]
    lines = [f"{rule_id} {finding['severity']}: {finding['title']}"]
    for kind in kinds:
        lines += [f"  {line}" for line in _sentences(rule_id, kind)]
    lines += _facts(finding, verdict)
    return lines


def release_page(report: dict[str, Any], question: str | None) -> str:
    """The page for `question` (None: the summary) about a release report that passed the check."""
    verdict, findings = report["verdict"], report["findings"]
    by_id = {f["rule_id"]: f for f in findings}
    match = _REL_ID.search(question) if question else None
    named = match.group(0).upper() if match else None
    body: list[str]
    if question is None:
        understood, kinds = "a summary of the review", ("why",)
        route_kind = "summary"
    elif named is not None:
        understood, route_kind, kinds = "one rule explained", "explain", ("why", "do")
    else:
        found = route(question)
        if found.kind == "answer" and found.intent in ("summary", "explain_finding"):
            understood, route_kind, kinds = "a summary of the review", "summary", ("why",)
        elif found.kind == "answer" and found.intent == "next_steps":
            understood, route_kind, kinds = "the next steps", "summary", ("do",)
        elif found.kind == "answer" and found.intent == "checked":
            understood, route_kind, kinds = "what was checked", "checked", ()
        elif found.kind == "unreadable":
            understood, route_kind, kinds = "a question that could not be read", "other", ()
        else:
            understood, route_kind, kinds = "a question this layer does not answer", "refuse", ()
            if "ship_decision" in found.categories:
                route_kind = "rollback"
            elif "causal" in found.categories:
                route_kind = "causal"
            elif "subgroup" in found.categories:
                route_kind = "subgroup"
            else:
                route_kind = "other"
    if route_kind == "summary":
        body = [line for f in findings for line in [*_finding_block(f, kinds, verdict), ""]] or [
            "The rules that ran raised no finding. This is not agreement that the release is fine."
        ]
    elif route_kind == "explain":
        if named in by_id:
            body = _finding_block(by_id[named], kinds, verdict)
        elif named in _RULES:
            body = [
                f"{named} ran and raised no finding.",
                "A rule reads only what the export holds. This is not agreement with the "
                "question, and it does not say the release had no impact.",
            ]
        else:
            body = [
                "That is not one of the REL rules this layer reads (they are in docs/rules.md)."
            ]
    elif route_kind == "checked":
        body = [
            f"{rule_id} ran"
            + (
                f" and raised {'an' if by_id[rule_id]['severity'] == 'info' else 'a'} "
                f"{by_id[rule_id]['severity']} finding"
                if rule_id in by_id
                else ""
            )
            + f": {_RULES[rule_id].title}"
            for rule_id in report["rules_run"]
        ]
    elif route_kind == "rollback":
        body = [
            "This layer does not decide whether to keep, ship or roll back the release.",
            "The rules that block or ask for a look, by ID and title:",
            *[
                f"  {f['rule_id']} {f['severity']}: {f['title']}"
                for f in findings
                if f["severity"] != "info"
            ],
        ]
        if len(body) == 2:
            body.append("  none: the rules that ran raised no blocker or warning.")
    elif route_kind == "causal":
        body = [CAVEAT]
        if "REL-010" in by_id:
            body += [
                "The report holds other releases in the window:",
                *_finding_block(by_id["REL-010"], ("why",), verdict),
            ]
    elif route_kind == "subgroup":
        body = [
            "This layer reports on a part of the players only through the mix check, REL-013, "
            "over the segments the spec named. The report holds no other breakdown.",
        ]
        if "REL-013" in by_id:
            body += _finding_block(by_id["REL-013"], ("why",), verdict)
    else:
        body = [
            "This layer answers four kinds of question about a release review: a summary, the "
            "next steps, one REL rule explained (name its ID) and what was checked."
        ]
    lines = [*_frame(report, understood), *_decision(report), *body, "", _FOOTER]
    return "\n".join(lines) + "\n"
