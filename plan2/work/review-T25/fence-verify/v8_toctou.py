import sys, os, json, hashlib; sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(__file__))
from pathlib import Path
from h import case, PROJECT, clean_replay
from analyst_iv.proposers import ReplayProposer, Response
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.report import render_json
d = case("r8")
R = clean_replay(d); R["draft"] = R["draft"]*4
brief = d/"brief.md"
orig = brief.read_text()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:12]
print("sha before:", sha(brief))
class P:
    def __init__(self): self.inner = ReplayProposer(R); self.requests=[]
    def propose(self, req):
        self.requests.append(req)
        resp = self.inner.propose(req)
        if req.stage == "mapping":   # the user saves the brief while the premise model works
            brief.write_text(orig.replace("We think the new tutorial that shipped in iOS 3.4 caused it", "We think the holiday sale that ended on Monday caused it"))
        return resp
p = P()
req = DiagnoseRequest(paths={"header": d/"header.md","brief": brief,"breakdown": d/"breakdown.csv"}, current=None, base=None, no_model=False, max_repairs=2)
try:
    res = run_diagnosis(req, p)
    js = json.loads(render_json(res.diagnosis))
    print("status", res.status, "| dropped:", [(x.section if hasattr(x,"section") else x) for x in res.diagnosis.dropped][:5] if res.diagnosis.dropped else None)
    print("inputs recorded:", [ (i.get("role") if isinstance(i,dict) else i) for i in js["inputs"]][:5])
    print([ {k: v for k, v in i.items() if "sha" in k} for i in js["inputs"] if isinstance(i, dict)])
    led = js["ledger"]
    for e in led:
        if "cause_text" in e.get("location","") : print("cause_text entry:", e["text"][:80])
    bp = [e for e in led if e.get("file","").startswith("brief")]
    print("brief paragraph in same ledger:", bp[0]["text"][-110:] if bp else None)
except Exception as e:
    print("raised", type(e).__name__, str(e)[:150])
print("sha after:", sha(brief))
