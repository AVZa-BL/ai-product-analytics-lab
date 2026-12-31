#!/usr/bin/env python3
"""Summarise the tool-made mutation run: counts per module and per verdict.

  python3 -I mut_summary.py RESULTS.jsonl OUT.json TRANCHE_DIR [TRANCHE_DIR ...]

Reads the LATEST row per id of RESULTS (the run's append log) and the final verdicts of every tranche
(TRANCHE_DIR/out/*/verify.json). Prints a table; writes OUT.json.
"""
import collections, glob, json, sys
from pathlib import Path

results, out, tranches = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
latest = {}
for line in results.read_text(encoding="utf-8").splitlines():
    if line.strip():
        row = json.loads(line)
        latest[row["id"]] = row

def final_status(r):
    """killed / survived / timeout / error / uncovered after the confirm, and 'unconfirmed' while the confirm is open."""
    if r["status"] == "survived" and not r.get("confirm"):
        return "unconfirmed"
    if r.get("confirm") == "killed":
        return "killed"
    return r["status"]

verdict = {}
for t in tranches:
    for f in sorted(glob.glob(str(Path(t) / "out" / "*" / "verify.json"))):
        for r in json.load(open(f))["results"]:
            verdict[r["id"]] = r

mods = collections.defaultdict(collections.Counter)
tot = collections.Counter()
for i, r in latest.items():
    m = r["module"].replace("analyst_iv_diagnose/", "")
    st = final_status(r)
    mods[m]["mutants"] += 1
    mods[m][st] += 1
    tot["mutants"] += 1
    tot[st] += 1
    if i in verdict:
        v = verdict[i]["final_verdict"]
        key = "gap-" + verdict[i]["severity"] if v == "gap" else v
        mods[m][key] += 1
        tot[key] += 1
        mods[m]["judged"] += 1
        tot["judged"] += 1
cols = ["mutants", "killed", "survived", "unconfirmed", "timeout", "error", "uncovered", "judged",
        "equivalent", "unreachable", "unpinned-text", "gap-result", "gap-format", "gap-minor", "unclear"]
print("%-24s" % "module", *["%7s" % c[:7] for c in cols])
for m in sorted(mods):
    print("%-24s" % m, *["%7d" % mods[m][c] for c in cols])
print("%-24s" % "TOTAL", *["%7d" % tot[c] for c in cols])
out.write_text(json.dumps({"total": tot, "modules": mods}, indent=1, sort_keys=True), encoding="utf-8")
