"""P4: two events with the same name; an event named like another event's id; sentence about each."""
import csv, io
from common import *
from analyst_iv_diagnose.draft import DraftReport, Sentence, closed_sets
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify import verify

M = "Daily active players"

def run(rows, label, declared, seg, text_for):
    d = workdir("p4")
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    w.writerow(["start","end","kind","scope","rollout_share","text"])
    for r in rows: w.writerow(r)
    (d / "changelog.csv").write_text(out.getvalue())
    p = prepare(request(d))
    assert p.gates is not None, p.questions
    closed = closed_sets(p.ledger, p.header, p.gates, has_brief=True)
    ids = {e.location: e.id for e in p.ledger}
    for ev in declared:
        cites = [make("event", ev=ev, stat="description"),
                 make("relation", metric=M, win="W1", seg=seg, ev=ev, stat="in_window"),
                 make("coverage", stat="caveat"),
                 make("relation", metric=M, win="W1", seg=seg, ev=ev, stat="lag_start")]
        lag = next(e.text for e in p.ledger if e.location == cites[3])
        name = next(e.name for e in p.computed.events if e.id == ev)
        s = Sentence(id="S1", section="coincides", kind="coincides", text=text_for(name, lag),
                     cites=tuple(ids[c] for c in cites), metric=M, windows="W1", segment=seg, event=ev, age=None,
                     cause_kind=None, predicts=None, check=None, expect=None, action=None)
        probs = verify(DraftReport(sentences=(s,)), p.ledger, p.gates, closed)
        print(f"[{label}] {ev} name={name!r}: {s.text!r}")
        for pr in probs: print("     ", pr.code, pr.message[:200])
        if not probs: print("      (no problems)")

text = lambda name, lag: f"{name} precedes the onset of iOS by {lag} days."
two_same = [
    ("2026-11-17", "", "release", "platform=iOS", "", "Weekly promo email: sent"),
    ("2026-11-19", "", "release", "platform=iOS", "", "Weekly promo email: sent"),
]
run(two_same, "same name", ["ev1","ev2"], "platform=iOS", text)
like_id = [
    ("2026-11-17", "", "release", "platform=iOS", "", "ev2: first"),
    ("2026-11-19", "", "release", "platform=iOS", "", "Second thing: second"),
]
run(like_id, "name is another id", ["ev1","ev2"], "platform=iOS", text)
sub_name = [
    ("2026-11-17", "", "release", "platform=iOS", "", "Promo: first"),
    ("2026-11-19", "", "release", "platform=iOS", "", "Promo email: second"),
]
run(sub_name, "one name inside another", ["ev1","ev2"], "platform=iOS", text)
