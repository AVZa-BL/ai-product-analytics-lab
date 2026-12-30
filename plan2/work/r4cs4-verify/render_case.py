import sys
from pathlib import Path
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
d = Path(sys.argv[1])
paths = {"header": d/"header.md","brief": d/"brief.md","breakdown": d/"breakdown.csv","changelog": d/"changelog.csv"}
for opt in ("retention","players"):
    f = d/f"{opt}.csv"
    if f.exists(): paths[opt] = f
req = DiagnoseRequest(paths=paths, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
r = run_diagnosis(req)
print("status", r.status, r.questions)
print(render_markdown(r.diagnosis))
