import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.case_data import file_set
from tests import recipes, rules_harness
from analyst_iv_diagnose.locations import parse
res = {}
for seed in (44, 1, 2):
    made = rules_harness._run(recipes.Data(files=file_set("A", seed)))
    ent = {e.location: e.text for e in made.ledger}
    res[seed] = ent
keys = [k for k in res[44] if 'ev="ev5"' in k]
for k in keys:
    vals = [res[s].get(k) for s in (44, 1, 2)]
    flag = "" if len(set(vals)) == 1 else "   <-- differs"
    print(k.replace('metric="Daily active players"|', '')[:75], vals, flag)
