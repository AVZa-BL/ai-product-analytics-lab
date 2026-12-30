#!/usr/bin/env python3
"""F24 scratch: per task, how many of the 164 distinct records of the contract's example export have a row
of the same text and verdict in the rule data files as that task's sections quote them (the latest quote at
or before the task). Usage: python3 -I era_count.py [source]   source = sections (default) or sandbox."""
import json, re, sys, collections, unicodedata, glob, os
from pathlib import Path
P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
norm = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()
ex = json.load(open(P2 / "ground/oracle-reuse/data/examples.json"))
records = [e for e in ex if not e["repeat_of"]]
assert len(records) == 164
era: dict[str, str] = {}
RULES = "analyst-iv-diagnose/tests/data/rules/"
def count(files):
    rows = []
    for name, text in files.items():
        for r in json.loads(text):
            rows.append(r)
    have = {(norm(r["text"]), r["ok"]) for r in rows}
    got = [e for e in records if (norm(e["text"]), e["ok"]) in have]
    nbat = sorted(r["battery"] for r in rows if "battery" in r)
    return len(rows), len(got), sum(1 for r in rows if r["ok"]), nbat
for p in sorted((P2 / "sections").glob("T[0-9][0-9].md")):
    t = p.stem
    for m in BLOCK.finditer(p.read_text(encoding="utf-8")):
        if m.group("path").startswith(RULES) and m.group("path").endswith(".json"):
            assert m.group("kind") == "file", (t, m.group("kind"), m.group("path"))
            era[m.group("path")] = m.group("body") or ""
    if era:
        n, got, ok, bat = count(era)
        print(t, "files", len(era), "rows", n, "records with a row", got, "pass rows", ok, "battery", len(bat))
