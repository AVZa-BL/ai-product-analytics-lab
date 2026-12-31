#!/usr/bin/env python3
"""Independent re-check of the verified gap verdicts of one tranche: for every gap id, apply the mutant in DEST,
run the named test (it must FAIL on an assertion), reset DEST. Usage: python3 -I chk_gaps.py TRANCHE_DIR DEST"""
import json, subprocess, sys, glob
from pathlib import Path
T, D = Path(sys.argv[1]), sys.argv[2]
HERE = Path(__file__).parent
res = T / "results.jsonl"
rows = []
for f in sorted(glob.glob(str(T / "out" / "*" / "verify.json"))):
    for r in json.load(open(f))["results"]:
        if r["final_verdict"] == "gap":
            rows.append(r)
# optional 3rd argument: a chk-gaps output file whose KILLS/NOKILL ids are skipped (resume after an interrupted run)
done = set()
if len(sys.argv) > 3:
    for l in open(sys.argv[3]):
        if l.startswith(("KILLS", "NOKILL")):
            done.add(l.split()[1])
rows = [r for r in rows if r["id"] not in done]
def cls(*a):
    return subprocess.run([sys.executable, "-I", str(HERE / "cls.py"), *a], capture_output=True, text=True)
bad = 0
for r in rows:
    i, test = r["id"], r["test"]
    cls("reset", D)
    a = cls("apply", D, str(res), i)
    if a.returncode:
        print("APPLYFAIL", i, a.stderr[-200:], flush=True); bad += 1; continue
    p = cls("test", D, "-x", "-q", "--no-header", test)
    cls("reset", D)
    out = p.stdout + p.stderr
    last = [l for l in out.splitlines() if l.strip()][-1] if out.strip() else ""
    ok = p.returncode == 1 and "AssertionError" in out or (p.returncode == 1 and "assert" in out)
    print(("KILLS " if ok else "NOKILL "), i, "|", test.split("::")[-1][:60], "|", last[:90], flush=True)
    if not ok: bad += 1
print("gap rows", len(rows), "not confirmed", bad)
