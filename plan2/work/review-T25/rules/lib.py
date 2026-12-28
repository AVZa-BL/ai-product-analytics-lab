import sys, io, contextlib
ROOT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
sys.path.insert(0, ROOT)
with contextlib.redirect_stdout(io.StringIO()):
    from tests import rules_harness as h
from analyst_iv_diagnose.draft import DraftReport, Sentence
from analyst_iv_diagnose.verify import verify
from analyst_iv_diagnose.locations import make

M = "Daily active players"

def mv(stat, seg="all", win="W1", metric=M):
    return make("movement", metric=metric, win=win, seg=seg, stat=stat)
def sp(dim, seg, stat, win="W1", metric=M):
    return make("split", metric=metric, win=win, dim=dim, seg=seg, stat=stat)
def rg(stat, win="W1", seg="all", metric=M):
    return make("range", metric=metric, win=win, seg=seg, stat=stat)
def lk(stat): return make("looks", stat=stat)
def pr(stat): return make("premise", stat=stat)
def ck(name, stat="state"): return make("check", name=name, stat=stat)
def wn(stat, win="W1"): return make("window", win=win, stat=stat)
def pm(name, stat="value"): return make("parameters", name=name, stat=stat)
def para(n): return {"paragraph 2":"paragraph 2"}.get(f"paragraph {n}", f"paragraph {n}")

def sentence(text, cites, fx, *, sid="S1", **f):
    typed = dict(section="what_moved", kind="describes", metric=M, windows="W1", segment="all",
                 event=None, age=None, cause_kind=None, predicts=None, check=None, expect=None, action=None)
    typed.update(f)
    ids = tuple(h.id_of(fx.ledger, c) for c in cites)
    return Sentence(id=sid, text=text, cites=ids, **typed)

def run(text, cites, fixture="case", gates=None, context=(), **f):
    fx = h.fixture(fixture)
    ss = [sentence(*c[:2], fx, sid=f"C{i}", **c[2]) for i, c in enumerate(context)]
    s = sentence(text, cites, fx, sid="S9", **f)
    report = DraftReport(sentences=(*ss, s))
    closed = fx.closed
    import dataclasses
    from analyst_iv_diagnose.gates import ACTIONS
    closed = dataclasses.replace(closed, actions=ACTIONS)
    probs = verify(report, fx.ledger, gates or fx.gates, closed)
    return [f"{p.code} {p.message}" for p in probs if p.where == "S9"]

RESULTS = []
def probe(label, expect, text, cites, **kw):
    """expect: 'ok' or a prefix (e.g. 'D2 direction') or 'refuse' (any problem)."""
    try:
        got = run(text, cites, **kw)
    except Exception as e:
        got = [f"EXC {type(e).__name__}: {e}"]
    if expect == "ok":
        verdict = "OK" if not got else "FALSE-FAIL"
    elif expect == "refuse":
        verdict = "OK" if got else "FALSE-PASS"
    else:
        verdict = "OK" if any(g.startswith(expect) for g in got) else ("FALSE-PASS" if not got else "WRONG-REASON")
    RESULTS.append((label, expect, verdict, got))
    flag = "  " if verdict == "OK" else "!!"
    print(f"{flag}{verdict:11} {label}: {text[:110]!r}")
    if verdict != "OK" or "-v" in sys.argv or ("-r" in sys.argv and expect!="ok"):
        for g in got: print("        ->", g[:170])
    return got

from tests import recipes as _recipes
def register(name, base="case", puts=(), removes=()):
    _recipes.LEDGER[name] = _recipes.LedgerRecipe(base=base, put=tuple(puts), remove=tuple(removes))
    return name
def P(location, text, value=None, unit=None):
    return _recipes.Put(location=location, text=text, value=value, unit=unit)
