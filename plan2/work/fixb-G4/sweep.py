"""The outcome of every rule row and every form, as problem lines: run before and after a change."""
import json, sys
ROOT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
sys.path.insert(0, ROOT)
from tests.rules_harness import load_rows, run, fixture, typed
from tests import test_each_form as F
from analyst_iv_diagnose.verify_claims import check_claims
from analyst_iv_diagnose.verify_reasons import check_reasons

out = {}
for name, row in load_rows().items():
    out["row:" + name] = sorted(f"{p.code} {p.message}" for p in run(row))
for name, row in F.load_forms().items():
    fx = fixture(row["fixture"])
    rep = typed(row)
    out["form:" + name] = sorted(
        f"{p.code} {p.message}"
        for check in (check_claims, check_reasons)
        for p in check(rep, fx.ledger, fx.closed, fx.gates)
        if p.where == rep.sentences[-1].id
    )
json.dump(out, open(sys.argv[1], "w"), indent=1, sort_keys=True)
print(len(out), "entries", sum(1 for v in out.values() if not v), "pass")
