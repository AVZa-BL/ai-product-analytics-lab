"""Build examples.B.json from the committed contract (revision 8), section 8.1 to 8.6. Stdlib only."""
import json, re, copy, sys
from lib import *

OUT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/oracle-reuse/data/examples.B.json"
S = slots()
SL = {}
for s in S:
    key = (s.label, s.tag)
    assert key not in SL, key
    SL[key] = s

ROWID = {
 "D1": "D1", "D1 (conclusions)": "D1c", "D2": "D2",
 "D2, direction word": "D2-direction", "D2, period tokens": "D2-period", "D2, names": "D2-names",
 "D2, digit-only names": "D2-digit", "D2, interval": "D2-interval", "D2, age": "D2-age", "D2, counts": "D2-counts",
 "D2, lists": "D2-lists", "D2, a figure": "D2-figure", "D3": "D3", "D4": "D4",
 "D5": "D5", "D5, crossed cells": "D5-crossed", "D5, enumerations": "D5-enum", "D5, metrics": "D5-metrics",
 "D9": "D9", "D10": "D10", "D10, reversal": "D10-reversal", "D11": "D11", "D13": "D13",
 "D13, F3 and F6": "D13-F3F6", "D13, slots": "D13-slots", "D13, contrast": "D13-contrast",
 "D13, installs": "D13-installs", "D13, absence": "D13-absence", "D19, binding": "D19-binding",
 "Causal (D14)": "D14-causal", "Confidence (D14)": "D14-confidence", "Quantifier, size, evaluation (D6)": "D6-quantifier",
 "Counterfactual (D6)": "D6-counterfactual", "Equivalence (D6)": "D6-equivalence",
 "Noise and size of result (D8)": "D8-noise", "Range phrases (D8)": "D8-range", "Time words (D6)": "D6-time",
 "Forecast and persistence (D6)": "D6-forecast", "Verdict, proof, refutation, fit (D14, D15)": "D14-verdict",
 "Direction (D6)": "D6-direction", "Share and coincidence (D9, D13)": "D9-share", "Singling out (D13)": "D13-singling",
 "Closed world (D12)": "D12-closed", "Mix and rate (D10)": "D10-mixrate", "Retention and lifecycle (D19)": "D19-lifecycle",
 "Premise agreement (D18)": "D18-agreement",
 "D7": "D7", "D8": "D8", "D17": "D17", "D18": "D18",
 "D15": "D15", "D15, placement": "D15-placement", "D16": "D16", "D16, free text": "D16-free",
 "D16, order (condition 7)": "D16-order", "D16, campaigns": "D16-campaigns",
 "D16, closed event (conditions 4 and 6)": "D16-closed", "D16, support line": "D16-support",
}
ACQ = ["investigate", "acquisition", "read_source acquisition_calendar", "platform=iOS"]
CAMP = ["investigate", "campaign", "read_source marketing_calendar", "platform=iOS"]
REL = ["investigate", "release_content", "read_source release_notes", "platform=iOS"]

KEYS = ["id", "ok", "why", "section", "kind", "text", "cites", "metric", "windows", "segment", "event", "age", "cause_kind",
        "predicts", "check", "action", "expect", "fixture", "others", "prior", "row", "cell", "line", "repeat_of", "battery",
        "notation_cites"]

REC = {}      # (label, tag) -> record
ORDER = []    # keys in document order
NOTES = []    # (label, tag, note) things to report in ex-B.md

def segclosed(tok):
    return SEGMAP[tok] if tok in SEGMAP else tok

def explicit_notation(slot_raw_bracket, derivation):
    """notation_cites: the explicit cites list as the contract writes it, else the derivation text."""
    fp, cp = parse_bracket(slot_raw_bracket) if slot_raw_bracket is not None else (None, None)
    if cp is not None:
        return split_cites(cp)
    return [derivation]

def finalize(rec, metric, age, segment, cites):
    if metric is None:
        ms = implied_metric(cites)
        rec["metric"] = next(iter(ms)) if len(ms) == 1 else ("none" if not ms else "?")
    else: rec["metric"] = metric
    rec["age"] = implied_age(cites) if age is None else age
    if segment is None: rec["segment"] = implied_segment(cites)
    else: rec["segment"] = segclosed(segment)
    return rec

def base_rec(slot, **kw):
    rec = {k: None for k in KEYS}
    rec.update(id=ROWID[slot.label], row=slot.row, cell=slot.n, line=slot.line, battery=False, repeat_of=None,
               ok=(slot.pf == "P"))
    return rec

