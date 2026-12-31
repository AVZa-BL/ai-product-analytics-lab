import json, subprocess, sys, glob, re
from pathlib import Path
T, D, outf = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
HERE = Path(__file__).parent
ids = [l.split()[1] for l in open(outf) if l.startswith("NOKILL")]
rows = {}
for f in sorted(glob.glob(str(T / "out" / "*" / "verify.json"))):
    for r in json.load(open(f))["results"]:
        rows[r["id"]] = r
def cls(*a):
    return subprocess.run([sys.executable, "-I", str(HERE / "cls.py"), *a], capture_output=True, text=True)
for i in ids:
    r = rows[i]
    cls("reset", D); cls("apply", D, str(T / "results.jsonl"), i)
    p = cls("test", D, "-x", "-q", "--no-header", "--tb=line", r["test"])
    cls("reset", D)
    out = (p.stdout + p.stderr)
    errs = [l for l in out.splitlines() if re.search(r"Error|DID NOT RAISE|assert|Failed", l)]
    print(i, "| rc", p.returncode, "|", (errs[:2] or ["(none)"])[0][:200], flush=True)
