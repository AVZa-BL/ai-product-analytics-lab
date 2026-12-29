import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
M = dict(metric=D1, age="1", segment="all", windows="W1")
C0 = [mov("change_pp"), DEF()]
EFF = C0 + [spl("mix_effect_pp"), spl("rate_effect_pp")]
def P(label, t, cites, **f):
    out = run(t, cites, "case", **f)
    print(("PASS " if not out else "FAIL ") + label + " :: " + t[:110]); [print("      ", o[:150]) for o in out[:2]]
for t in [
 "There is no mix effect in the change of -2.08 pp in D1 retention of installs.",
 "The change of -2.08 pp in D1 retention of installs is purely a mix effect.",
 "The change of -2.08 pp in D1 retention of installs is entirely a rate effect.",
 "The change of -2.08 pp in D1 retention of installs is a mix effect.",
 "The change of -2.08 pp in D1 retention of installs is a mix effect, not in what players do.",
]:
    P("only movement+def", t, C0, **M)
    P("with both effects ", t, EFF, **M)
# data row D10-no-effect
import json
rows = json.load(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/tests/data/rules/retention_words.json"))
for r in rows:
    if "D10-no-effect" in r.get("id","") or "no-effect" in r.get("id",""):
        print(json.dumps(r)[:900])
