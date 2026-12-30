import sys
from pathlib import Path
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose import tables
d = Path(sys.argv[1])
req = DiagnoseRequest(paths={"header": d/"header.md","brief": d/"brief.md","breakdown": d/"breakdown.csv", "changelog": d/"changelog.csv"}, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
p = prepare(req)
for r in p.computed.relations:
    print(r.ev, r.series, r.onset)
for g in p.gates.events:
    print(tables.gate_line(p.gates, g.ev, final=False)[0][:150])
    print([l for l in tables.gate_line(p.gates, g.ev, final=False) if l.startswith("  4")])
