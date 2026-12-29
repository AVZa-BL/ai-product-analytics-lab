"""Reference literals for Wilson and Newcombe, computed with Decimal (50 digits), apart from the code."""
from decimal import Decimal, getcontext
from statistics import NormalDist

getcontext().prec = 50


def z_of(level):
    return Decimal(NormalDist().inv_cdf(1 - (1 - level) / 2))


def wilson(x, n, level=0.95):
    z = z_of(level)
    p = Decimal(x) / Decimal(n)
    z2 = z * z
    nn = Decimal(n)
    centre = (p + z2 / (2 * nn)) / (1 + z2 / nn)
    half = z * (p * (1 - p) / nn + z2 / (4 * nn * nn)).sqrt() / (1 + z2 / nn)
    low, high = centre - half, centre + half
    if x == 0:
        low = Decimal(0)
    if x == n:
        high = Decimal(1)
    return low, high


def newcombe(x1, n1, x0, n0, level=0.95):
    l1, u1 = wilson(x1, n1, level)
    l0, u0 = wilson(x0, n0, level)
    p1, p0 = Decimal(x1) / n1, Decimal(x0) / n0
    d = p1 - p0
    low = d - ((p1 - l1) ** 2 + (u0 - p0) ** 2).sqrt()
    high = d + ((u1 - p1) ** 2 + (p0 - l0) ** 2).sqrt()
    return d, max(low, Decimal(-1)), min(high, Decimal(1))


def f(v):
    return f"{float(v):.4f}"


for x, n in [(8, 10), (50, 100), (81, 263), (15, 148), (0, 20), (20, 20), (1, 1000)]:
    lo, hi = wilson(x, n)
    print("wilson95", x, n, f(lo), f(hi))
for x, n in [(81, 263), (8, 10)]:
    lo, hi = wilson(x, n, 0.975)
    print("wilson97.5", x, n, f(lo), f(hi))
for a in [(56, 70, 48, 80), (7, 10, 3, 10), (10, 10, 0, 20), (0, 20, 0, 10)]:
    d, lo, hi = newcombe(*a)
    print("newcombe95", a, f(d), f(lo), f(hi))
for lvl in (0.95, 0.975, 0.9875):
    print("z", lvl, f"{float(z_of(lvl)):.4f}")
print("total", [f(v) for v in wilson(2414, 6438)], [f(v) for v in wilson(1562, 4411)])
print("total newcombe", [f(v) for v in newcombe(1562, 4411, 2414, 6438)])
print("ios 97.5", [f(v) for v in newcombe(922, 2011, 1762, 3974, 0.975)])
print("android 97.5", [f(v) for v in newcombe(640, 2400, 652, 2464, 0.975)])
