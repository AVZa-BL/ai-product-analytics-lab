import random
from fractions import Fraction as F
import ref
from analyst_iv_diagnose.computed_table import number_fact
rnd = random.Random(3)
bad = 0; n = 0
for _ in range(200000):
    den = rnd.choice([2, 4, 5, 8, 10, 16, 20, 25, 40, 50, 100, 200, 400, 1000, 3, 7, 9, 11, 13, 6000, 25000, 999983])
    num = rnd.randint(-3 * den, 3 * den)
    x = F(num, den)
    for klass, fn in (("pct1", ref.pct1), ("pct2", ref.pct2), ("ratio2", ref.ratio2)):
        got = number_fact("lifecycle|metric=\"m\"|win=\"W1\"|seg=\"all\"|stat=\"new_change_pct\"", klass, x).text
        want = fn(x)
        if want in ("-0.0", "-0.00"): want = want[1:]
        n += 1
        if got != want:
            bad += 1
            if bad < 8: print("DIFF", klass, x, got, want)
print(n, "comparisons", bad, "diffs")
