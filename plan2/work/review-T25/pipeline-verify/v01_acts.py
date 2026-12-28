import sys, json
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv.proposers import ReplayProposer
from tests.test_end_to_end import saved, with_ids
from tests.case_data import file_set
import analyst_iv_diagnose.tables as tables
print("tables.free_text_notice exists:", hasattr(tables, "free_text_notice"))
clean = saved("clean")
recs = [s for s in clean["draft"][0]["sentences"] if s["section"] == "recommendations"]
print("template recommendation:", json.dumps({k: v for k, v in recs[0].items() if k != "expect"})[:400])
files = file_set("A")
from analyst_iv.proposers import ProposerError
def go(**over):
    s = {**recs[0], **over}
    ans = with_ids({"sentences": [s]})
    rp = ReplayProposer({"mapping": clean["mapping"], "draft": [ans, ans, ans]})
    try:
        res = run_diagnosis(DiagnoseRequest(paths={r: files[r] for r in ("header", "breakdown", "brief")}, current=None, base=None, no_model=False, max_repairs=2), rp)
    except ProposerError as e:
        print(over, "-> ProposerError", str(e)[:200]); return
    kept = [x.kind for x in res.diagnosis.kept.sentences]
    print(over, "->", res.status, "kept kinds:", kept, "| problems:", [(p.code, p.message[:70]) for d in res.diagnosis.dropped for p in d.problems])
go(kind="acts", action="product_action", cause_kind="release")
go(kind="acts", action="provide_data")
go(kind="acts", action="investigate")
go(kind="acts", action="provide_data", cause_kind="release")
