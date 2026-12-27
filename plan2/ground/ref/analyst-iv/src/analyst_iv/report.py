"""The finished readout, as data and as Markdown."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from analyst_iv.draft import DraftResult
from analyst_iv.ledger import Ledger
from analyst_iv.verify import SECTIONS


def build_report(*, ledger: Ledger, draft: DraftResult, mapping_rows: tuple[dict[str, Any], ...],
                 referee_verdict: str) -> dict[str, Any]:  # fmt: skip
    return {
        "status": "ok" if draft.complete else "partial",
        "referee_verdict": referee_verdict,
        "sentences": [asdict(s) for s in draft.kept],
        "dropped": [{**asdict(s), "problems": list(p)} for s, p in draft.dropped],
        "uncovered_blockers": list(draft.uncovered),
        "repairs_used": draft.repairs_used,
        "model": draft.model,
        "mapping": list(mapping_rows),
        "ledger": ledger.rows(),
    }


def render_markdown(report: dict[str, Any]) -> str:
    out = [f"# Experiment readout\n\nReferee verdict: **{report['referee_verdict']}**. "
           f"Status: **{report['status']}**.\n"]  # fmt: skip
    for section in SECTIONS:
        items = [s for s in report["sentences"] if s["section"] == section]
        out.append(f"## {section.capitalize()}\n")
        for s in items:
            tag = ""
            if s["kind"] == "hypothesis":
                tag = f" _(hypothesis; test: {s['test']})_"
            elif s["kind"] == "supported":
                tag = " _(supported)_"
            elif s["action"]:
                tag = f" _(action: {s['action']})_"
            out.append(f"- {s['text']}{tag} [{', '.join(s['cites'])}]")
        out.append("")
    if report["uncovered_blockers"]:
        titles = {r["key"].rsplit(".", 1)[1]: r["value"] for r in report["ledger"]
                  if r["key"].startswith("finding.blocker.")}  # fmt: skip
        out.append("## Referee blockers the text does not cover\n")
        out += [f"- {rule}: {titles.get(rule, '')}" for rule in report["uncovered_blockers"]]
        out.append("")
    if report["dropped"]:
        out.append("## Not supported (removed)\n")
        for d in report["dropped"]:
            out.append(f"- {d['text']} ({'; '.join(d['problems'])})")
        out.append("")
    if report["mapping"]:
        out.append(
            "## Mapping from inputs to the Referee spec\n\n"
            "| path | value | kind | source |\n| --- | --- | --- | --- |"
        )
        out += [
            f"| {m['path']} | {m['value']} | {m['kind']} | {m['source']} |"
            for m in report["mapping"]
        ]
        out.append("")
    out.append(
        "## Evidence\n\n| id | label | value | unit | trust |\n| --- | --- | --- | --- | --- |"
    )
    out += [
        f"| {r['id']} | {r['label']} | {r['value']} | {r['unit']} | {r['trust']} |"
        for r in report["ledger"]
    ]
    return "\n".join(out) + "\n"
