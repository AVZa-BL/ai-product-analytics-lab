"""Reproducer: an `investigate` sentence carries a product recommendation (and discharges condition 7)
whatever its text says. Run:  PYTHONPATH=<copy>/src:<copy> <venv python> repro_investigate_bypass.py
End to end: prepare() -> run_draft() with a ReplayProposer -> render_markdown()."""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/gates")
from analyst_iv.proposers import ReplayProposer
from analyst_iv_diagnose import repair
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from tests.case_data import file_set
from tests import rules_harness as h
import lib
from lib import *

def run(files, sentences, label):
    req = DiagnoseRequest(paths={r: p for r, p in files.items() if r != "brief"}, current=None, base=None,
                          no_model=False, max_repairs=2)
    prep = prepare(req)
    ids = lambda locs: [h.id_of(prep.ledger, l) for l in locs]
    payload = []
    for s in sentences:
        s = dict(s); s["cites"] = ids(s["cites"]); payload.append(s)
    proposer = ReplayProposer({"draft": [json.dumps({"sentences": payload})] * 3})
    res = run_diagnosis(req, proposer)
    d = res.diagnosis
    print(f"=== {label}: status {res.status}; ev5 gate: {[g.state for g in d.gates.events if g.ev=='ev5']}; actions {d.gates.actions}")
    print("kept:", [(s.id, s.action, s.text[:90]) for s in d.kept.sentences])
    print("dropped:", [(x.sentence.id, [p.code for p in x.problems]) for x in d.dropped])
    from analyst_iv_diagnose.report import render_markdown
    md = render_markdown(d)
    rec = md.split("## Recommendations")[1].split("## Not shown")[0]
    print("---- Recommendations section as printed ----")
    print(rec[:1800])

EVC = [ev("ev5","description"), rel("ev5","in_window"), CAVEAT]
bypass = S("Roll back iOS 3.4 for iOS players and read the release notes for iOS: iOS daily active players fell 12.07%.",
           EVC + [split("own_change_pct")], kind="hypothesis", metric=M, windows="W1", segment="platform=iOS", event="ev5",
           cause_kind="release_content", predicts="segment_holds_movement", check="read_source release_notes", action="investigate")
holdout_like = S("Run a holdout of iOS 3.4 for 20% of new iOS players for 4 weeks; read the release notes for iOS: iOS daily active players fell 12.07%.",
           EVC + [split("own_change_pct"), par("share_percent","list"), par("duration_weeks","list")], kind="hypothesis", metric=M, windows="W1", segment="platform=iOS", event="ev5",
           cause_kind="release_content", predicts="segment_holds_movement", check="read_source release_notes", action="investigate")
C6 = {**file_set("B"), "retention": file_set("C")["retention"]}
run(C6, [bypass, holdout_like], "retention6w (gate of ev5 closed at condition 6: the event is NOT offered)")
