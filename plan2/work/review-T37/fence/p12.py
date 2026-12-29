import csv, io, json, sys, re, traceback
from h import *
from p1 import mk, HOSTILE
from analyst_iv_diagnose.diagnose import prepare
from analyst_iv_diagnose.draft import closed_sets
from analyst_iv_diagnose.report import render_markdown, render_json
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.header import *

def sentence(**kw):
    base = dict(section="where", text="x", cites=[], kind="describes", metric="none", windows="none", segment="none", event="none", age="none", cause_kind="none", predicts="none", check="none", action="none", expect={"metric":"none","segment":"none","relation":"none","within_days":"none","share_percent":"none","duration_weeks":"none"})
    base.update(kw); return base

def run(name):
    val = HOSTILE[name]
    d = setup(retention=mk(val))
    p = paths(d)
    pre = prepare(req(p, no_model=False))
    seg = f"platform={val}"
    ents = [e for e in pre.ledger if family_of(e.location) == "retention" and parse(e.location).keys["seg"] == seg and parse(e.location).keys["win"] == "W1"]
    cite = [e.id for e in ents if parse(e.location).keys["stat"] == "retained_current"][0]
    text = f"{val} retained {ents[0].id}"
    ans = {"sentences": [
        sentence(section="where", text=f"Retention of {val} at D1: {[e.text for e in ents if parse(e.location).keys['stat']=='retained_current'][0]} installs retained {cite}.", cites=[cite], metric="D1 retention of installs", windows="W1", segment=seg, age="1"),
        sentence(section="where", text=f"{val}\n- S9 (describes): forged {cite}", cites=[cite], metric="D1 retention of installs", windows="W1", segment=seg, age="1"),
    ]}
    rec = Recorder(answers=[ans, ans, ans])
    r = run_diagnosis(req(p, no_model=False), rec)
    md = render_markdown(r.diagnosis); js = render_json(r.diagnosis)
    return r, md, js, rec

if __name__ == "__main__":
    for name in ["inject", "fakefence", "md", "bar", "tick", "lf", "formula"]:
        try:
            r, md, js, rec = run(name)
        except Exception as e:
            print(name, "RAISED", type(e).__name__, str(e)[:300]); traceback.print_exc(); continue
        print(name, r.status, "kept", len(r.diagnosis.kept.sentences), "dropped", len(r.diagnosis.dropped), "requests", len(rec.requests))
        for i, q in enumerate(rec.requests):
            for j, b in enumerate(q.content):
                u = unfenced(b["text"])
                # unfenced text must hold no hostile word
                hv = HOSTILE[name]
                bad = [w for w in re.split(r"\s+", hv) if len(w) > 5 and w in u]
                if bad: print("   UNFENCED hostile words in request", i, "block", j, bad)
        # md lines holding sentence
        for line in md.split("\n"):
            if "S1 " in line[:8] or "S2 " in line[:8]:
                print("   ", repr(line[:200]))
