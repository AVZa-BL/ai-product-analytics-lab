#!/usr/bin/env python3
"""Check the MERGED gap test files against the mutants they are designated for.

  python3 -I chk_merged.py DEST RESULTS.jsonl DESIGNATION.json [--only-file NAME]

DEST must be an ABSOLUTE path to a prep copy (cls.py prep) that already holds the merged test files in DEST/tests.
DESIGNATION.json is a list of {"id": mutant id, "file": "test_xxx.py"}: the merged file that must kill that mutant
on its own. RESULTS.jsonl holds the rows of the mutants (latest row per id; any file of ids works).

Step 1: each merged file passes on the unmutated code, twice, with the same count (a failure or a change stops the check).
Step 2: for every designated id the mutant is applied and ONLY the named file is run (all tests, no -x). The run must
FAIL on a test (rc 1). A collection error (rc 2), a crash of pytest or a timeout is NOKILL. The copy is reset after each mutant.
Step 3: every test (every parametrize case) of every file that failed for no designated mutant is printed as IDLE:
nothing is missed without it (CLAUDE.md), so it is a candidate to delete.
Prints KILLS / NOKILL per id with the failing node ids, and a last line `designated N not killed M idle K`.
"""
import json, re, subprocess, sys
from pathlib import Path

D = sys.argv[1]
res = Path(sys.argv[2])
des = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
only = sys.argv[sys.argv.index("--only-file") + 1] if "--only-file" in sys.argv else None
if only:
    des = [d for d in des if d["file"] == only]
HERE = Path(__file__).parent
FAILED = re.compile(r"^FAILED (\S+)")


def cls(*a, timeout=1800):
    return subprocess.run([sys.executable, "-I", str(HERE / "cls.py"), *a], capture_output=True, text=True, timeout=timeout)


def nodes(f):
    # cls.py already adds one -q; a second one makes pytest print "file: count" and no node ids
    p = cls("test", D, "--collect-only", f"tests/{f}")
    ids = [l.strip() for l in p.stdout.splitlines() if "::" in l]
    assert ids, "no node ids collected for " + f + ": " + p.stdout[-300:]
    return ids


files = sorted({d["file"] for d in des})
cls("reset", D)
bad = 0
collected = {}
for f in files:
    outs = []
    for k in (1, 2):
        p = cls("test", D, "-q", "--no-header", f"tests/{f}")
        last = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()]
        outs.append((p.returncode, last[-1] if last else ""))
    ok = all(rc == 0 for rc, _ in outs) and outs[0][1].split(" in ")[0] == outs[1][1].split(" in ")[0]
    print(("PASSES " if ok else "ORIGFAIL "), f, "|", outs[0][1][:80], flush=True)
    if not ok:
        bad += 1
    collected[f] = nodes(f)
if bad:
    print("original run failed for", bad, "files; mutants not run")
    sys.exit(2)

nk = 0
failing = {f: set() for f in files}
for d in des:
    cls("reset", D)
    a = cls("apply", D, str(res), d["id"])
    if a.returncode:
        print("APPLYFAIL", d["id"], a.stderr[-200:], flush=True)
        nk += 1
        continue
    try:
        p = cls("test", D, "-q", "--no-header", f"tests/{d['file']}")
        rc, out = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        rc, out = -9, "timeout"
    cls("reset", D)
    failed = [m.group(1) for l in out.splitlines() if (m := FAILED.match(l))]
    ok = rc == 1 and bool(failed)
    failing[d["file"]].update(failed)
    print(("KILLS " if ok else "NOKILL "), d["id"], "|", d["file"], "|", len(failed), "failing:", ", ".join(x.split("::", 1)[-1][:60] for x in failed[:3]), flush=True)
    if not ok:
        nk += 1
idle = 0
for f in files:
    for n in collected[f]:
        if n not in failing[f]:
            idle += 1
            print("IDLE", n, flush=True)
print("designated", len(des), "not killed", nk, "idle", idle)
