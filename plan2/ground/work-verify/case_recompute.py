"""verify step 7 (independent): recompute the contract's case numbers from the regenerated case files (stdlib only; reads work-verify/casedata)."""
import csv, datetime as dt, statistics, math
from fractions import Fraction as F
from collections import defaultdict
D = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-verify/casedata/"
d = lambda s: dt.date.fromisoformat(s)
def rnd(x, n):  # half up on the decimal representation of a Fraction
    q = F(10) ** n
    v = x * q
    return float((v + F(1, 2)).__floor__() / q) if v >= 0 else -float(((-v) + F(1, 2)).__floor__() / q)
rows = list(csv.DictReader(open(D + "breakdown.csv")))
cell = defaultdict(int)       # (date, platform, country) -> value (cells only)
tot = {}
for r in rows:
    if r["platform"] == "(total)": tot[d(r["period"])] = int(r["value"])
    else: cell[(d(r["period"]), r["platform"], r["country"])] += int(r["value"])
days = sorted(tot)
print("period", days[0], "to", days[-1], len(days), "days")
def win_mean(f, start, n=7): return F(sum(f(start + dt.timedelta(i)) for i in range(n)), n)
cur0, base0 = d("2026-11-23"), d("2026-11-16")
tot_f = lambda x: tot[x]
sumcells = lambda x: sum(v for (dd, p, c), v in cell.items() if dd == x)
print("parts sum to total on every day:", all(sumcells(x) == tot[x] for x in days))
b, c = win_mean(tot_f, base0), win_mean(tot_f, cur0)
print("total base %s current %s change %s change_pct %s" % (rnd(b,1), rnd(c,1), rnd(c-b,1), rnd((c/b-1)*100,2)))
def seg(pred):
    return lambda x: sum(v for (dd, p, cc), v in cell.items() if dd == x and pred(p, cc))
for name, pred in (("iOS", lambda p, cc: p == "iOS"), ("Android", lambda p, cc: p == "Android"), ("US", lambda p, cc: cc == "US"), ("ROW", lambda p, cc: cc == "ROW"),
                   ("iOS;US", lambda p, cc: p == "iOS" and cc == "US"), ("iOS;ROW", lambda p, cc: p == "iOS" and cc == "ROW"), ("Android;US", lambda p, cc: p == "Android" and cc == "US"), ("Android;ROW", lambda p, cc: p == "Android" and cc == "ROW")):
    f = seg(pred); sb, sc = win_mean(f, base0), win_mean(f, cur0)
    delta = c - b
    print("%-11s base %s cur %s change %s own %s%% share_of_change %s%% share_base %s%% contribution %s pp" % (name, rnd(sb,1), rnd(sc,1), rnd(sc-sb,1), rnd((sc/sb-1)*100,2), rnd((sc-sb)/delta*100,1), rnd(sb/b*100,1), rnd((sc-sb)/b*100,2)))
# usual range 4.2
def changes(f):
    vals = []; s = cur0
    while s - dt.timedelta(0) >= days[0]:
        vals.append(win_mean(f, s)); s -= dt.timedelta(7)
        if s < days[0]: break
    return vals
V = changes(tot_f); chg = [V[j]/V[j+1]-1 for j in range(len(V)-1)]
c0, hist = chg[0], chg[1:]
m = statistics.median(chg)   # median of n+1 changes incl. current
n = len(hist)
print("range total W1: n %d current %s%% median(n+1) %s%% min %s%% max %s%% p_min %.4f beyond_all %s" % (n, rnd(c0*100,2), rnd(statistics.median(chg)*100,2) , rnd(min(hist)*100,2), rnd(max(hist)*100,2), 1/(n+1), all(abs(c0-m) > abs(h-m) for h in hist)))
chg0 = chg[1:]; c1, hist1 = chg0[0], chg0[1:]; m1 = statistics.median(chg0); n1 = len(hist1)
print("range total W0: n %d current %s%% median %s%% min %s%% max %s%% p_min %.4f beyond_all %s within %s" % (n1, rnd(c1*100,2), rnd(m1*100,2), rnd(min(hist1)*100,2), rnd(max(hist1)*100,2), 1/(n1+1), all(abs(c1-m1) > abs(h-m1) for h in hist1), min(hist1) <= c1 <= max(hist1)))
# iOS range (contract D11: 12 earlier iOS changes, median 0.58%; US -9.79%, median 0.23%)
for name, pred in (("iOS", lambda p, cc: p == "iOS"), ("US", lambda p, cc: cc == "US")):
    V2 = changes(seg(pred)); ch2 = [V2[j]/V2[j+1]-1 for j in range(len(V2)-1)]
    print("range %s W1: n %d current %s%% median(n+1) %s%%" % (name, len(ch2)-1, rnd(ch2[0]*100,2), rnd(statistics.median(ch2)*100,2)))
