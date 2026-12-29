import re, json, glob, collections
C = open("../../base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md").read().splitlines()
# section 8: from "## 8" to "## 9"
s = next(i for i,l in enumerate(C) if l.startswith("## 8"))
e = next(i for i,l in enumerate(C) if l.startswith("## 9"))
sec = C[s:e]
quotes = []
for off, l in enumerate(sec):
    if not l.startswith("|"): continue
    cells = l.split(" | ")
    for cell in cells:
        for m in re.finditer(r"“([^”]+)”", cell):
            quotes.append((s+off+1, m.group(1)))
print("quoted strings in section 8 table lines:", len(quotes), "distinct", len({q for _, q in quotes}))
rules = []
for f in sorted(glob.glob("copy/tests/data/rules/*.json")):
    rows = json.load(open(f))
    for r in rows: rules.append((f.split('/')[-1], r))
print("rule rows:", len(rules), "distinct texts", len({r['text'] for _, r in rules}))
texts = {r['text'] for _, r in rules}
miss = [(ln, q) for ln, q in quotes if q not in texts]
print("quotes with no rule row of the same text:", len(miss), "distinct", len({q for _, q in miss}))
for ln, q in miss[:40]: print("  ", ln, q[:150])
