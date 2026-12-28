"""P3: a ' | ' inside an event text or scope: do the verifiers read the event's name as the reader did?"""
import csv, io, sys
from common import *
from analyst_iv_diagnose.draft import DraftReport, Sentence, closed_sets
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify import verify

M = "Daily active players"
IOS = "platform=iOS"

def trial(name_text, scope="platform=iOS", sentence_text=None, label=""):
    d = workdir("p3")
    base = (d / "changelog.csv").read_text().splitlines()
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    for line in base:
        row = next(csv.reader([line]))
        if row[5].startswith("iOS 3.4"):
            row[3] = scope; row[5] = name_text
        w.writerow(row)
    (d / "changelog.csv").write_text(out.getvalue())
    p = prepare(request(d))
    assert p.gates is not None, p.questions
    closed = closed_sets(p.ledger, p.header, p.gates, has_brief=True)
    ids = {e.location: e.id for e in p.ledger}
    cites = [make("event", ev="ev5", stat="description"),
             make("relation", metric=M, win="W1", seg=IOS, ev="ev5", stat="in_window"),
             make("coverage", stat="caveat"),
             make("relation", metric=M, win="W1", seg=IOS, ev="ev5", stat="lag_start")]
    ev = [e for e in p.computed.events if e.id == "ev5"][0]
    s = Sentence(id="S1", section="coincides", kind="coincides", text=sentence_text or f"{ev.name} precedes the onset of iOS by 4 days.",
                 cites=tuple(ids[c] for c in cites), metric=M, windows="W1", segment=IOS, event="ev5", age=None,
                 cause_kind=None, predicts=None, check=None, expect=None, action=None)
    probs = verify(DraftReport(sentences=(s,)), p.ledger, p.gates, closed)
    print(f"[{label}] reader name={ev.name!r}  sentence={s.text!r}")
    desc = next(e.text for e in p.ledger if e.location == make("event", ev="ev5", stat="description"))
    print("   description entry:", desc)
    for pr in probs:
        print("   ", pr.code, pr.message[:230])
    if not probs: print("    (no problems)")

trial("iOS 3.4: new tutorial and SDK update", label="baseline")
trial("iOS 3.4: new tutorial | SDK update", label="pipe in description")
trial("Release 3.4 | iOS: new tutorial", label="pipe in name")
trial("iOS 3.4: new tutorial", scope="platform=iOS", label="plain")
