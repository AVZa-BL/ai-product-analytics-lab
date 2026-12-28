import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from analyst_iv.proposers import ProposerError, Response
import analyst_iv_diagnose.diagnose as d
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from tests.case_data import file_set

class Rec:
    def __init__(self): self.seen = []
    def propose(self, request):
        self.seen.append(request)
        raise ProposerError("stop here")

def go(roles, force=None):
    files = file_set("A")
    orig = d.closed_sets
    if force is not None:
        d.closed_sets = lambda l, h, g, *, has_brief: orig(l, h, g, has_brief=force)
    rec = Rec()
    try:
        run_diagnosis(DiagnoseRequest(paths={r: files[r] for r in roles}, current=None, base=None, no_model=False, max_repairs=2), rec)
    except ProposerError:
        pass
    finally:
        d.closed_sets = orig
    return rec.seen

def sections(req):
    sch = req.schema
    return json.dumps(sch)

real = go(("header", "breakdown"))
mut = go(("header", "breakdown"), force=True)
print("no-brief: calls real", [r.stage for r in real], "mutant", [r.stage for r in mut])
print("system equal", real[0].system == mut[0].system, "content equal", real[0].content == mut[0].content, "schema equal", real[0].schema == mut[0].schema)
print("premise in schema real:", '"premise"' in json.dumps(real[0].schema), "mutant:", '"premise"' in json.dumps(mut[0].schema))
# with brief both
wb = go(("header", "breakdown", "brief"))
print("with brief first call stage:", [r.stage for r in wb])