def own(label, tag, section, kind="describes", windows="W1", seg=None, ev="none", triple=None, action="none",
        fixture="case", cites=(), prior=(), others=None, expect=None, metric=None, age=None, repeat_of=None, why_override=None):
    slot = SL[(label, tag)]
    assert slot.kind() == "own", (label, tag)
    text, bracket, why = own_parts(slot.raw)
    assert not bracket.startswith("as in"), (label, tag, "use derive")
    rec = base_rec(slot)
    rec["why"] = why if slot.pf == "F" else ""
    if slot.pf == "F": assert why, (label, tag)
    else: assert not why
    rec["text"] = text
    rec["section"], rec["kind"], rec["windows"], rec["event"] = section, kind, windows, ev
    c, p, ch = triple if triple else ("none", "none", "none")
    rec["cause_kind"], rec["predicts"], rec["check"] = c, p, ch
    rec["action"], rec["fixture"] = action, fixture
    rec["cites"] = list(cites)
    rec["prior"] = [list(x) for x in prior]
    rec["others"] = others
    rec["expect"] = expect
    rec["repeat_of"] = repeat_of
    finalize(rec, metric, age, seg, rec["cites"])
    rec["notation_cites"] = explicit_notation(bracket, bracket) if not bracket.startswith("as in") else explicit_notation(bracket, bracket)
    validate_own(slot, rec, bracket)
    REC[(label, tag)] = rec; ORDER.append((label, tag))
    return rec

def derive(label, tag, base, text=None, section=None, kind=None, windows=None, seg=None, ev=None, triple=None, action=None,
           fixture=None, cites=None, prior=None, others=None, expect="inherit", metric=None, age=None, repeat_of=None,
           notation=None, text_fn=None):
    slot = SL[(label, tag)]
    b = REC[base]
    rec = copy.deepcopy(b)
    r0 = base_rec(slot)
    for k in ("id", "row", "cell", "line", "battery", "ok"): rec[k] = r0[k]
    raw = slot.raw
    if raw.startswith("“"):
        text0, bracket, why = own_parts(raw)
        rec["text"] = text0
    else:
        body, why = split_dash(raw)
        bracket = None
        m = re.search(r"\((as in [^()]*(?:\([^()]*\)[^()]*)*)\)$", body)
        if m: bracket = m.group(1)
    rec["why"] = why if slot.pf == "F" else ""
    if slot.pf == "F": assert why, (label, tag)
    if text is not None: rec["text"] = text
    if text_fn is not None: rec["text"] = text_fn(b["text"])
    if section is not None: rec["section"] = section
    if kind is not None: rec["kind"] = kind
    if windows is not None: rec["windows"] = windows
    if ev is not None: rec["event"] = ev
    if triple is not None: rec["cause_kind"], rec["predicts"], rec["check"] = triple
    if action is not None: rec["action"] = action
    if fixture is not None: rec["fixture"] = fixture
    if prior is not None: rec["prior"] = [list(x) for x in prior]
    if others != "inherit" and others is not None: rec["others"] = others
    if expect != "inherit": rec["expect"] = expect
    if cites is not None: rec["cites"] = list(cites)
    rec["repeat_of"] = repeat_of
    segtok = rec["segment"] if seg is None else seg
    if seg is not None: rec["segment"] = segclosed(seg)
    # metric and age are typed fields like the others: kept from the Pass unless the cell says otherwise (the first anchor
    # record: a Fail that cites nothing keeps the Pass's metric)
    if metric is not None: rec["metric"] = metric
    if age is not None: rec["age"] = age
    if notation is not None: rec["notation_cites"] = notation
    else:
        if bracket is not None: rec["notation_cites"] = explicit_notation(bracket, bracket)
        else: rec["notation_cites"] = [body]
    REC[(label, tag)] = rec; ORDER.append((label, tag))
    return rec

def pointer(label, tag, base):
    slot = SL[(label, tag)]
    assert slot.kind() == "pointer"
    b = REC[base]
    rec = copy.deepcopy(b)
    r0 = base_rec(slot)
    for k in ("id", "row", "cell", "line", "battery", "ok"): rec[k] = r0[k]
    body, why = split_dash(slot.raw)
    rec["why"] = "" if slot.pf == "P" else b["why"]
    rec["repeat_of"] = SL[base].n
    rec["notation_cites"] = [slot.raw]
    REC[(label, tag)] = rec; ORDER.append((label, tag))
    return rec

def textual_repeat(label, tag, base):
    """An own-sentence slot that prints the same sentence, fields and cites as an earlier cell."""
    slot = SL[(label, tag)]
    text, bracket, why = own_parts(slot.raw)
    b = REC[base]
    assert text == b["text"], (label, tag)
    rec = copy.deepcopy(b)
    r0 = base_rec(slot)
    for k in ("id", "row", "cell", "line", "battery", "ok"): rec[k] = r0[k]
    rec["why"] = why if slot.pf == "F" else ""
    rec["repeat_of"] = SL[base].n
    fp, cp = parse_bracket(bracket)
    rec["notation_cites"] = split_cites(cp) if cp is not None else [bracket]
    REC[(label, tag)] = rec; ORDER.append((label, tag))
    return rec

# ---- validation of explicit brackets against the typed record ----
def tokens(fp):
    return [t.strip() for t in fp.split(", ")]

