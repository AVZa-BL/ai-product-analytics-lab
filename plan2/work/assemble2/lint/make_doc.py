"""Build the lint test document: stub front and closing parts around the finished sections.

usage: make_doc.py OUT.md [--t09-fix]   (--t09-fix replaces the T09 heading by the title in final.json)
"""

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
P2 = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(P2 / "assembly"))
import common  # noqa: E402

out = Path(sys.argv[1])
fix = "--t09-fix" in sys.argv
tasks = json.loads((P2 / "final.json").read_text())["tasks"]


def heading(t):
    manual = t["title"].rstrip().endswith("(manual)")
    return f"{'Manual task' if manual else 'Task'} {t['id']} — {t['title']}"


rows = ["| Task | Title | Layer |", "| --- | --- | --- |"]
for t in tasks:
    rows.append(f"| [{t['id']}](#{common.slug(heading(t))}) | {t['title']} | {t['layer']} |")

front = {
    "Goal": "Stub goal. See [the design](../design/2026-12-02-analyst-iv-diagnose-design.md) and the "
            "[glossary](#glossary-and-labels); the light plan is [here](2026-12-03-analyst-iv-diagnose-plan.md#goal).",
    "For the owner": "Stub owner text with an [outside link](https://example.com/page) that is not followed.",
    "Architecture": "Stub.",
    "Tech stack": "Stub.",
    "Environment": "Stub.",
    "For the executor": "Stub.",
    "Glossary and labels": "Stub glossary.",
    "Index of the tasks": "\n".join(rows),
    "How to review this plan": "Stub.",
}
parts = ["# Stub title of the plan\n"]
for name, body in front.items():
    parts.append(f"## {name}\n\n{body}\n")
for t in tasks:
    text = (P2 / "sections" / f"{t['id']}.md").read_text()
    if fix and t["id"] == "T09":
        first, rest = text.split("\n", 1)
        text = f"## {heading(t)}\n{rest}"
    parts.append(text if text.endswith("\n") else text + "\n")
closing = [
    ("Verification evidence", "Stub evidence."),
    ("Mutation evidence", "Stub mutation table."),
    ("Decisions made while planning", "Stub decisions."),
    ("Refinements of the design spec", "Stub refinements."),
    ("What is not verified", "Stub not verified."),
    ("Decisions for the owner", "Stub owner decisions."),
]
for name, body in closing:
    parts.append(f"## {name}\n\n{body}\n")
out.write_text("\n".join(parts))
print(f"wrote {out}: {out.read_text().count(chr(10))} lines")
