import sys
from pathlib import Path
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
d = Path(sys.argv[1])
req = DiagnoseRequest(paths={"header": d/"header.md","brief": d/"brief.md","breakdown": d/"breakdown.csv"}, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
r = run_diagnosis(req)
print("status", r.status)
for line in render_markdown(r.diagnosis).splitlines():
    if "no onset" in line or "onset" in line and "condition 4" in line:
        print(line)
