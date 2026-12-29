import csv, datetime as dt
from fractions import Fraction as F
from decimal import Decimal
import literals as L

def load(path):
    out = {}
    for r in csv.DictReader(open(path)):
        if int(r["age"]) != 1: continue
        out[(r["platform"], dt.date.fromisoformat(r["cohort_start"]))] = (int(r["cohort_size"]), int(r["retained"]))
    return out

R6 = load("case/retention6w.csv")
days = sorted({d for (_, d) in R6})
print(days[0], days[-1], len(days))
last = dt.date(2026,11,29)
vals = []
for j in range(6):
    hi = last - dt.timedelta(days=7*j); lo = hi - dt.timedelta(days=6)
    n = x = 0
    d = lo
    while d <= hi:
        a, b = R6[("all", d)]; n += a; x += b; d += dt.timedelta(days=1)
    vals.append(F(x, n))
    print(j, lo, hi, x, n, float(F(x, n)))
changes = [vals[i] - vals[i+1] for i in range(5)]
print("changes", [float(c) for c in changes])
cur, earlier = changes[0], changes[1:]
srt = sorted(changes)
med = srt[2]
print("current", cur, float(cur), "median", float(med), "low", float(min(earlier)), "high", float(max(earlier)))
print("beyond_all", all(abs(cur-med) > abs(h-med) for h in earlier))
# contrast
def agg(seg, lo, hi):
    n = x = 0
    d = lo
    while d <= hi:
        a, b = R6[(seg, d)]; n += a; x += b; d += dt.timedelta(days=1)
    return n, x
for name, seg, start in (("ev5","iOS",dt.date(2026,11,19)), ("ev4","Android",dt.date(2026,11,17))):
    lo, hi = days[0], days[-1]
    w = min((start-lo).days//7, ((hi-start).days+1)//7)
    b0, b1 = start - dt.timedelta(days=7*w), start - dt.timedelta(days=1)
    f0, f1 = start, start + dt.timedelta(days=7*w-1)
    nb, xb = agg(seg, b0, b1); nf, xf = agg(seg, f0, f1)
    d, lo_, hi_ = L.newcombe(xf, nf, xb, nb)
    print(name, seg, "w", w, b0, b1, f0, f1, (xb, nb), (xf, nf), float(F(xb,nb)), float(F(xf,nf)), L.f(d), L.f(lo_), L.f(hi_))
# installs onset on set C
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/tests/case")
