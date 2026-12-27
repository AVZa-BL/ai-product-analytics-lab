"""Extract the table rows of contract section 8 (stdlib only): rows with cells and line numbers."""
import json, re, sys
C = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
lines = open(C, encoding="utf-8").read().split("\n")

def split_row(s):
    # split on pipes that are not escaped and not inside backticks
    cells, cur, tick = [], [], False
    i = 0
    s = s.strip()
    assert s.startswith("|") and s.endswith("|"), s[:60]
    s = s[1:-1]
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur.append("\\|"); i += 2; continue
        if ch == "`":
            tick = not tick
        if ch == "|" and not tick:
            cells.append("".join(cur).strip()); cur = []
        else:
            cur.append(ch)
        i += 1
    cells.append("".join(cur).strip())
    return cells

start = next(i for i, l in enumerate(lines) if l.startswith("## 8. Rules"))
end = next(i for i, l in enumerate(lines) if l.startswith("## 9. Gates"))
sec = None
tables = []
cur = None
for n in range(start, end):
    l = lines[n]
    m = re.match(r"### (8\.\d)", l)
    if m:
        sec = m.group(1)
    if l.startswith("|"):
        cells = split_row(l)
        if cur is None:
            cur = {"section": sec, "header": cells, "rows": [], "line": n + 1}
            tables.append(cur)
        elif set("".join(cells)) <= set("- "):
            pass
        else:
            cur["rows"].append({"line": n + 1, "cells": cells})
    else:
        cur = None
json.dump(tables, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
for t in tables:
    print(t["section"], t["line"], t["header"], len(t["rows"]), {len(r["cells"]) for r in t["rows"]})
