import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
IOSM = dict(metric=D1, age="1", segment=IOS, windows="W1", section="where")
C = [spl("share_base", seg=IOS), spl("share_current", seg=IOS), DEF()]
fx = fixture("case"); val = {e.location: e for e in fx.ledger}
print("iOS share_base", val[C[0]].text, "share_current", val[C[1]].text)
def P(label, t, cites, **f):
    out = run(t, cites, "case", **f)
    print(("PASS " if not out else "FAIL ") + label + " :: " + t[:110]); [print("      ", o[:140]) for o in out[:3]]
for t in ["The audience shifted toward iOS: its share of installs fell from 61.7% to 45.6%.",
          "The audience shifted towards iOS: its share of installs fell from 61.7% to 45.6%.",
          "Installs shifted towards iOS: its share of installs fell from 61.7% to 45.6%.",
          "Installs shifted toward iOS: its share of installs fell from 61.7% to 45.6%.",
          "The audience moved toward iOS: its share of installs fell from 61.7% to 45.6%."]:
    P("iOS falling share", t, C, **IOSM)
