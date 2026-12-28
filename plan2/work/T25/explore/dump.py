import json, sys
sys.path.insert(0, '.')
from tests.case_data import file_set
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.premise import PremiseQuotes
from analyst_iv_diagnose import draft
from analyst_iv_diagnose.gates import statement
files = file_set('A')
print({k: str(v) for k, v in files.items()})
print(files['brief'].read_text())
print(files['header'].read_text())
Q = PremiseQuotes(size="fell 8% week over week", direction="fell 8% week over week", segment="iOS looks worst", cause="the new tutorial that shipped in iOS 3.4 caused it", other_metric="D1 retention also looks down", paragraph_of=dict.fromkeys(("size","direction","segment","cause","other_metric"), 2))
req = DiagnoseRequest(paths={r: files[r] for r in ('header','brief','breakdown')}, current=None, base=None, no_model=False, max_repairs=2)
p = prepare(req, Q)
open('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/T25/explore/ledger.txt','w').write(p.ledger.render())
closed = draft.closed_sets(p.ledger, p.header, p.gates, has_brief=True)
print(closed)
print('\n'.join(statement(p.gates)))
