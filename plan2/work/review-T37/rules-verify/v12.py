import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
M = dict(metric=D1, age="1", segment="all", windows="W1")
EFF = [mov("change_pp"), DEF(), spl("mix_effect_pp"), spl("rate_effect_pp")]
def P(label, t, cites, **f):
    out = run(t, cites, "case", **f)
    print(("PASS " if not out else "FAIL ") + label + " :: " + t[:130]); [print("      ", o[:130]) for o in out[:2]]
for w in ["only", "just", "exclusively", "wholly", "purely", "entirely", "solely", "merely", "mostly"]:
    P(w, f"By platform, the marginal change of -2.08 pp in D1 retention of installs is {w} a mix effect of -2.99 pp, with a rate effect of +0.91 pp.", EFF, **M)
P("no mix effects", "By platform, there are no mix effects: the marginal change of -2.08 pp in D1 retention of installs is a rate effect of +0.91 pp.", EFF, **M)
P("no mix effect", "By platform, there is no mix effect: the marginal change of -2.08 pp in D1 retention of installs is a rate effect of +0.91 pp.", EFF, **M)
# other classes: does the engine do plural/near forms elsewhere?
