"""Scratch: resolve a replay's locations against the case ledger and run every check."""
import json, sys, inspect
sys.path.insert(0, '.')
from tests.case_data import file_set
from tests.rules_harness import checks, id_of
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.premise import PremiseQuotes
from analyst_iv_diagnose import draft
files = file_set('A')
Q = PremiseQuotes(size="fell 8% week over week", direction="fell 8% week over week", segment="iOS looks worst", cause="the new tutorial that shipped in iOS 3.4 caused it", other_metric="D1 retention also looks down", paragraph_of=dict.fromkeys(("size","direction","segment","cause","other_metric"), 2))
req = DiagnoseRequest(paths={r: files[r] for r in ('header','brief','breakdown')}, current=None, base=None, no_model=False, max_repairs=2)
p = prepare(req, Q)
closed = draft.closed_sets(p.ledger, p.header, p.gates, has_brief=True)
data = json.load(open(sys.argv[1]))
which = int(sys.argv[2]) if len(sys.argv) > 2 else 0
answer = data["draft"][which]
resolved = {"sentences": [{**s, "cites": [id_of(p.ledger, c) for c in s["cites"]]} for s in answer["sentences"]]}
report = draft.parse_report(json.dumps(resolved), closed)
avail = {"report": report, "ledger": p.ledger, "closed": closed, "gates": p.gates}
problems = list(draft.check_sizes(report))
for name, check in checks():
    wanted = inspect.signature(check).parameters
    problems += check(**{n: avail[n] for n in wanted})
print(len(report.sentences), "sentences;", len(problems), "problems")
for pr in problems:
    print(pr.where, pr.code, pr.message[:300])
