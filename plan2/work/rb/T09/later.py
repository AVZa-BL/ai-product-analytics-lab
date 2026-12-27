"""For each survivor: does a test of a later task refuse it? Whole suite of the reference tree, one change at a time."""
import json, re, shutil, subprocess, sys, os
from pathlib import Path
sys.argv = [sys.argv[0], "__none__"]          # import the mutant list without running mut.py's main
src = Path("mut.py").read_text().replace("\nmain()\n", "\n")
ns = {"__file__": str(Path("mut.py").resolve())}
exec(compile(src, "mut.py", "exec"), ns)
M, PY = ns["M"], ns["PY"]
REF = Path("../../../rebase/reference/tree").resolve()
FULL = Path("fulltree").resolve()
if FULL.exists(): shutil.rmtree(FULL)
shutil.copytree(REF, FULL, ignore=shutil.ignore_patterns("__pycache__"))
res = json.load(open("results.json"))
survivors = {r["change"] for r in res if not r["caught"] and r["file"].startswith("src/")}
out = {}
for file, old, new, desc, tests in M:
    if desc not in survivors: continue
    s = (REF / file).read_text()
    if s.count(old) != 1:
        print("SKIP", desc); continue
    (FULL / file).write_text(s.replace(old, new))
    try:
        p = subprocess.run([str(PY), "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider"], cwd=FULL,
                           env=dict(os.environ, PYTHONPATH="src", PYTHONDONTWRITEBYTECODE="1"),
                           capture_output=True, text=True, timeout=900)
    finally:
        (FULL / file).write_text(s)
    o = p.stdout + p.stderr
    first = next((l.split(" ", 1)[1].split(" - ")[0] for l in o.splitlines() if l.startswith(("FAILED ", "ERROR "))), None)
    out[desc] = first if p.returncode else None
    print("refused by" if p.returncode else "SURVIVES", "|", desc, "|", first, flush=True)
json.dump(out, open("later.json", "w"), indent=1)
