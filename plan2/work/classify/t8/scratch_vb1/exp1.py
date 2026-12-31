import sys, os
sys.path.insert(0, os.getcwd())
from tests.test_verify_binding import *
from tests import test_verify_binding as t
from analyst_iv_diagnose.locations import make

led = t.ledger("rich")
# entries of interest
for e in led:
    if e.location.startswith("parameters") or (e.location.startswith("retention") and "definition" in e.location):
        print(e.id, e.location, "|", e.text[:50])
        break

def show(title, found):
    print("---", title)
    for l in found: print("   ", l)
    if not found: print("    []")

# M10: family not allowed message
PARAM_T = make("parameters", name="top_segments", stat="value")
show("parameters not L in coincides", lines("iOS 3.4 is dated 2026-11-19.", [EVENT5, PARAM_T], section="coincides", kind="coincides", metric=None, event="ev5", segment=IOS))
RET_LOW = retention("newcombe_low", IOS)
show("retention not def in what_moved", lines("x", [RET_LOW], section="what_moved", metric=D1, segment=IOS, age=1))

# M14: verb
show("rose bad", lines("iOS is the only platform that rose.", [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")], variant="no platform rose", segment=IOS))
show("fell bad", lines("iOS is the only platform that fell.", [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")], variant="no platform rose", segment=IOS))
show("fell good", lines("iOS is the only platform that fell.", [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct")], segment=IOS))
# M12
show("fell good + contribution", lines("iOS is the only platform that fell.", [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct"), split(IOS, "contribution_pp")], segment=IOS))
show("fell good + movement", lines("iOS is the only platform that fell.", [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct"), MOVE], segment=IOS))
show("fell good + share", lines("iOS is the only platform that fell.", [split(IOS, "own_change_pct"), split(ANDROID, "own_change_pct"), split(IOS, "share_of_change")], segment=IOS))
# M8
show("no metric", lines("The change is -7.99%.", [MOVE], metric=None, segment="all"))
# M3
show("rate only", lines("By platform, D1 retention of installs has a marginal rate effect of +0.91 pp.", [split("all", "rate_effect_pp", metric=D1, age="1"), NEW_FROM_DEFINITION], metric=D1, segment="all", age=1))
show("mix only", lines("By platform, D1 retention of installs has a marginal mix effect of -2.99 pp.", [split("all", "mix_effect_pp", metric=D1, age="1"), NEW_FROM_DEFINITION], metric=D1, segment="all", age=1))
show("both", lines("By platform, D1 retention of installs has a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp.", [split("all", "mix_effect_pp", metric=D1, age="1"), split("all", "rate_effect_pp", metric=D1, age="1"), NEW_FROM_DEFINITION], metric=D1, segment="all", age=1))
# M1/M2
for ap in ("the new tutorial", "a tutorial on SDK update", "a popular update"):
    show("apposition "+ap, lines(f"iOS 3.4, {ap}, is dated 2026-11-19.", [EVENT5], section="coincides", kind="coincides", metric=None, event="ev5"))
# M9
show("lower name", lines("us thanksgiving is dated 2026-11-26.", [EVENT5], section="coincides", kind="coincides", metric=None, event="ev5"))
show("EV6", lines("EV6 shipped.", [MOVE], segment="all"))
show("Free ticks", lines("iOS fell 12.07% in the `Free` group.", [split(IOS, "own_change_pct")], segment=IOS))
