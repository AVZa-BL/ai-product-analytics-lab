import sys, json
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.report import render_markdown
from analyst_iv.proposers import ReplayProposer
from tests.test_end_to_end import saved, with_ids, case_run
from tests.case_data import file_set

# my own draft: one sentence with two wrong figures (two D2 problems of the same code and place)
clean = saved("clean")
body = [s for s in clean["draft"][0]["sentences"]]
s_ = dict(body[1])
print("template sentence:", {k: s_[k] for k in ("section", "kind", "text", "cites")})
bad = dict(s_); bad["text"] = "Daily active players fell 11.11% from 5,000.0 to 4,444.4."
answers = {"sentences": [bad]}
ans = with_ids(answers)
rp = ReplayProposer({"mapping": clean["mapping"], "draft": [ans, ans, ans]})
files = file_set("A")
res = run_diagnosis(DiagnoseRequest(paths={r: files[r] for r in ("header", "breakdown", "brief")}, current=None, base=None, no_model=False, max_repairs=2), rp)
print("status", res.status)
md = render_markdown(res.diagnosis)
i = md.index("## Not supported")
print(md[i:i+400].split("## Provenance")[0])
for d in res.diagnosis.dropped:
    print([ (p.code, p.where) for p in d.problems])
