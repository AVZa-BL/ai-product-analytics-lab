import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
M = dict(metric=D1, age="1", segment="all", windows="W1")
CH = [mov("change_pp"), DEF()]
def P(label, t, cites, **f):
    out = run(t, cites, "case", **f)
    print(("PASS " if not out else "FAIL ") + label + " :: " + t[:100]); [print("      ", o[:140]) for o in out[:2]]
for t in ["The hazard of D1 retention of installs fell 2.08 pp between the two windows.",
          "D1 retention of installs fell 2.08 pp between the two windows, as more installs quit.",
          "D1 retention of installs fell 2.08 pp between the two windows and the figure is final.",
          "D1 retention of installs fell 2.08 pp between the two windows, so lifetime fell."]:
    P("retention cites only", t, CH, **M)
