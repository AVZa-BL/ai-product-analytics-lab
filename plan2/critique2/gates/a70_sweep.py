import sys, json; sys.path.insert(0,'.')
from lib import *
from analyst_iv.proposers import ReplayProposer
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.report import render_markdown, missing_blockers
from tests import recipes
C = "H end to end: what survives where it must not"
for name in ("partial_failed","noretention","tier","daypair","retention6w","campaign_logged","lag1"):
    fx = fixture(name)
    data = recipes.DATA[name]()
    g5 = [g for g in fx.gates.events if g.ev == "ev5"]
    rows = []
    try:
        rows = [acq(fx), typed_row(fx, typed_text(fx, "ev5"), cites=have(fx, PA("ev5", extra_params=("share_percent","duration_weeks")) + INST()))]
    except Exception as e:
        print(name, "builder:", type(e).__name__, str(e)[:100])
        continue
    from analyst_iv_diagnose.diagnose import prepare
    req = DiagnoseRequest(paths={r: p for r, p in data.files.items() if r != "brief"}, current=data.current, base=data.base, no_model=False, max_repairs=2)
    prep = prepare(req)
    loc = {e.id: e.location for e in fx.ledger}
    sents = json.loads(to_json(fx, rows))
    for s_ in sents["sentences"]:
        s_["cites"] = [h.id_of(prep.ledger, loc[c]) for c in s_["cites"]]
    payload = json.dumps(sents)
    try:
        res = run_diagnosis(req, ReplayProposer({"draft": [payload]*3}))
    except Exception as e:
        print(f"== {name}: run_diagnosis raised {type(e).__name__}: {str(e)[:160]}"); continue
    d = res.diagnosis; md = render_markdown(d)
    kept = [(s.action, s.text[:50]) for s in d.kept.sentences] if d else None
    has_pa = "Run a holdout" in md
    print(f"== {name}: status {res.status}; ev5 {g5[0].state[:45] if g5 else None}; actions {fx.gates.actions}; kept {kept}; product text printed: {has_pa}; blockers {[b.code for b in fx.gates.blockers]}")
    accepted = has_pa
    expect_open = bool(g5) and g5[0].state == "open"
    record(C, f"{name}: product action printed iff ev5 open", expect_open, accepted, "")
