import csv, io, sys
sys.path.insert(0, "src"); sys.path.insert(0, ".")
from tests.test_retention_pipeline import *
from analyst_iv_diagnose.locations import family_of

def gone(day):
    def edit(text):
        rows = list(csv.reader(io.StringIO(text)))
        out = io.StringIO()
        csv.writer(out, lineterminator="\n").writerows([rows[0], *(r for r in rows[1:] if r[0] != day)])
        return out.getvalue()
    return edit

def run(as_of, day=None):
    files = edited(file_set("B"), "header", lambda t: t.replace("2026-12-01", as_of), scratch())
    if day:
        files = edited(files, "retention", gone(day), scratch())
    return run_diagnosis(ask(files)).diagnosis

held, left = run("2026-11-30"), run("2026-11-30", "2026-11-29")
fams = sorted({family_of(e.location) for e in held.ledger} | {family_of(e.location) for e in left.ledger}, key=str)
for fam in fams:
    a, b = texts(held, fam), texts(left, fam)
    diff = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    print(fam, len(a), len(b), "differ:", len(diff))
    if fam in ("retention", "range", "check", "parameters", "window"):
        for k in diff: print("   ", k, "|", a.get(k), "|", b.get(k))
print({c.name: c.state for c in left.computed.checks})
print(any(e.withheld for e in left.ledger), any(e.withheld for e in held.ledger))
print([ (b.code, b.where) for b in left.gates.blockers])
print([ (b.code, b.where) for b in held.gates.blockers])
