import sys, subprocess, collections
from pathlib import Path
sys.path.insert(0,'.')
from tests.case_data import file_set
fs = dict(file_set("A"))
lines = Path(fs["breakdown"]).read_text().splitlines()
head = lines[0].split(","); ci = head.index("country"); vi = head.index("value")
out = [lines[0]]
# split ROW into 12 countries c01..c12 (values divided), plus one real value "(other)" among them
names = [f"c{n:02d}" for n in range(1, 12)] + ["(other)"]
for l in lines[1:]:
    c = l.split(",")
    if c[ci] != "ROW": out.append(l); continue
    v = int(c[vi])
    share = [v // 12] * 12; share[0] += v - sum(share)
    for n, s in zip(names, share):
        c2 = list(c); c2[ci] = n; c2[vi] = str(s); out.append(",".join(c2))
Path("variants/other2/breakdown.csv").write_text("\n".join(out) + "\n")
f = dict(fs); f["breakdown"] = "variants/other2/breakdown.csv"
cmd = [sys.executable, "-m", "analyst_iv_diagnose", "diagnose", "--header", str(f["header"]), "--brief", str(f["brief"]), "--breakdown", str(f["breakdown"]), "--changelog", str(f["changelog"]), "--no-model", "--out", "variants/other2/out", "--force"]
r = subprocess.run(cmd, capture_output=True, text=True); print(r.returncode, r.stdout[-100:], r.stderr[-800:])
