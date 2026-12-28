"""R2-01: events with equal or prefix names; sentence declares ev2 and names ev2."""
import csv, io
from common import *
from analyst_iv_diagnose.draft import DraftReport, Sentence, closed_sets
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify import verify

M = "Daily active players"

def run(rows, label, seg="platform=iOS"):
    d = workdir("v1")
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    w.writerow(["start","end","kind","scope","rollout_share","text"])
    for r in rows: w.writerow(r)
    (d / "changelog.csv").write_text(out.getvalue())
    p = prepare(request(d))
    assert p.gates is not None, p.questions
    closed = closed_sets(p.ledger, p.header, p.gates, has_brief=True)
    ids = {e.location: e.id for e in p.ledger}
    for ev in [e.id for e in p.computed.events]:
        cites = [make("event", ev=ev, stat="description"),
                 make("relation", metric=M, win="W1", seg=seg, ev=ev, stat="in_window"),
                 make("coverage", stat="caveat"),
                 make("relation", metric=M, win="W1", seg=seg, ev=ev, stat="lag_start")]
        lag = next(e.text for e in p.ledger if e.location == cites[3])
        name = next(e.name for e in p.computed.events if e.id == ev)
        s = Sentence(id="S1", section="coincides", kind="coincides", text=f"{name} precedes the onset of iOS by {lag} days.",
                     cites=tuple(ids[c] for c in cites), metric=M, windows="W1", segment=seg, event=ev, age=None,
                     cause_kind=None, predicts=None, check=None, expect=None, action=None)
        probs = verify(DraftReport(sentences=(s,)), p.ledger, p.gates, closed)
        print(f"[{label}] {ev} name={name!r}: {s.text!r}")
        for pr in probs: print("     ", pr.code, pr.message[:220])
        if not probs: print("      (no problems)")

run([("2026-11-17","","release","platform=iOS","","Zeta build 7: a"),
     ("2026-11-19","","release","platform=iOS","","Zeta build 7: b")], "identical names")
run([("2026-11-17","","release","platform=iOS","","Zeta build 7: a"),
     ("2026-11-19","","release","platform=iOS","","Zeta build 7.1: b")], "prefix names")
run([("2026-11-17","","release","platform=iOS","","Zeta build 7.1: a"),
     ("2026-11-19","","release","platform=iOS","","Zeta build 7: b")], "longer first")
