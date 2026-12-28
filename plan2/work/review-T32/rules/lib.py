"""Probe helpers: build a row as a model would answer it, run every check, print problems."""
import sys, json, copy
ROOT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
sys.path.insert(0, ROOT)
from tests import rules_harness as H
from tests.rules_harness import fixture, id_of, run, typed

NOEXP = dict.fromkeys(("metric","segment","relation","within_days","share_percent","duration_weeks"), "none")
DATA = ROOT + "/tests/data/rules"
def rows(name):
    return json.load(open(f"{DATA}/{name}.json"))

M = "Daily active players"
def loc(family, **kw):
    s = family
    for k, v in kw.items():
        s += f'|{k}="{v}"'
    return s
def rel(stat, ev="ev5", seg="platform=iOS", metric=M):
    return loc("relation", metric=metric, win="W1", seg=seg, ev=ev, stat=stat)
def gate(stat, ev="ev5"):
    return loc("gate", ev=ev, stat=stat)
def ev(e="ev5", stat="description"):
    return loc("event", ev=e, stat=stat)
COVER = 'coverage|stat="caveat"'
PL = 'parameters|name="L"|stat="value"'
def cand(stat, seg="platform=iOS", metric=M):
    return loc("candidates", metric=metric, win="W1", seg=seg, stat=stat)

def mk(text, cites, section="coincides", kind="coincides", fixture="case", **kw):
    base = dict(id="probe", ok=True, why="", section=section, kind=kind, text=text, cites=cites,
        metric=M, windows="W1", segment="platform=iOS", event="ev5", age="none", cause_kind="none",
        predicts="none", check="none", action="none", expect=None, fixture=fixture, others=None, prior=[])
    base.update(kw)
    return base

def show(label, row, expect_pass=None):
    try:
        probs = run(row)
    except Exception as e:
        print(f"[{label}] EXC {type(e).__name__}: {e}")
        return None
    lines = [f"{p.code} {p.message}"[:150] for p in probs]
    verdict = "PASS" if not lines else "FAIL"
    flag = ""
    if expect_pass is not None and (verdict == "PASS") != expect_pass:
        flag = "   <<<<<< UNEXPECTED (wanted " + ("PASS" if expect_pass else "FAIL") + ")"
    print(f"[{label}] {verdict}{flag}")
    for l in lines[:4]:
        print("     ", l)
    return lines

import dataclasses, inspect
from dataclasses import replace as _rep

def run_with(row, *, gates=None, ledger=None, closed=None, report=None):
    """Like harness.run but with gates / ledger / report overridden."""
    fx = fixture(row["fixture"])
    rep = report if report is not None else typed(row)
    avail = {"report": rep, "ledger": ledger or fx.ledger, "closed": closed or fx.closed, "gates": gates or fx.gates}
    out = []
    for _, check in H.checks():
        wanted = inspect.signature(check).parameters
        out += check(**{n: avail[n] for n in wanted})
    return tuple(p for p in out if p.where == rep.sentences[-1].id), rep

def show2(label, row, expect_pass=None, **kw):
    try:
        probs, _ = run_with(row, **kw)
    except Exception as e:
        print(f"[{label}] EXC {type(e).__name__}: {e}"); return None
    lines = [f"{p.code} {p.message}"[:170] for p in probs]
    verdict = "PASS" if not lines else "FAIL"
    flag = ""
    if expect_pass is not None and (verdict == "PASS") != expect_pass:
        flag = "   <<<<<< UNEXPECTED (wanted " + ("PASS" if expect_pass else "FAIL") + ")"
    print(f"[{label}] {verdict}{flag}")
    for l in lines[:5]: print("     ", l)
    return lines

def gates_with(fx, *, position=None, n=None, p_min=None, rival_fit=None, ev="ev5", state=None):
    g = fx.gates
    r = g.range
    kw = {}
    if position is not None: kw["position"] = position
    if n is not None: kw["n"] = n
    if p_min is not None: kw["p_min"] = p_min
    if kw: g = _rep(g, range=_rep(r, **kw))
    if rival_fit is not None:
        evs = []
        for e in g.events:
            if e.ev == ev:
                riv = tuple(_rep(rv, fit=_rep(rv.fit, state=rival_fit)) for rv in e.rivals)
                e = _rep(e, rivals=riv)
            evs.append(e)
        g = _rep(g, events=tuple(evs))
    return g

# ---- custom fixtures registered by name so that the harness' typed()/run() find them
CUSTOM = {}
_orig_fixture = H.fixture
def _fx(name):
    return CUSTOM[name] if name in CUSTOM else _orig_fixture(name)
H.fixture = _fx
fixture = _fx

def ledger_text(fx, location):
    for e in fx.ledger:
        if e.location == location:
            return e.text
    raise LookupError(location)

def action_row(fx, ev_id, text_head, *, check, expect, segment="platform=iOS", cause_kind, prior=(), kind="hypothesis", action="run_check", fixture_name, tail=None, extra_cites=()):
    """A product-action row: cites the PA group of ev_id, text = head + the statements 5/6 need."""
    g = next(e for e in fx.gates.events if e.ev == ev_id)
    seg = g.scope if g.scope != "all" else "all"
    ov = ledger_text(fx, rel("overlaps", ev_id, seg)); ins = ledger_text(fx, rel("overlaps_in_scope", ev_id, seg))
    L = ledger_text(fx, PL)
    unread = ", ".join(g.unread[:-1]) + (" and " + g.unread[-1] if len(g.unread) > 1 else (g.unread[0] if g.unread else ""))
    statements = f"other listed events within {L} days of the onset: {ov}, {ins} of them in its scope; the log may be incomplete; {unread} could not be checked"
    text = text_head + "; " + statements + (tail or "") + "."
    cites = [ev(ev_id), gate("state", ev_id), gate("unread", ev_id), rel("overlaps", ev_id, seg), rel("overlaps_in_scope", ev_id, seg), PL, COVER, *extra_cites]
    return mk(text, cites, section="recommendations", kind=kind, fixture=fixture_name, segment=segment, event=ev_id,
              cause_kind=cause_kind, predicts="segment_holds_movement" if kind=="hypothesis" else "none", check=check, action=action,
              expect=expect, prior=[list(p) for p in prior])
