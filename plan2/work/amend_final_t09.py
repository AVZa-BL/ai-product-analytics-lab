"""One-off amendment of final.json after T09 (idempotent): the task entries of the tasks that add printed parts get report.py
among the files they may modify, and a writer note that says how to wire a new table into render_markdown.
Writes final.json in its exact form (json.dumps(indent=1, ensure_ascii=False), no final newline).
"""
import json
import os
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
SRC = "analyst-iv-diagnose/src/analyst_iv_diagnose/"
TESTS = "analyst-iv-diagnose/tests/"
MARK = "Report wiring, from the lead (after T09):"
NOTE = (
    f"\n\n{MARK} the task list now lists report.py among the files you may modify (it replaces the last clause of T09's note 4, where you see one). "
    "The report that T09 built lists its sections in render_markdown (report.py) and calls one function of tables.py for each. A table or line that "
    "your task adds to tables.py and that diagnosis.md must print is therefore called from render_markdown, in the order of the report and under its "
    "heading (a section with nothing to put in it is not written). Edit report.py for that and for nothing else, and do not edit tests/test_report.py "
    "(T24 alone does): test the heading, its place and the lines in your own test file, from the Diagnosis that your pipeline builds. If your task adds "
    "no new section (it extends a table that is already called), leave report.py alone."
)
EDITORS = ["T12", "T14", "T27", "T28", "T29", "T32", "T34"]


def main() -> None:
    raw = FINAL.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
    started = {p.name.split(".")[0] for p in (P2 / "status").glob("T*.log")}
    by_id = {t["id"]: t for t in data["tasks"]}
    changed = []
    for tid in EDITORS:
        t = by_id[tid]
        assert tid not in started, f"{tid} has started: its writer has read its entry"
        if SRC + "report.py" not in t["modifies_existing"]:
            t["modifies_existing"].append(SRC + "report.py")
            changed.append(f"{tid}: +report.py")
        if MARK not in t["writer_notes"]:
            t["writer_notes"] = t["writer_notes"].rstrip() + NOTE
            changed.append(f"{tid}: +note")
    t24 = by_id["T24"]
    assert "T24" not in started
    if TESTS + "test_report.py" not in t24["modifies_existing"]:
        t24["modifies_existing"].append(TESTS + "test_report.py")
        changed.append("T24: +tests/test_report.py")
    out = json.dumps(data, indent=1, ensure_ascii=False)
    tmp = FINAL.with_suffix(".json.tmp")
    tmp.write_text(out, encoding="utf-8")
    os.replace(tmp, FINAL)
    print("\n".join(changed) or "nothing to change")


if __name__ == "__main__":
    sys.exit(main())
