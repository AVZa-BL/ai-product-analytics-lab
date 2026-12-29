from analyst_iv_diagnose.cohorts import newcombe
import itertools
hits=[]
for nb in range(200, 1200, 7):
    for xb in range(int(nb*0.3), int(nb*0.5), 3):
        for nc in (nb*7, nb*8):
            # first x whose low > 0
            lo, hi = 0, nc
            # monotone in x: binary search for smallest x with low>0
            def low(x): return newcombe(x, nc, xb, nb, 0.95).low
            if low(nc) <= 0: continue
            a, b = 0, nc
            while a < b:
                m = (a+b)//2
                if low(m) > 0: b = m
                else: a = m+1
            v = low(a)
            if 0 < v < 5e-7:
                hits.append((v, nb, xb, nc, a))
        if len(hits) > 5: break
    if len(hits) > 5: break
hits.sort()
for h in hits[:6]: print(h)
