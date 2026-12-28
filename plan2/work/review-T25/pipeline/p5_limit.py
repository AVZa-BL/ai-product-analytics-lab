import sys, json
from lib import *
from analyst_iv.proposers import ReplayProposer, Request, Response
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis, LEDGER_CHARACTERS
from analyst_iv_diagnose.report import render_markdown, render_json

case = HERE / "case"
base_brief = (case / "brief.md").read_text()
long_quote = ("Players who did not finish the tutorial on first launch left and did not come back " * 30).strip()  # ~2,400 chars

def request_for(brief_path):
    return DiagnoseRequest(paths={"header": case/"header.md", "breakdown": case/"breakdown.csv", "brief": brief_path},
                           current=None, base=None, no_model=False, max_repairs=2)

def size_with(n_fill):
    p = HERE/"case"/"brief_padded.md"
    filler = "\n\n".join(f"Filler paragraph {i}: " + "x" * 2900 for i in range(n_fill))
    p.write_text(base_brief + "\n\n" + long_quote + "\n\n" + long_quote.replace("tutorial", "checkout") + "\n\n" + filler + "\n")
    prep = prepare(request_for(p))
    return p, prep, (len(prep.ledger.render()) if prep.gates is not None else None)

lo = 1
for n in range(100, 140):
    p, prep, size = size_with(n)
    if prep.gates is None:
        print("n_fill", n, "-> stopped on the FIRST prepare", [q.text[:80] for q in prep.questions]); break
    last = (n, size)
print("last that passes the first prepare:", last, "limit", LEDGER_CHARACTERS)
n = last[0]
p, prep, size = size_with(n)
print("first prepare ledger size", size, "headroom", LEDGER_CHARACTERS - size)
mapping = dict(GOOD_MAPPING)
mapping["cause_quote"] = long_quote
mapping["other_metric_quote"] = long_quote.replace("tutorial", "checkout")
calls = []
class Rec:
    def __init__(self): self.inner = ReplayProposer({"mapping": [mapping], "draft": []})
    def propose(self, req):
        calls.append(req.stage); return self.inner.propose(req)
res = run_diagnosis(request_for(p), Rec(), on_attempt=print)
print("status", res.status, "| calls", calls, "| questions", [(q.kind, q.path, q.text[:110]) for q in res.questions])
md = render_markdown(res.diagnosis); js = json.loads(render_json(res.diagnosis))
print("\n".join(l for l in md.splitlines()[:6]))
print("Provenance:", section(md, "## Provenance"))
print("json attempts:", [(a["stage"], len(a["attempts"])) for a in js["attempts"]])
