import time, json
from lib import *
from analyst_iv.proposers import ReplayProposer
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
case = HERE/"case"
req = DiagnoseRequest(paths={"header": case/"header.md", "breakdown": case/"breakdown.csv", "brief": case/"brief.md"}, current=None, base=None, no_model=False, max_repairs=2)
t=time.time(); prepare(req); print("prepare: %.2f s" % (time.time()-t))
calls=[]
class Rec:
    def __init__(self, m, d): self.i = ReplayProposer({"mapping": m, "draft": d})
    def propose(self, r): calls.append(r.stage); return self.i.propose(r)
bad = {"sentences": [IOS_WRONG()]}
bad = json.dumps(with_ids(bad))
t=time.time()
res = run_diagnosis(req, Rec(["junk", "junk", GOOD_MAPPING], [bad, bad, bad, bad, bad]), on_attempt=print)
print("calls", len(calls), calls, "status", res.status, "dropped", [d.sentence.id for d in res.diagnosis.dropped], "%.2f s" % (time.time()-t))
