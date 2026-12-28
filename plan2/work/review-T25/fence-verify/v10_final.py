import sys, os, difflib; sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(__file__))
from dataclasses import replace
from h import case, clean_replay
from analyst_iv.proposers import ReplayProposer
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.report import render_markdown, missing_blockers
d = case("r10")
req = DiagnoseRequest(paths={"header": d/"header.md","brief": d/"brief.md","breakdown": d/"breakdown.csv"}, current=None, base=None, no_model=False, max_repairs=2)
res = run_diagnosis(req, ReplayProposer(clean_replay(d)))
a = render_markdown(res.diagnosis)
b = render_markdown(replace(res.diagnosis, replay_origin="hand-written"))
diff = [l for l in difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++","---")]
print(len(diff), "differing lines"); [print("  ", l[:120]) for l in diff]
from analyst_iv_diagnose.gates import blockers_printed
from analyst_iv_diagnose.tables import blocker_line
must = tuple(blocker_line(x) for x in blockers_printed(res.diagnosis.gates))
print("missing blockers in unchecked-origin text:", missing_blockers(a, must), "| in written text:", missing_blockers(b, must))
