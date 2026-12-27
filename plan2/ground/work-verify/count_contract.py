"""verify: independent count of section 8 rows and example cells, reading the contract text only."""
import re, sys, json
C = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
lines = open(C, encoding="utf-8").read().split("\n")
# section 8 starts at '## 8. Rules', ends at '## 9.'
start = next(i for i, l in enumerate(lines) if l.startswith("## 8. Rules"))
end = next(i for i, l in enumerate(lines) if l.startswith("## 9. "))
sec = None
rows = []   # (section, lineno, cells)
hdr = None
for i in range(start, end):
    l = lines[i]
    m = re.match(r"### (8\.\d)", l)
    if m:
        sec = m.group(1); hdr = None
        continue
    if l.startswith("|"):
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", l.strip())[1:-1]]
        if hdr is None:
            hdr = cells; continue
        if set("".join(cells)) <= set("- "):
            continue
        rows.append((sec, i + 1, hdr, cells))
    else:
        if l.strip() == "":
            pass
# a new table begins after a non-table line -> header reset
# (handled by re-parse below)
tabs = []
cur = None
for i in range(start, end):
    l = lines[i]
    m = re.match(r"### (8\.\d)", l)
    if m: sec = m.group(1)
    if l.startswith("|"):
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", l.strip())[1:-1]]
        if cur is None:
            cur = {"sec": sec, "hdr": cells, "rows": [], "line": i + 1}
            tabs.append(cur)
        elif set("".join(cells)) <= set("- "):
            pass
        else:
            cur["rows"].append((i + 1, cells))
    else:
        cur = None
tot_rows = 0
out = []
for t in tabs:
    hasPF = "Pass" in t["hdr"] and "Fail" in t["hdr"]
    print(f"table sec {t['sec']} line {t['line']} hdr {t['hdr']} rows {len(t['rows'])} pass/fail={hasPF}")
    if not hasPF: continue
    pi, fi = t["hdr"].index("Pass"), t["hdr"].index("Fail")
    for ln, cells in t["rows"]:
        assert len(cells) == len(t["hdr"]), (ln, len(cells), len(t["hdr"]))
        out.append({"sec": t["sec"], "line": ln, "label": cells[0], "pass": cells[pi], "fail": cells[fi]})
print("section-8 rows with a Pass and a Fail column (8.1 to 8.6):", len(out))
from collections import Counter
print(Counter(o["sec"] for o in out))
items = []
for o in out:
    for kind in ("pass", "fail"):
        for n, it in enumerate(o[kind].split("<br>"), 1):
            items.append({"sec": o["sec"], "line": o["line"], "label": o["label"], "kind": kind, "n": n, "text": it.strip()})
print("br-separated items (Pass and Fail cells):", len(items))
json.dump(items, open(sys.argv[1] if len(sys.argv) > 1 else "/dev/null", "w"), ensure_ascii=False, indent=1)
for it in items:
    t = it["text"]
    tag = "SENT" if "“" in t else "OTHER"
    if tag == "OTHER":
        print("  OTHER", it["sec"], it["line"], it["label"], it["kind"], it["n"], "|", t[:110])
print("items with a curly-quoted sentence:", sum("“" in i["text"] for i in items))
