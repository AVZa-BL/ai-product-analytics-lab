from probe import *
import json
TOT = [0, 0]
def S(label, want, text, cites, fx="case", **f):
    ok, out = show(label, want, text, cites, fx, **f)
    TOT[0] += 1; TOT[1] += (not ok)

rows = json.load(open(ROOT + "/tests/data/rules/retention_words.json"))
f4 = rows[11]   # D13 Pass, case
assert f4["id"] == "D13" and f4["ok"] and f4["fixture"] == "case"
def F4(text, cites=None, fx="case", **chg):
    base = {k: f4[k] for k in ("section","kind","metric","windows","segment","event","age")}
    base.update(chg)
    return text, (cites if cites is not None else f4["cites"]), fx, base
T = f4["text"]
INST = "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23"
assert INST in T
def v(label, want, new, **kw):
    text, cites, fx, base = F4(T.replace(INST, new), **kw)
    S(label, want, text, cites, fx, **base)
S("f4-pass", "pass", T, f4["cites"], "case", **{k: f4[k] for k in ("section","kind","metric","windows","segment","event","age")})
v("inst-days-6of7", "fail", "iOS installs fell 49.40% and were below the same weekday of the base week on 6 of the 7 days, first on 2026-11-23")
v("inst-days-2of14", "fail", "iOS installs fell 49.40% and were below the same weekday of the base week on 2 of the 14 days, first on 2026-11-23")
v("inst-days-7of14", "fail", "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 14 days, first on 2026-11-23")
v("inst-days-11of7", "fail", "iOS installs fell 49.40% and were below the same weekday of the base week on 11 of the 7 days, first on 2026-11-23")
v("inst-days-7of6", "fail", "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 6 days, first on 2026-11-23")
v("inst-pct-11-pct", "fail", "iOS installs fell 12.07% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23")
v("inst-rose-above", "fail", "iOS installs rose 49.40% and were above the same weekday of the base week on 7 of the 7 days, first on 2026-11-23")
v("inst-fell-above", "fail", "iOS installs fell 49.40% and were above the same weekday of the base week on 7 of the 7 days, first on 2026-11-23")
v("inst-android", "fail", "Android installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23")
v("inst-date-off", "fail", "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-24")
v("inst-date-W0", "fail", "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-16")
v("inst-1of1", "fail", "iOS installs fell 49.40% and were below the same weekday of the base week on 1 of the 1 days, first on 2026-11-23")
# where sentence (non-event) with statement and wrong slots
WH = rows[16]; assert WH["id"] == "D13-installs" and WH["ok"]
wt = WH["text"]; wc = WH["cites"]
base = {k: WH[k] for k in ("section","kind","metric","windows","segment","event","age")}
S("where-pass", "pass", wt, wc, "case", **base)
for lab, new in [("6of7", wt.replace("7 of the 7", "6 of the 7")), ("7of7swap-14", wt.replace("7 of the 7", "7 of the 14")),
                 ("0of7", wt.replace("7 of the 7", "0 of the 7")), ("rose-above-where", wt.replace("fell", "rose").replace("below", "above"))]:
    S("where-"+lab, "fail", new, wc, "case", **base)
# the location of F4 slot 'a of b' with days: change
S("f4-days-12-of-14", "fail", T.replace("on 11 of the 14 days", "on 14 of the 11 days"), f4["cites"], "case", **{k: f4[k] for k in ("section","kind","metric","windows","segment","event","age")})
print(TOT)