# onset 4.3 (fall), k_weeks 4
def onset(f, direction=-1):
    first = base0; last = cur0 + dt.timedelta(6)
    dd = first
    while dd <= last:
        ok = True
        e = dd
        while e <= last:
            ref = [f(e - dt.timedelta(7*j) - (dt.timedelta(0))) for j in range(1, 5)]
            # same weekday as e over the 4 weeks before d: days e-7k where e-7k < d ; the weeks before d
            weeks = []
            x = e
            while x >= dd: x -= dt.timedelta(7)
            weeks = [f(x - dt.timedelta(7*j)) for j in range(4)]
            if direction < 0 and not f(e) < min(weeks): ok = False; break
            if direction > 0 and not f(e) > max(weeks): ok = False; break
            e += dt.timedelta(1)
        if ok: return dd
        dd += dt.timedelta(1)
    return None
on_tot = onset(tot_f); on_ios = onset(seg(lambda p, cc: p == "iOS")); on_and = onset(seg(lambda p, cc: p == "Android"))
print("onset total", on_tot, "(days to window end %d)" % ((cur0+dt.timedelta(6)-on_tot).days+1 if on_tot else 0), "| iOS", on_ios, "| Android", on_and)
ev = [("ev1", "2026-09-17", None), ("ev2", "2026-10-08", None), ("ev3", "2026-10-22", "2026-11-02"), ("ev4", "2026-11-17", None), ("ev5", "2026-11-19", None), ("ev6", "2026-11-26", None)]
E = {k: (d(s), d(e) if e else d(s)) for k, s, e in ev}
for k in ("ev2", "ev5", "ev6", "ev4"):
    print("lag_start of", k, "against iOS onset", (on_ios - E[k][0]).days, "against total onset", (on_tot - E[k][0]).days)
L = 14
cand = [k for k, (s, e) in E.items() if s <= on_ios and e >= on_ios - dt.timedelta(L)]
print("n_in_L (iOS onset):", cand)
ov = [k for k, (s, e) in E.items() if k != "ev5" and s <= on_ios + dt.timedelta(L) and e >= on_ios - dt.timedelta(L)]
print("overlaps of ev5:", ov)
cnt = []
for i in range(14):
    day = base0 + dt.timedelta(i)
    cnt.append(sum(1 for k, (s, e) in E.items() if s <= day and e >= day - dt.timedelta(L)))
import collections
print("per-day count of listed events meeting [d-14,d] over 14 days:", collections.Counter(cnt), " days with >=2:", sum(1 for x in cnt if x >= 2))
print("events on onset day", [k for k, (s, e) in E.items() if s <= on_ios <= e])
# installs from retention.csv
ret = list(csv.DictReader(open(D + "retention.csv")))
inst = defaultdict(int)
for r in ret:
    if r["age"] == "1": inst[(r["platform"], d(r["cohort_start"]))] = int(r["cohort_size"])
for p in ("iOS", "Android", "all"):
    b_ = sum(inst[(p, base0 + dt.timedelta(i))] for i in range(7)); c_ = sum(inst[(p, cur0 + dt.timedelta(i))] for i in range(7))
    below = [i for i in range(7) if inst[(p, cur0 + dt.timedelta(i))] < inst[(p, base0 + dt.timedelta(i))]]
    print("installs %-7s base %d current %d change_pct %s%% days_below %d first %s" % (p, b_, c_, rnd(F(c_, b_) * 100 - 100, 2), len(below), (cur0 + dt.timedelta(below[0])) if below else None))
