"""P10: a very long event description full of numbers, cited by a sentence: how long does verify take?"""
import csv, io, time
from common import *
from analyst_iv_diagnose.draft import DraftReport, Sentence, closed_sets
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify import verify
M = "Daily active players"; IOS = "platform=iOS"

def trial(tail, label):
    d = workdir("p10")
    base = (d / "changelog.csv").read_text().splitlines()
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    for line in base:
        row = next(csv.reader([line]))
        if row[5].startswith("iOS 3.4"):
            row[5] = "iOS 3.4: " + tail
        w.writerow(row)
    (d / "changelog.csv").write_text(out.getvalue())
    t0 = time.time()
    p = prepare(request(d)); t1 = time.time()
    assert p.gates is not None, [q.text[:200] for q in p.questions]
    closed = closed_sets(p.ledger, p.header, p.gates, has_brief=True)
    ids = {e.location: e.id for e in p.ledger}
    cites = [make("event", ev="ev5", stat="description"),
             make("relation", metric=M, win="W1", seg=IOS, ev="ev5", stat="in_window"),
             make("coverage", stat="caveat"),
             make("relation", metric=M, win="W1", seg=IOS, ev="ev5", stat="lag_start")]
    s = Sentence(id="S1", section="coincides", kind="coincides", text="iOS 3.4 precedes the onset of iOS by 4 days.",
                 cites=tuple(ids[c] for c in cites), metric=M, windows="W1", segment=IOS, event="ev5", age=None,
                 cause_kind=None, predicts=None, check=None, expect=None, action=None)
    t2 = time.time()
    probs = verify(DraftReport(sentences=(s,)), p.ledger, p.gates, closed)
    t3 = time.time()
    print(f"[{label}] text {len(tail)} chars: prepare {t1-t0:.1f}s, verify {t3-t2:.1f}s, problems {len(probs)}")

trial("new tutorial", "short")
trial("1 " * 20000, "20k numbers")
trial("1,2 " * 25000, "25k decimals")
trial("(" * 100000, "100k parens")
trial("9" * 100000, "one 100k-digit number")
