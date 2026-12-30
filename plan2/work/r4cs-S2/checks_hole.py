import sys
from pathlib import Path
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
d = Path(sys.argv[1])
req = DiagnoseRequest(paths={"header": d/"header.md","brief": d/"brief.md","breakdown": d/"breakdown.csv", "changelog": d/"changelog.csv"}, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
p = prepare(req)
for c in p.gates.checks:
    print(c.name, c.state, c.reason[:150] if c.reason else "")
