#!/usr/bin/env python3
"""Write the readable notes of a fix chunk: dump_notes.py RESULT.json NOTES.txt"""
import json, sys
src, dest = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))
out = []
def w(s=""):
    out.append(s)
for g in d["fixed"]:
    w("=" * 100)
    w("GROUP " + g["group"])
    for k in ("green", "red_confirmed", "assemble_exit", "ruff_clean", "suite_summary"):
        w(f"{k}: {g.get(k)}")
    for f in g.get("findings", []):
        w(f"FINDING {f['id']} [{f['outcome']}]: {f['note']}")
    for key in ("tasks_touched", "sections_regenerated", "contract_changes", "final_json_notes", "cuts",
                "unverified", "notes_for_later_tasks", "files_changed", "tests_added_or_changed"):
        w("--- " + key)
        for x in g.get(key, []):
            w("  * " + (x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)))
    w("--- mutations")
    for m in g.get("mutations", []):
        w("  * " + json.dumps(m, ensure_ascii=False))
w("FAILED: " + json.dumps(d["failed"], ensure_ascii=False))
open(dest, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(out), "lines")
