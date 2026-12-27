"""Private cross-check of the case's range figures, from the CSV and Fractions only."""
import csv, statistics, datetime as dt
from fractions import Fraction

rows = list(csv.DictReader(open("case/breakdown.csv")))
days = sorted({r["period"] for r in rows})
def series(pick):
    return [sum(int(r["value"]) for r in rows if r["period"] == d and pick(r)) for d in days]
S = {"all": series(lambda r: True),
     "iOS": series(lambda r: r["platform"] == "iOS"),
     "Android": series(lambda r: r["platform"] == "Android")}
def weekly(x):
    return [Fraction(sum(x[i:i + 7]), 7) for i in range(0, len(x), 7)]
def rank(x, back=0):
    w = weekly(x)
    last = len(w) - 1 - back
    c = w[last] / w[last - 1] - 1
    h = [w[k] / w[k - 1] - 1 for k in range(1, last)]
    n = len(h)
    m = statistics.median(h + [c])
    d = abs(c - m)
    pos = "cannot" if n < 4 else "beyond_all" if all(d > abs(v - m) for v in h) else "within" if min(h) <= c <= max(h) else "edge"
    return n, float(c) * 100, float(m) * 100, float(min(h)) * 100, float(max(h)) * 100, pos, Fraction(1, n + 1)
print(len(days), days[0], days[-1], len(weekly(S["all"])))
for name, x in S.items():
    for back, win in ((0, "W1"), (1, "W0")):
        n, c, m, lo, hi, pos, p = rank(x, back)
        print(f"{name:8s} {win} n={n} c={c:+.4f} median={m:+.4f} min={lo:+.4f} max={hi:+.4f} {pos} p_min={float(p):.4f}")
w = weekly(S["all"])
print("weekly totals:", [float(v) for v in w])
print("weekly changes %:", [round(float(w[k] / w[k - 1] - 1) * 100, 2) for k in range(1, len(w))])
