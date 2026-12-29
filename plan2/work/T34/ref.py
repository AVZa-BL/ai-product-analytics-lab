"""Independent reference figures for T34 tests, from the raw CSV, formulas written here."""
import csv, datetime as dt, math, sys
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
from statistics import NormalDist

sys.path.insert(0, '.')
from tests.case_data import file_set

def q(x, d):
    return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))

def wilson(x, n, level):
    z = NormalDist().inv_cdf(1 - (1 - level) / 2)
    p = x / n
    s = 1 + z * z / n
    c = (p + z * z / (2 * n)) / s
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / s
    return max(0.0, c - h), min(1.0, c + h)

def newcombe(x1, n1, x0, n0, level):
    l1, u1 = wilson(x1, n1, level); l0, u0 = wilson(x0, n0, level)
    p1, p0 = x1 / n1, x0 / n0
    return p1 - p0 - math.sqrt((p1 - l1) ** 2 + (u0 - p0) ** 2), p1 - p0 + math.sqrt((u1 - p1) ** 2 + (p0 - l0) ** 2)

def load(name):
    rows = list(csv.DictReader(open(file_set(name)['retention'])))
    return [(dt.date.fromisoformat(r['cohort_start']), int(r['age']), r['platform'], int(r['cohort_size']), r['retained']) for r in rows]

def win(rows, first, last, seg, age=1):
    n = k = 0
    for d, a, p, size, kept in rows:
        if first <= d <= last and a == age and p == seg:
            n += size; k += int(kept)
    return k, n

D = dt.date
if __name__ == '__main__':
    rows = load('B')
    base = (D(2026,11,16), D(2026,11,22)); cur = (D(2026,11,23), D(2026,11,29))
    for seg, level in (('all', .95), ('iOS', .975), ('Android', .975)):
        kb, nb = win(rows, *base, seg); kc, nc = win(rows, *cur, seg)
        wb, wc = wilson(kb, nb, level), wilson(kc, nc, level); nw = newcombe(kc, nc, kb, nb, level)
        print(seg, 'wilson base', q(wb[0]*100,2), q(wb[1]*100,2), 'cur', q(wc[0]*100,2), q(wc[1]*100,2),
              'newcombe', q(nw[0],6), q(nw[1],6), 'excl0', nw[0] > 0 or nw[1] < 0, 'level', q(level*100,1),
              'change_pp', q(F(kc, nc) - F(kb, nb), 6))
    rows = load('C')
    for ev, seg, start in (('ev4', 'Android', D(2026,11,17)), ('ev5', 'iOS', D(2026,11,19))):
        b = win(rows, start - dt.timedelta(7), start - dt.timedelta(1), seg); a = win(rows, start, start + dt.timedelta(6), seg)
        nc_ = newcombe(a[0], a[1], b[0], b[1], .95)
        print(ev, seg, 'before', q(F(*b)*100,2), 'from', q(F(*a)*100,2), 'chg', q(F(*a) - F(*b), 6), 'low/high', q(nc_[0],6), q(nc_[1],6), nc_[0] > 0 or nc_[1] < 0)
    # retention range on C: tiles of 7 cohort days back from 11-23..11-29
    vals = []
    t = (D(2026,11,23), D(2026,11,29))
    while True:
        k, n = win(rows, *t, 'all')
        if n == 0: break
        vals.append(F(k, n)); t = (t[0] - dt.timedelta(7), t[1] - dt.timedelta(7))
    print('tiles', [q(v*100,2) for v in vals])
    ch = [a - b for a, b in zip(vals, vals[1:])]
    print('changes pp', [q(c*100,2) for c in ch])
