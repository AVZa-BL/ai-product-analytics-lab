"""R2-05: a line break inside the event name."""
import csv, io
from common import *
from analyst_iv_diagnose.draft import DraftReport, Sentence, closed_sets, build_request
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify import verify

M = "Daily active players"
d = workdir("v5")
out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
w.writerow(["start","end","kind","scope","rollout_share","text"])
w.writerow(["2026-11-19","","release","platform=iOS","","Stage 4\nhotfix: canary group"])
(d / "changelog.csv").write_text(out.getvalue())
p = prepare(request(d))
closed = closed_sets(p.ledger, p.header, p.gates, has_brief=True)
ids = {e.location: e.id for e in p.ledger}
req = build_request(p.ledger, p.gates, closed)
txt = "\n".join(b["text"] for b in req.content)
print("model sees:", [l for l in txt.split("\n") if "hotfix" in l][:2])
cites = [make("event", ev="ev1", stat="description"),
         make("relation", metric=M, win="W1", seg="platform=iOS", ev="ev1", stat="in_window"),
         make("coverage", stat="caveat"),
         make("relation", metric=M, win="W1", seg="platform=iOS", ev="ev1", stat="lag_start")]
lag = next(e.text for e in p.ledger if e.location == cites[3])
for nm in ["Stage 4 hotfix", "Stage 4\nhotfix"]:
    s = Sentence(id="S1", section="coincides", kind="coincides", text=f"{nm} precedes the onset of iOS by {lag} days.",
                 cites=tuple(ids[c] for c in cites), metric=M, windows="W1", segment="platform=iOS", event="ev1", age=None,
                 cause_kind=None, predicts=None, check=None, expect=None, action=None)
    probs = verify(DraftReport(sentences=(s,)), p.ledger, p.gates, closed)
    print(repr(s.text))
    for pr in probs: print("    ", pr.code, pr.message[:200])
    if not probs: print("     (no problems)")
