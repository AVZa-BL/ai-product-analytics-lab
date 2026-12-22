"""The finished readout, as data and as Markdown."""

from __future__ import annotations

import re
from dataclasses import asdict
from typing import Any

from analyst_iv.draft import DraftResult
from analyst_iv.ledger import Ledger
from analyst_iv.verify import SECTIONS

_PUNCTUATION = re.compile(r"[!-/:-@\[-`{-~]")  # every ASCII punctuation mark


def esc(value: object) -> str:
    """Text from a model, a document or the data, made inert in Markdown and HTML."""
    text = " ".join(str(value).split())  # one line, so it can never start a block
    text = "".join(ch if ch.isprintable() else "?" for ch in text)  # no terminal controls
    return _PUNCTUATION.sub(lambda m: "\\" + m.group(), text)  # no link, list, math or tag


def build_report(*, ledger: Ledger, draft: DraftResult, mapping_rows: tuple[dict[str, Any], ...],
                 referee_verdict: str) -> dict[str, Any]:  # fmt: skip
    return {
        "status": "ok" if draft.complete and draft.kept else "partial",
        "referee_verdict": referee_verdict,
        "sentences": [asdict(s) for s in draft.kept],
        "dropped": [{**asdict(s), "problems": list(p)} for s, p in draft.dropped],
        "uncovered_blockers": list(draft.uncovered),
        "repairs_used": draft.repairs_used,
        "model": draft.model,
        "mapping": list(mapping_rows),
        "ledger": ledger.rows(),
    }


def _tag(s: dict[str, Any]) -> str:
    if s["section"] == "reasons" and s["kind"] == "hypothesis":
        return f" _(hypothesis; test: {esc(s['test'])})_" if s["test"] else " _(hypothesis)_"
    if s["section"] == "reasons" and s["kind"] == "supported":
        return " _(supported)_"
    if s["section"] == "recommendations" and s["action"]:
        return f" _(action: {esc(s['action'])})_"
    return ""


def render_markdown(report: dict[str, Any]) -> str:
    out = [f"# Experiment readout\n\nReferee verdict: **{esc(report['referee_verdict'])}**. "
           f"Status: **{esc(report['status'])}**.\n"]  # fmt: skip
    for section in SECTIONS:
        out.append(f"## {section.capitalize()}\n")
        for s in (s for s in report["sentences"] if s["section"] == section):
            cites = ", ".join(esc(c) for c in s["cites"])
            out.append(f"- {esc(s['text'])}{_tag(s)} [{cites}]")
        out.append("")
    if report["uncovered_blockers"]:
        titles = {r["key"].rsplit(".", 1)[1]: r["value"] for r in report["ledger"]
                  if r["key"].startswith("finding.blocker.")}  # fmt: skip
        out.append("## Referee blockers the text does not cover\n")
        out += [f"- {esc(rule)}: {esc(titles.get(rule, ''))}"
                for rule in report["uncovered_blockers"]]  # fmt: skip
        out.append("")
    if report["dropped"]:
        out.append("## Not supported (removed)\n")
        for d in report["dropped"]:
            out.append(f"- {esc(d['text'])} ({esc('; '.join(d['problems']))})")
        out.append("")
    if report["mapping"]:
        out.append("## Mapping from inputs to the Referee spec\n\n"
                   "| path | value | kind | source |\n| --- | --- | --- | --- |")  # fmt: skip
        out += [f"| {esc(m['path'])} | {esc(m['value'])} | {esc(m['kind'])} | {esc(m['source'])} |"
                for m in report["mapping"]]  # fmt: skip
        out.append("")
    out.append("## Evidence\n\n| id | label | value | unit | trust |\n"
               "| --- | --- | --- | --- | --- |")  # fmt: skip
    out += [f"| {esc(r['id'])} | {esc(r['label'])} | {esc(r['value'])} | {esc(r['unit'])} "
            f"| {esc(r['trust'])} |" for r in report["ledger"]]  # fmt: skip
    return "\n".join(out) + "\n"
