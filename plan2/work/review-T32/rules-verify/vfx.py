from vlib import *
import functools
from tests import recipes
from tests.case_data import edited, file_set

@functools.cache
def custom(*lines, base="B"):
    data = recipes.Data(files=edited(file_set(base), "changelog", recipes._appended(*lines), recipes._folder()))
    return H._run(data)

CUSTOM = {}
_orig = H.fixture
def _fx(name):
    return CUSTOM[name] if name in CUSTOM else _orig(name)
H.fixture = _fx
import vlib
vlib.fixture = _fx

M = "Daily active players"
NOEXP = dict.fromkeys(("metric","segment","relation","within_days","share_percent","duration_weeks"), "none")
def loc(family, **kw):
    s = family
    for k, v in kw.items(): s += f'|{k}="{v}"'
    return s
def ledger_text(fx, location):
    for e in fx.ledger:
        if e.location == location: return e.text
    raise LookupError(location)
def rel(stat, ev, seg, metric=M): return loc("relation", metric=metric, win="W1", seg=seg, ev=ev, stat=stat)
def gate(stat, ev): return loc("gate", ev=ev, stat=stat)
def evl(e): return loc("event", ev=e, stat="description")
COVER = 'coverage|stat="caveat"'
PL = 'parameters|name="L"|stat="value"'

def mk(text, cites, fixture, **kw):
    base = dict(id="probe", ok=True, why="", section="recommendations", kind="hypothesis", text=text, cites=cites,
        metric=M, windows="W1", segment="platform=iOS", event="none", age="none", cause_kind="none",
        predicts="none", check="none", action="none", expect=None, fixture=fixture, others=None, prior=[])
    base.update(kw); return base

def action_row(fx, ev_id, head, *, check, expect, cause_kind, prior, fixture_name, kind="hypothesis", action="run_check", extra_cites=(), segment="platform=iOS", tail=""):
    g = next(e for e in fx.gates.events if e.ev == ev_id)
    seg = g.scope
    ov = ledger_text(fx, rel("overlaps", ev_id, seg)); ins = ledger_text(fx, rel("overlaps_in_scope", ev_id, seg))
    L = ledger_text(fx, PL)
    u = list(g.unread)
    unread = ", ".join(u[:-1]) + (" and " + u[-1] if len(u) > 1 else (u[0] if u else ""))
    statements = f"other listed events within {L} days of the onset: {ov}, {ins} of them in its scope; the log may be incomplete; {unread} could not be checked"
    text = head + "; " + statements + tail + "."
    cites = [evl(ev_id), gate("state", ev_id), gate("unread", ev_id), rel("overlaps", ev_id, seg), rel("overlaps_in_scope", ev_id, seg), PL, COVER, *extra_cites]
    return mk(text, cites, fixture_name, segment=segment, event=ev_id, cause_kind=cause_kind,
              predicts="segment_holds_movement" if kind=="hypothesis" else "none", check=check, action=action,
              expect=expect, kind=kind, prior=[list(p) for p in prior])
