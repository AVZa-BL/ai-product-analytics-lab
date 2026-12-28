import sys
from pathlib import Path
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.locations import family_of, parse

folder = Path(sys.argv[1])
roles = {"header":"header.md","breakdown":"breakdown.csv","brief":"brief.md","changelog":"changelog.csv"}
req = DiagnoseRequest(paths={r: folder/f for r,f in roles.items()}, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
p = prepare(req)
print(type(p).__name__, p.questions if hasattr(p,'questions') else '')
for e in p.ledger:
    fam = family_of(e.location)
    if fam in ("relation","candidates","coverage","event"):
        print(e.id, e.location, '|', e.text, '|', 'W' if e.withheld else '')
