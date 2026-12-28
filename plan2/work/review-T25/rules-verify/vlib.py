import sys, io, contextlib, dataclasses
ROOT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
sys.path.insert(0, ROOT)
with contextlib.redirect_stdout(io.StringIO()):
    from tests import rules_harness as h
from analyst_iv_diagnose.draft import DraftReport, Sentence
from analyst_iv_diagnose.verify import verify
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.gates import ACTIONS

M = "Daily active players"
def mv(stat, seg="all", win="W1"): return make("movement", metric=M, win=win, seg=seg, stat=stat)
def sp(dim, seg, stat, win="W1"): return make("split", metric=M, win=win, dim=dim, seg=seg, stat=stat)
def rg(stat, win="W1", seg="all"): return make("range", metric=M, win=win, seg=seg, stat=stat)
def lk(stat): return make("looks", stat=stat)
def pr(stat): return make("premise", stat=stat)

def sentence(text, cites, fx, sid, **f):
    typed = dict(section="what_moved", kind="describes", metric=M, windows="W1", segment="all",
                 event=None, age=None, cause_kind=None, predicts=None, check=None, expect=None, action=None)
    typed.update(f)
    ids = tuple(h.id_of(fx.ledger, c) for c in cites)
    return Sentence(id=sid, text=text, cites=ids, **typed)

def run(text, cites, fixture="case", context=(), **f):
    fx = h.fixture(fixture)
    ss = [sentence(c[0], c[1], fx, f"C{i}", **c[2]) for i, c in enumerate(context)]
    s = sentence(text, cites, fx, "S9", **f)
    report = DraftReport(sentences=(*ss, s))
    closed = dataclasses.replace(fx.closed, actions=ACTIONS)
    probs = verify(report, fx.ledger, fx.gates, closed)
    return [f"{p.code} {p.message}" for p in probs if p.where == "S9"]

def show(label, text, cites, **kw):
    try:
        got = run(text, cites, **kw)
    except Exception as e:
        got = [f"EXC {type(e).__name__}: {e}"]
    print(("PASS " if not got else "FAIL ") + label + ": " + repr(text))
    for g in got: print("      ->", g[:200])
    return got
