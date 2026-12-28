import json, sys
from lib import *
from analyst_iv.proposers import ReplayProposer
import analyst_iv_diagnose.diagnose as d
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
case = HERE/"case"
def go(mutate):
    if mutate:
        real = d.closed_sets
        d.closed_sets = lambda l, h, g, *, has_brief: real(l, h, g, has_brief=True)
    req = DiagnoseRequest(paths={"header": case/"header.md", "breakdown": case/"breakdown.csv"}, current=None, base=None, no_model=False, max_repairs=2)
    seen=[]
    class Rec:
        def propose(self, r): seen.append(r); raise SystemExit
    try: run_diagnosis(req, Rec(), on_attempt=lambda s: None)
    except SystemExit: pass
    return seen[0]
a = go(False)
import importlib; importlib.reload(d)
b = go(True)
print("stage", a.stage, b.stage)
print("system equal:", a.system == b.system, "content equal:", a.content == b.content, "schema equal:", a.schema == b.schema)
print("premise in schema (real):", "premise" in json.dumps(a.schema), "| (mutant):", "premise" in json.dumps(b.schema))
print("premise in content (real):", "premise" in a.content, "(mutant)", "premise" in b.content)