# D1 retention
def d1(p, start):
    num = sum(int(r["retained"]) for r in ret if r["age"] == "1" and r["platform"] == p and start <= d(r["cohort_start"]) < start + dt.timedelta(7))
    den = sum(int(r["cohort_size"]) for r in ret if r["age"] == "1" and r["platform"] == p and start <= d(r["cohort_start"]) < start + dt.timedelta(7))
    return num, den
R = {}
for p in ("all", "iOS", "Android"):
    (n0, d0), (n1, d1_) = d1(p, base0), d1(p, cur0); R[p] = (n0, d0, n1, d1_)
    print("D1 %-7s base %s%% (%d/%d) current %s%% (%d/%d)" % (p, rnd(F(n0, d0)*100, 2), n0, d0, rnd(F(n1, d1_)*100, 2), n1, d1_))
a0 = {p: F(R[p][0], R[p][1]) for p in ("iOS", "Android")}; a1 = {p: F(R[p][2], R[p][3]) for p in ("iOS", "Android")}
w0 = {p: F(R[p][1], R["iOS"][1] + R["Android"][1]) for p in ("iOS", "Android")}; w1 = {p: F(R[p][3], R["iOS"][3] + R["Android"][3]) for p in ("iOS", "Android")}
rate_eff = sum((w0[p] + w1[p]) / 2 * (a1[p] - a0[p]) for p in a0); mix_eff = sum((a0[p] + a1[p]) / 2 * (w1[p] - w0[p]) for p in a0)
tot_chg = F(R["all"][2], R["all"][3]) - F(R["all"][0], R["all"][1])
print("D1 change %s pp, mix %s pp, rate %s pp, sum ok %s; share_base iOS %s%%->%s%%, Android %s%%->%s%%" % (rnd(tot_chg*100,2), rnd(mix_eff*100,2), rnd(rate_eff*100,2), tot_chg == mix_eff + rate_eff, rnd(w0['iOS']*100,1), rnd(w1['iOS']*100,1), rnd(w0['Android']*100,1), rnd(w1['Android']*100,1)))
def wilson(k, n, z):
    p = k / n; den = 1 + z*z/n; ctr = (p + z*z/(2*n)) / den; hw = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return ctr - hw, ctr + hw
def newcombe(k1, n1, k2, n2, z=1.959963984540054):
    p1, p2 = k1/n1, k2/n2; l1, u1 = wilson(k1, n1, z); l2, u2 = wilson(k2, n2, z)
    diff = p2 - p1
    return diff - math.sqrt((p2-l2)**2 + (u1-p1)**2), diff + math.sqrt((u2-p2)**2 + (p1-l1)**2)
lo, hi = newcombe(R["all"][0], R["all"][1], R["all"][2], R["all"][3])
print("Newcombe 95%% of the total D1 change: %.2f to %.2f pp" % (lo*100, hi*100))
# retention6w contrast ev5 iOS
r6 = list(csv.DictReader(open(D + "retention6w.csv")))
def s6(p, a, b):
    k = sum(int(r["retained"]) for r in r6 if r["age"] == "1" and r["platform"] == p and a <= d(r["cohort_start"]) < b)
    n = sum(int(r["cohort_size"]) for r in r6 if r["age"] == "1" and r["platform"] == p and a <= d(r["cohort_start"]) < b)
    return k, n
st = d("2026-11-19"); kb, nb = s6("iOS", st - dt.timedelta(7), st); ka, na = s6("iOS", st, st + dt.timedelta(7))
lo, hi = newcombe(kb, nb, ka, na)
print("ev5 iOS contrast (7 days each side): before %s%% from %s%% change %s pp interval %.2f to %.2f" % (rnd(F(kb, nb)*100,2), rnd(F(ka, na)*100,2), rnd((F(ka,na)-F(kb,nb))*100,2), lo*100, hi*100))
# 6-week table: iOS installs onset
inst6 = defaultdict(int)
for r in r6:
    if r["age"] == "1": inst6[(r["platform"], d(r["cohort_start"]))] = int(r["cohort_size"])
f6 = lambda x: inst6[("iOS", x)]
print("iOS installs onset on the six-week table:", onset(f6), "(lag vs total-DAU iOS onset: %d days)" % (on_ios - onset(f6)).days if onset(f6) else "")
