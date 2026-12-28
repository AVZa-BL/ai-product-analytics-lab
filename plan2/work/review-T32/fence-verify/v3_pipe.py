"""R2-03/R2-04/R2-05: how the verifier's event name differs from the reader's name."""
import csv, io
from common import *
from analyst_iv_diagnose.draft import DraftReport, Sentence, closed_sets
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify import verify
import analyst_iv_diagnose.verify_binding as vb

M = "Daily active players"

def run(text_cell, label, scope="platform=iOS", names=None):
    d = workdir("v3")
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    w.writerow(["start","end","kind","scope","rollout_share","text"])
    w.writerow(["2026-11-19","","release",scope,"",text_cell])
    (d / "changelog.csv").write_text(out.getvalue())
    p = prepare(request(d))
    assert p.gates is not None, p.questions
    closed = closed_sets(p.ledger, p.header, p.gates, has_brief=True)
    ids = {e.location: e.id for e in p.ledger}
    ev = "ev1"
    reader_name = p.computed.events[0].name
    verifier_name = [e.name for e in vb._events(p.ledger)][0]
    desc = next(e.text for e in p.ledger if e.location == make("event", ev=ev, stat="description"))
    print(f"[{label}] reader name={reader_name!r}  verifier name={verifier_name!r}\n   description entry: {desc!r}")
    cites = [make("event", ev=ev, stat="description"),
             make("relation", metric=M, win="W1", seg=scope, ev=ev, stat="in_window"),
             make("coverage", stat="caveat"),
             make("relation", metric=M, win="W1", seg=scope, ev=ev, stat="lag_start")]
    lag = next(e.text for e in p.ledger if e.location == cites[3])
    for nm in names or [reader_name, verifier_name]:
        s = Sentence(id="S1", section="coincides", kind="coincides", text=f"{nm} precedes the onset of iOS by {lag} days.",
                     cites=tuple(ids[c] for c in cites), metric=M, windows="W1", segment="platform=iOS", event=ev, age=None,
                     cause_kind=None, predicts=None, check=None, expect=None, action=None)
        probs = verify(DraftReport(sentences=(s,)), p.ledger, p.gates, closed)
        print(f"   sentence {s.text!r}")
        for pr in probs: print("       ", pr.code, pr.message[:200])
        if not probs: print("        (no problems)")

run("Build 12: login fix | cache purge", "R2-03 pipe in description")
run("Hotfix 02:00-04:00 maintenance: DB migration", "R2-04 colon no space")
run("Hotfix v3:beta rollout", "R2-04 name with colon no space, no description")
print("=== space before colon")
run("Nightly 9 : retry patch", "R2-04 space before colon", names=["Nightly 9", "Nightly 9 ", "Nightly 9  "])
