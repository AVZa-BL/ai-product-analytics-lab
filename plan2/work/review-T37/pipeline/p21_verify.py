import sys, json, copy
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from p14_replay import prepared, REPLAY, PROJ
from tests.case_data import file_set
from tests.rules_harness import id_of
from analyst_iv_diagnose import draft
from analyst_iv_diagnose.draft import closed_sets
from analyst_iv_diagnose.verify import verify
from pathlib import Path
rows = json.load(open(Path(PROJ, "tests/data/rules/contrast.json")))
row = next(r for r in rows if r["id"] == "D16-order" and r["fixture"] == "case")
run_ = prepared(file_set("B"))
closed = closed_sets(run_.ledger, run_.header, run_.gates, has_brief=True)
base = copy.deepcopy(REPLAY["draft"][0]["sentences"])
inv = base[-2]
own = {k: v for k, v in row.items() if k not in ("id", "ok", "why", "fixture", "others", "prior")}
for label, sents in (("shipped inv + row", [inv, own]), ("row alone", [own])):
    ans = {"sentences": [{**s, "cites": [id_of(run_.ledger, c) for c in s["cites"]]} for s in sents]}
    rep = draft.parse_report(json.dumps(ans), closed)
    probs = verify(rep, run_.ledger, run_.gates, closed)
    print(label, [(p.where, p.code, p.message[:200]) for p in probs])
