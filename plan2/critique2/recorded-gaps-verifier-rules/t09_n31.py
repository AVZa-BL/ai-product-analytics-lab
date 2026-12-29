import sys, subprocess, datetime as dt, re
from pathlib import Path
sys.path.insert(0,'.')
from tests.case_data import file_set
fs = dict(file_set("A"))
lines = Path(fs["breakdown"]).read_text().splitlines()
head = lines[0]; rows = [l.split(",") for l in lines[1:]]
pi = head.split(",").index("period")
dates = sorted({r[pi] for r in rows}); first = dt.date.fromisoformat(dates[0])
weeks = int(sys.argv[1]) if len(sys.argv) > 1 else 33
start = dt.date(2026,11,23) - dt.timedelta(days=7*(weeks-1))
out = [head]
d = start
byday = {}
for r in rows: byday.setdefault(r[pi], []).append(r)
n = (first - start).days
pre = []
for k in range(n):
    day = start + dt.timedelta(days=k)
    src = first + dt.timedelta(days=k % 98)   # cycle the 14 weeks of the case
    for r in byday[src.isoformat()]:
        r2 = list(r); r2[pi] = day.isoformat(); pre.append(",".join(r2))
out += pre + lines[1:]
Path("variants/n31/breakdown.csv").write_text("\n".join(out)+"\n")
f = dict(fs); f["breakdown"] = "variants/n31/breakdown.csv"
cmd = [sys.executable, "-m", "analyst_iv_diagnose", "diagnose", "--header", str(f["header"]), "--brief", str(f["brief"]), "--breakdown", str(f["breakdown"]), "--changelog", str(f["changelog"]), "--no-model", "--out", "variants/n31/out", "--force"]
r = subprocess.run(cmd, capture_output=True, text=True); print(r.returncode, r.stdout[-120:], r.stderr[-300:])
