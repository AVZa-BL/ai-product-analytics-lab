#!/usr/bin/env python3
"""Compare the files each section quotes (<!-- file: PATH -->, in task order) with modifies_existing of final.json.
usage: check_modifies.py final.json sections_dir"""
import json, re, sys, pathlib
final = json.load(open(sys.argv[1], encoding="utf-8"))
sec = pathlib.Path(sys.argv[2])
mods = {t["id"]: set(t["modifies_existing"]) for t in final["tasks"]}
seen = {}
problems = 0
for tid in sorted(mods, key=lambda x: int(x[1:])):
    f = sec / f"{tid}.md"
    if not f.exists():
        continue
    quoted = []
    for line in f.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"<!-- file: (\S+) -->", line)
        if m and m.group(1) not in quoted:
            quoted.append(m.group(1))
    again = {p for p in quoted if p in seen}
    must = again - mods[tid]
    extra = mods[tid] - again
    for p in sorted(must):
        print(f"{tid}: quotes {p} (first made by {seen[p]}) but does not list it in modifies_existing"); problems += 1
    for p in sorted(extra):
        print(f"{tid}: lists {p} in modifies_existing but does not quote it as an earlier file (note only)")
    for p in quoted:
        seen.setdefault(p, tid)
print("problems:", problems)
