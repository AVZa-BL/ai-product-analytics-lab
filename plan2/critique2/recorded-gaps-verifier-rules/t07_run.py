import sys, subprocess, os
from pathlib import Path
sys.path.insert(0,'.')
from tests.case_data import file_set
fs = dict(file_set("A"))
for tag in ("crossed", "total"):
    f = dict(fs); f["breakdown"] = Path("variants")/tag/"breakdown.csv"
    out = Path("variants")/tag/"out"
    cmd = [sys.executable, "-m", "analyst_iv_diagnose", "diagnose", "--header", str(f["header"]), "--brief", str(f["brief"]), "--breakdown", str(f["breakdown"]), "--changelog", str(f["changelog"]), "--no-model", "--out", str(out), "--force"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(tag, r.returncode, r.stdout[-300:], r.stderr[-300:])