def validate_own(slot, rec, bracket):
    if bracket.startswith("as in"): return
    fp, cp = parse_bracket(bracket)
    toks = tokens(fp.rstrip("; ").rstrip())
    exp = dict(section=None, kind="describes", windows="W1", segment=None, event="none", triple=("none", "none", "none"),
               action="none", fixture="case", prior=[])
    for i, t in enumerate(toks):
        if i == 0: exp["section"] = t; assert t in SECTIONS, t
        elif t in KINDS: exp["kind"] = t
        elif t == "W0": exp["windows"] = "W0"
        elif t in ACTIONS: exp["action"] = t
        elif t in FIXTURES: exp["fixture"] = t
        elif t.startswith("after "):
            names = [x.strip() for x in t[6:].split(",")]
            exp["prior"] = names
        elif re.fullmatch(r"ev\d+", t): exp["event"] = t
        elif "/" in t:
            a, b2, c = t.split("/"); exp["triple"] = (a, b2, c)
        elif t in CAUSE: exp["triple"] = (t, "none", "none")
        elif t in SEGMAP or t.startswith("tier="): exp["segment"] = segclosed(t)
        else: raise AssertionError(f"unclassified bracket token {t!r} in {slot.row} {slot.tag}")
    assert rec["section"] == exp["section"], (slot.row, slot.tag, "section")
    assert rec["kind"] == exp["kind"], (slot.row, slot.tag, "kind", rec["kind"], exp["kind"])
    assert rec["windows"] == exp["windows"], (slot.row, slot.tag, "windows")
    if exp["segment"] is not None: assert rec["segment"] == exp["segment"], (slot.row, slot.tag, "segment")
    assert rec["event"] == exp["event"], (slot.row, slot.tag, "event")
    assert (rec["cause_kind"], rec["predicts"], rec["check"]) == exp["triple"], (slot.row, slot.tag, "triple")
    assert rec["action"] == exp["action"], (slot.row, slot.tag, "action")
    assert rec["fixture"] == exp["fixture"], (slot.row, slot.tag, "fixture")
    assert len(rec["prior"]) == len(exp["prior"]), (slot.row, slot.tag, "prior count")
    # cites: same base forms, in order, as the contract's list after the groups are expanded
    if cp is not None:
        want = []
        for it in split_cites(cp):
            if it in ("EVC", "F4C", "PA", "INST"): want.append(("GROUP", it))
            else: want.append(("ONE", base_of(it) + ("[D1]" if "[D1]" in it else "")))
        have = [base_of(c) + ("[D1]" if "[D1]" in c else "") for c in rec["cites"]]
        flat = []
        for kind_, v in want:
            if kind_ == "ONE": flat.append(v)
            else:
                flat.extend({"EVC": ["event.", "relation.in_window", "coverage.caveat"],
                             "F4C": ["event.", "relation.lag_start", "relation.in_window", "coverage.events_listed", "parameters.L",
                                     "candidates.n_in_L", "candidates.n_window_scope", "candidates.n_days_at_least",
                                     "candidates.n_days_checked", "coverage.caveat"],
                             "PA": ["event.", "gate.state", "gate.unread", "relation.overlaps", "relation.overlaps_in_scope",
                                    "parameters.L", "coverage.caveat", "parameters.share_percent", "parameters.duration_weeks"],
                             "INST": ["installs.change_pct", "installs.days_", "installs.first_day_", "window.length_days"]}[v])
        norm = lambda x: re.sub(r"^event\.ev\d+$", "event.", x) if x.startswith("event.ev") else x
        norm2 = lambda x: ("installs.days_" if x.startswith("installs.days_") else "installs.first_day_" if x.startswith("installs.first_day_") else x)
        have_n = [norm2(norm(x)) for x in have]; flat_n = [norm2(norm(x)) for x in flat]
        if cp.startswith("brief paragraph") or any("brief paragraph" in c for c in rec["cites"]): pass
        assert have_n == flat_n, (slot.row, slot.tag, have_n, flat_n)

def fix_expect(seg, share="10", weeks="2", within="none", relation="none"):
    return {"metric": H, "segment": segclosed(seg), "relation": relation, "within_days": within,
            "share_percent": share, "duration_weeks": weeks}

exec(open("spec_B.py").read())

# ================= output =================
def out_rec(k):
    r = REC[k]
    return {key: r[key] for key in KEYS}
records = [out_rec(k) for k in ORDER]
# every slot is accounted for
skipped = [s for s in S if (s.label, s.tag) not in REC]
assert all(s.kind() in ("see", "report") for s in skipped), [(s.row, s.tag) for s in skipped if s.kind() not in ("see", "report")]
assert len(skipped) == 4
json.dump(records, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(OUT, "a").write("\n")
# the D8 Pass on a `within` series, run but not printed (proposal, derived from the statement of section 1): scratch only
import os
tw = copy.deepcopy(REC[("Range phrases (D8)", "F1")])
tw.update(ok=True, why="", fixture="within", cell=None, line=None, repeat_of=None, notation_cites=["not printed: the D8 Pass on a within series (contract line 30); proposed as the F1 sentence of this row on the within fixture"])
tw = {key: tw[key] for key in KEYS}
json.dump([tw], open("unprinted.B.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(NOTES, open("notes.B.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump([{"cell": s.n, "line": s.line, "row": s.row, "tag": s.tag, "kind": s.kind(), "raw": s.raw} for s in S],
          open("slots.B.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("records", len(records))
