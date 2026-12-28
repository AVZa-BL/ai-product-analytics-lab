import sys, datetime as dt
from fractions import Fraction as F
import ref, harness
from harness import get

folder = sys.argv[1]
r = harness.ref_all(folder)
prep = harness.run(folder)
print("position", r["pos"], "onsets", r["onsets"])
bad = 0
M = "Daily active players"
def chk(name, got, want):
    global bad
    if got != want:
        bad += 1
        print("DIFF", name, "built:", got, "ref:", want)
for ev, rel in r["rels"].items():
    seg = rel["series"]
    k = dict(seg=seg, ev=ev)
    chk(f"{ev} onset", get(prep, "relation", **k, stat="onset"), str(rel["onset"]))
    chk(f"{ev} in_window", get(prep, "relation", **k, stat="in_window"), rel["in_window"])
    chk(f"{ev} scope_moved", get(prep, "relation", **k, stat="scope_moved"), rel["scope_moved"])
    sh = get(prep, "relation", **k, stat="scope_share")
    chk(f"{ev} scope_share", sh, "<withheld:>" if rel["scope_share"] is None else ref.pct1(rel["scope_share"]))
    chk(f"{ev} scope_share_base", get(prep, "relation", **k, stat="scope_share_base"), ref.pct1(rel["scope_share_base"]))
    for st in ("lag_start", "lag_end", "overlaps", "overlaps_in_scope"):
        chk(f"{ev} {st}", get(prep, "relation", **k, stat=st), str(rel[st]) if st in rel else None)
for seg, c in r["cands"].items():
    for st, v in c.items():
        chk(f"cand {seg} {st}", get(prep, "candidates", seg=seg, stat=st), str(v))
chk("events_listed", get(prep, "coverage", stat="events_listed"), str(r["cov"]["events_listed"]))
chk("first", get(prep, "coverage", stat="first_date"), str(r["cov"]["first_date"]))
chk("last", get(prep, "coverage", stat="last_date"), str(r["cov"]["last_date"]))
print("diffs", bad)
