import sys
sys.path.insert(0,"mut/m1")
from pathlib import Path
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.locations import family_of
import collections
D = Path(__file__).parent/"rate_case"
files = {r: D/f for r,f in (("header","header.md"),("breakdown","breakdown.csv"),("changelog","changelog.csv"))}
req = DiagnoseRequest(paths=files,current=None,base=None,no_model=True,max_repairs=DEFAULT_MAX_REPAIRS)
p = prepare(req)
print("questions", p.questions)
if p.ledger and p.computed:
    c = collections.Counter(family_of(e.location) for e in p.ledger)
    print(dict(c))
    print([ (g.ev,g.state) for g in p.gates.events])
    print("blockers", [b.code for b in p.gates.blockers])
    print("actions", p.gates.actions)
