import sys, json, inspect
ROOT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
sys.path.insert(0, ROOT)
from tests import rules_harness as H
from tests.rules_harness import fixture, id_of, typed
from dataclasses import replace

def rows(name):
    return json.load(open(f"{ROOT}/tests/data/rules/{name}.json"))

def run_all(row, gates=None, ledger=None):
    fx = fixture(row["fixture"])
    rep = typed(row)
    avail = {"report": rep, "ledger": ledger or fx.ledger, "closed": fx.closed, "gates": gates or fx.gates}
    out = []
    for _, check in H.checks():
        wanted = inspect.signature(check).parameters
        out += check(**{n: avail[n] for n in wanted})
    return tuple(p for p in out if p.where == rep.sentences[-1].id)

def show(label, row, want=None, **kw):
    try:
        probs = run_all(row, **kw)
    except Exception as e:
        print(f"[{label}] EXC {type(e).__name__}: {e}"); return
    v = "PASS" if not probs else "FAIL"
    flag = ""
    if want is not None and (v == "PASS") != want:
        flag = f"  <<< wanted {'PASS' if want else 'FAIL'}"
    print(f"[{label}] {v}{flag}")
    for p in probs[:3]:
        print("     ", f"{p.code} {p.message}"[:150])
