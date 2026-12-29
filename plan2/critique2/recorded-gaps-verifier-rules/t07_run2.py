import sys, subprocess, shutil
from pathlib import Path
sys.path.insert(0,'.')
from tests.case_data import file_set
fs = dict(file_set("A"))
shutil.copy(fs["breakdown"], "variants/country/breakdown.csv")
f = dict(fs); f["breakdown"]="variants/country/breakdown.csv"
cmd = [sys.executable, "-m", "analyst_iv_diagnose", "diagnose", "--header", str(f["header"]), "--brief", str(f["brief"]), "--breakdown", str(f["breakdown"]), "--changelog", str(f["changelog"]), "--no-model", "--out", "variants/country/out", "--force"]
r = subprocess.run(cmd, capture_output=True, text=True); print(r.returncode, r.stdout[-200:], r.stderr[-300:])
