"""Every row of the rules and every form: the lines of the sixth check before and after the fix."""
import importlib.util, json, sys
ROOT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
sys.path.insert(0, ROOT)
from tests import rules_harness as H
from tests import test_each_form as F
import analyst_iv_diagnose.verify_reasons as new
spec = importlib.util.spec_from_file_location("old_reasons", "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixb-G3/verify_reasons.before.py")
old = importlib.util.module_from_spec(spec); sys.modules["old_reasons"] = old; spec.loader.exec_module(old)

def lines(mod, row):
    fx = H.fixture(row["fixture"]); report = H.typed(row)
    found = mod.check_reasons(report, fx.ledger, fx.closed, fx.gates)
    last = report.sentences[-1].id
    return sorted(f"{p.code} {p.message}" for p in found if p.where == last)

n = changed = 0
for name, row in H.load_rows().items():
    try:
        a, b = lines(old, row), lines(new, row)
    except Exception as e:
        print("EXC", name, type(e).__name__, e); continue
    n += 1
    if a != b:
        changed += 1
        print("DIFF", name, row["action"], "ok" if row["ok"] else "fail")
        print("   removed:", [x for x in a if x not in b]); print("   added:  ", [x for x in b if x not in a])
print("rows", n, "changed", changed)
n = changed = 0
for name, row in F.load_forms().items():
    a, b = lines(old, row), lines(new, row)
    n += 1
    if a != b:
        changed += 1; print("DIFF form", name, [x for x in b if x not in a][:2])
print("forms", n, "changed", changed)
