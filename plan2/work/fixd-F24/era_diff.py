import json, re, sys, unicodedata
from pathlib import Path
P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
norm = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()
ex = [e for e in json.load(open(P2 / "ground/oracle-reuse/data/examples.json")) if not e["repeat_of"]]
RULES = "analyst-iv-diagnose/tests/data/rules/"
def eras():
    era = {}
    out = {}
    for p in sorted((P2 / "sections").glob("T[0-9][0-9].md")):
        for m in BLOCK.finditer(p.read_text(encoding="utf-8")):
            if m.group("path").startswith(RULES) and m.group("path").endswith(".json"):
                era[m.group("path")] = json.loads(m.group("body") or "[]")
        out[p.stem] = {k: list(v) for k, v in era.items()}
    return out
E = eras()
a, b = sys.argv[1], sys.argv[2]
def recs(files):
    have = {(norm(r["text"]), r["ok"]) for rows in files.values() for r in rows}
    return {e["cell"] for e in ex if (norm(e["text"]), e["ok"]) in have}
ra, rb = recs(E[a]), recs(E[b])
print(a, len(ra), b, len(rb), "gained cells", sorted(rb - ra), "lost", sorted(ra - rb))
for k in sorted(set(E[a]) | set(E[b])):
    ta = {(norm(r["text"]), r["ok"], r["id"]) for r in E[a].get(k, [])}
    tb = {(norm(r["text"]), r["ok"], r["id"]) for r in E[b].get(k, [])}
    if ta != tb:
        print(k.split('/')[-1], "rows", len(E[a].get(k, [])), "->", len(E[b].get(k, [])), "new/changed", len(tb - ta), "gone", len(ta - tb))
        for x in sorted(tb - ta)[:30]: print("    +", x[2], x[1], x[0][:90])
        for x in sorted(ta - tb)[:30]: print("    -", x[2], x[1], x[0][:90])
