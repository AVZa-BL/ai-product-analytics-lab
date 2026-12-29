import sys, time, subprocess, resource
sys.path.insert(0,'.')
from t08_gen import build
C, V = int(sys.argv[1]), int(sys.argv[2]); tag = f"c{C}v{V}"
fs = build(C, V, tag)
cmd = [sys.executable, "-m", "analyst_iv_diagnose", "diagnose", "--header", str(fs["header"]), "--brief", str(fs["brief"]), "--breakdown", str(fs["breakdown"]), "--changelog", str(fs["changelog"]), "--retention", str(fs["retention"]), "--no-model", "--out", f"hostile/{tag}/out", "--force"]
t = time.time()
r = subprocess.run(cmd, capture_output=True, text=True, timeout=1500)
dt = time.time() - t
import os
sz = os.path.getsize(f"hostile/{tag}/retention.csv")
print(f"C={C} V={V} values={C*V} rc={r.returncode} {dt:.1f}s file={sz:,}B out={len(r.stdout)+len(r.stderr):,}B :: {(r.stderr or r.stdout).strip().splitlines()[-1][:200]}")
