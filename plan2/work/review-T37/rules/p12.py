from probe import *
TOT = [0, 0]
def S(label, want, text, cites, fx="case", **f):
    ok, out = show(label, want, text, cites, fx, **f)
    TOT[0] += 1; TOT[1] += (not ok)

def C(stat, seg=IOS, ev="ev5", age="1"):
    return L("contrast", seg=seg, ev=ev, age=age, stat=stat)
EV5 = L("event", ev="ev5", stat="description")
CAV = L("coverage", stat="caveat")
REL = L("relation", metric=DAU, win="W1", seg=IOS, ev="ev5", stat="in_window")
CC = [EV5, REL, CAV, C("rate_from"), C("rate_before"), C("days_each_side"), DEF()]
F5 = dict(section="coincides", kind="coincides", metric=D1, windows="W1", segment=IOS, event="ev5", age="1")
TXT = "iOS 3.4 has iOS installs retaining 45.57% at D1 from 2026-11-19 against 42.65% in the 7 days before."
S("f5-pass", "pass", TXT, CC, "retention6w", **F5)
S("f5-no-def", "fail", TXT, CC[:-1], "retention6w", **F5)
# dodge: type the metric as none or as the headline
for m in ["none", DAU]:
    f = dict(F5); f["metric"] = m
    S(f"f5-nodef-metric-{m[:5]}", "fail", TXT, CC[:-1], "retention6w", **f)
    S(f"f5-def-metric-{m[:5]}", "pass", TXT, CC, "retention6w", **f)
# age none with contrast cites
f = dict(F5); f["age"] = "none"
S("f5-age-none", "fail", TXT, CC[:-1], "retention6w", **f)
S("f5-age-none-def", "fail", TXT, CC, "retention6w", **f)
# wrong slots
S("f5-date-1off", "fail", TXT.replace("2026-11-19", "2026-11-20"), CC, "retention6w", **F5)
S("f5-date-1off-b", "fail", TXT.replace("2026-11-19", "2026-11-18"), CC, "retention6w", **F5)
S("f5-series-android", "fail", TXT.replace("has iOS installs", "has Android installs"), CC, "retention6w", **F5)
S("f5-days-1", "fail", TXT.replace("in the 7 days", "in the 7 day"), CC, "retention6w", **F5)
S("f5-days-swap", "fail", TXT.replace("7 days", "1 days"), CC, "retention6w", **F5)
S("f5-age-D7", "fail", TXT.replace("at D1", "at D7"), CC, "retention6w", **F5)
S("f5-rate-swapped", "fail", TXT.replace("45.57%", "42.65%").replace("against 42.65% in", "against 45.57% in"), CC, "retention6w", **F5)
S("f5-no-days-cite", "pass", TXT, [EV5, REL, CAV, C("rate_from"), C("rate_before"), DEF()], "retention6w", **F5)  # days not cited
S("f5-extra-wording", "fail", TXT[:-1] + ", a gain of 2.92 pp.", CC + [C("change_pp")], "retention6w", **F5)
S("f5-change-ok", "pass", TXT[:-1] + "; the change is +2.92 pp.", CC + [C("change_pp")], "retention6w", **F5)
S("f5-interval", "pass", TXT[:-1] + "; the change is +2.92 pp, 95% interval +0.60 to +5.23 pp.", CC + [C("change_pp"), C("low"), C("high"), C("interval_level")], "retention6w", **F5)
S("f5-interval-wrongend", "fail", TXT[:-1] + "; the change is +2.92 pp, 95% interval +0.60 to +5.33 pp.", CC + [C("change_pp"), C("low"), C("high"), C("interval_level")], "retention6w", **F5)
S("f5-android-ev5", "fail", TXT.replace("iOS 3.4", "Android 3.5").replace("iOS installs","Android installs"), CC, "retention6w", **F5)
S("f5-noevent-name", "fail", "The contrast of the iOS installs is 45.57% against 42.65%.", CC, "retention6w", **F5)
# ev4 Android 3.5 contrast
EV4 = L("event", ev="ev4", stat="description")
REL4 = L("relation", metric=DAU, win="W1", seg=AND, ev="ev4", stat="in_window")
CC4 = [EV4, REL4, CAV, C("rate_from", seg=AND, ev="ev4"), C("rate_before", seg=AND, ev="ev4"), C("days_each_side", seg=AND, ev="ev4"), DEF()]
F54 = dict(F5); F54.update(segment=AND, event="ev4")
S("f5-ev4-pass", "pass", "Android 3.5 has Android installs retaining 26.38% at D1 from 2026-11-17 against 28.10% in the 7 days before.", CC4, "retention6w", **F54)
# fixture case (two-week table): no contrast entries
S("f5-case-nocontrast", "fail", TXT, [EV5, CAV, DEF()], "case", **F5)
print(TOT)
