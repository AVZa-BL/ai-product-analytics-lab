import sys, datetime as dt
from fractions import Fraction as F
import ref, harness
from harness import get


def compare(folder, quiet=False, roles=("header", "breakdown", "changelog")):
    r = harness.ref_all(folder)
    prep = harness.run(folder, roles=roles)
    diffs = []
    n = 0
    def chk(name, got, want):
        nonlocal n
        n += 1
        if got != want:
            diffs.append((name, got, want))
    if prep.questions:
        return r, prep, [("questions", str(prep.questions), "")], n
    relation_entries = harness.entries(prep, "relation")
    if not r["rels"]:
        # relation family must be empty when the reference has no relation
        chk("relation family empty", len(relation_entries), 0)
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
    for ev in r["events"]:
        if ev.id not in r["rels"]:
            chk(f"{ev.id} has no relation", any(dict(k).get("ev") == ev.id for k in relation_entries), False)
    cand_entries = harness.entries(prep, "candidates")
    chk("candidate series", sorted(dict(k)["seg"] for k in cand_entries if dict(k)["stat"] == "n_in_L"), sorted(r["cands"]))
    for seg, c in r["cands"].items():
        for st, v in c.items():
            chk(f"cand {seg} {st}", get(prep, "candidates", seg=seg, stat=st), str(v))
    chk("events_listed", get(prep, "coverage", stat="events_listed"), str(r["cov"]["events_listed"]))
    chk("first", get(prep, "coverage", stat="first_date"), str(r["cov"]["first_date"]))
    chk("last", get(prep, "coverage", stat="last_date"), str(r["cov"]["last_date"]))
    return r, prep, diffs, n
