import sys
H='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests/'
sys.path.insert(0,H+'copy'); sys.path.insert(0,H+'copy/src')
import json
from tests.rules_harness import fixture, load_rows
import tests.test_retention_words as W
rows=json.load(open(H+'copy/tests/data/rules/retention_words.json'))
def built(name,clause):
    row=W.met("D13",fixture_name="case")
    text=row["text"].replace(W.CLAUSES["statement"],W.CLAUSES[clause])
    right=W.ALLOWED[name]==clause
    wanted={**row,"fixture":name,"text":text,"ok":right,"why":"D13 installs clause"}
    held={e.location for e in fixture(name).ledger}
    wanted["cites"]=[c for c in wanted["cites"] if c in held]
    return wanted
for idx,(name,clause) in {15:('weekcohorts','none'),40:('case','daily'),12:('case','statement'),13:('weekcohorts','daily')}.items():
    r=rows[idx-1]; b=built(name,clause)
    same={k:(r[k]==b[k]) for k in ('text','fixture','ok','why','cites','event','age','cause_kind','predicts','check','action','expect','others','prior')}
    print(idx,(name,clause),'differs in:',[k for k,v in same.items() if not v])
for idx,(name,clause) in {15:('weekcohorts','none'),40:('case','daily')}.items():
    r=rows[idx-1]; b=built(name,clause)
    print(idx,'row-only cites:',[c for c in r['cites'] if c not in b['cites']][:5],'| matrix-only:',[c for c in b['cites'] if c not in r['cites']][:5], len(r['cites']),len(b['cites']))
