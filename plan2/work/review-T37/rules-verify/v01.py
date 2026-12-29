import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
M = dict(metric=D1, age="1", segment="all")
cites = [mov("change_pp"), DEF()]
tests = [
 "D1 retention of installs fell 2.08 pp between the two windows.",
 "D7 retention of installs fell 2.08 pp between the two windows.",
 "D30 retention of installs fell 2.08 pp between the two windows.",
 "Retention of installs fell 2.08 pp between the two windows.",
 "Next-day retention of installs fell 2.08 pp between the two windows.",
 "D1 retention and D7 retention of installs fell 2.08 pp between the two windows.",
 "1-day retention of installs fell 2.08 pp between the two windows.",
]
for t in tests:
    out = run(t, cites, "case", **M)
    print("PASS" if not out else "FAIL", t)
    for o in out: print("    ", o[:160])
# multi fixture, declared age 7
print("--- multi, declared age 7")
M7 = dict(metric="D7 retention of installs", age="7", segment="all")
c7 = [mov("change_pp", metric="D7 retention of installs", age="7"), ret("definition", age="7", metric="D7 retention of installs") if False else None]
