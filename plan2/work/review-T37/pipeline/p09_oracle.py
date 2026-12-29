"""Independent recomputation from the CSV only (no analyst_iv_diagnose import)."""
import csv, json, math, sys
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP
from fractions import Fraction
from statistics import NormalDist
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from probe_lib import *

def load(path):
    rs = list(csv.reader(open(path)))
    out = {}
    for r in rs[1:]:
        out[(date.fromisoformat(r[0]), int(r[2]), r[6])] = (int(r[4]), int(r[5]) if r[5] else None)
    return out

def wilson(x, n, level):
    z = NormalDist().inv_cdf(1 - (1 - level) / 2)
    p = x / n
    s = 1 + z*z/n
    c = (p + z*z/(2*n)) / s
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / s
    return (0.0 if x == 0 else max(0, c-h)), (1.0 if x == n else min(1, c+h))

def newcombe(x1, n1, x0, n0, level):
    l1, u1 = wilson(x1, n1, level); l0, u0 = wilson(x0, n0, level)
    p1, p0 = x1/n1, x0/n0
    return p1-p0-math.sqrt((p1-l1)**2 + (u0-p0)**2), p1-p0+math.sqrt((u1-p1)**2 + (p0-l0)**2)

def fmt(x, places, mode=ROUND_HALF_UP):
    return str(Decimal(x if isinstance(x, (int, str)) else repr(float(x)) if isinstance(x, float) else x.numerator).quantize(Decimal(1).scaleb(-places), rounding=mode)) if False else None

def q(frac, places, scale=1):
    d = Decimal(frac.numerator) * scale / Decimal(frac.denominator)
    return str(d.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))

def daterange(a, b):
    d = a
    while d <= b:
        yield d; d += timedelta(days=1)

def window(table, first, last, age, seg):
    n = k = 0
    for d in daterange(first, last):
        size, ret = table[(d, age, seg)]
        n += size; k += ret
    return n, k

def check(setname, ages, level_segments=2):
    tbl = load(files(setname)["retention"])
    ledger = {}
    code, err, out, md, js, o = run(files(setname))
    for e in js["ledger"]:
        ledger[e["location"]] = e["text"]
    wins = {"W1": (date(2026,11,16), date(2026,11,22), date(2026,11,23), date(2026,11,29)),
            "W0": (date(2026,11,9), date(2026,11,15), date(2026,11,16), date(2026,11,22))}
    bad = 0; compared = 0
    def cmp(loc, want):
        nonlocal bad, compared
        compared += 1
        got = ledger.get(loc)
        if got != want:
            bad += 1; print("   MISMATCH", loc, "got", got, "want", want)
    for win, (bf, bl, cf, cl) in wins.items():
        if (bf, 1, "all") not in tbl: continue
        for age in ages:
            m_seg = 2 * len(ages)
            for seg in ("all", "Android", "iOS"):
                dim = '' if seg == "all" else '|dim="platform"'
                name = "all" if seg == "all" else f"platform={seg}"
                level = 0.95 if seg == "all" else 1 - 0.05/m_seg
                nb, kb = window(tbl, bf, bl, age, seg); nc, kc = window(tbl, cf, cl, age, seg)
                base = f'retention|metric="D1 retention of installs"|win="{win}"{dim}|seg="{name}"|age="{age}"|stat='
                if win == "W0" and (win, age) and f'{base}"cell_state"' not in ledger: continue
                cmp(base + '"cohort_size_base"', str(nb)); cmp(base + '"cohort_size_current"', str(nc))
                cmp(base + '"retained_base"', str(kb)); cmp(base + '"retained_current"', str(kc))
                lb = wilson(kb, nb, level); lc = wilson(kc, nc, level); nw = newcombe(kc, nc, kb, nb, level)
                cmp(base + '"wilson_low_base"', f"{lb[0]*100:.2f}"); cmp(base + '"wilson_high_base"', f"{lb[1]*100:.2f}")
                cmp(base + '"wilson_low_current"', f"{lc[0]*100:.2f}"); cmp(base + '"wilson_high_current"', f"{lc[1]*100:.2f}")
                cmp(base + '"newcombe_low"', f"{nw[0]:.6f}"); cmp(base + '"newcombe_high"', f"{nw[1]:.6f}")
                cmp(base + '"interval_level"', f"{level*100:.1f}")
        # movement pooled rate
        nb, kb = window(tbl, bf, bl, 1, "all"); nc, kc = window(tbl, cf, cl, 1, "all")
        mv = f'movement|metric="D1 retention of installs"|win="{win}"|seg="all"|age="1"|stat='
        cmp(mv + '"base"', q(Fraction(kb, nb), 2, 100)); cmp(mv + '"current"', q(Fraction(kc, nc), 2, 100))
        cmp(mv + '"change_pp"', q(Fraction(kc, nc) - Fraction(kb, nb), 6))
    # installs
    sizes = {s: {d: tbl[(d, 1, s)][0] for d in daterange(date(2026,10,19) if setname=="C" else date(2026,11,16), date(2026,11,29))} for s in ("all","Android","iOS")}
    for s in ("all","Android","iOS"):
        dim = '' if s == "all" else '|dim="platform"'
        name = "all" if s == "all" else f"platform={s}"
        base = f'installs|win="W1"{dim}|seg="{name}"|stat='
        b = sum(sizes[s][d] for d in daterange(date(2026,11,16), date(2026,11,22)))
        c = sum(sizes[s][d] for d in daterange(date(2026,11,23), date(2026,11,29)))
        cmp(base+'"base"', str(b)); cmp(base+'"current"', str(c)); cmp(base+'"change_pct"', q(Fraction(c, b) - 1, 2, 100))
        below = [d for d in daterange(date(2026,11,23), date(2026,11,29)) if sizes[s][d] < sizes[s][d - timedelta(days=7)]]
        cmp(base+'"first_day_below_base"', below[0].isoformat() if below else "none"); cmp(base+'"days_below_base"', str(len(below)))
        # onset (fall), 4 weeks baseline
        if setname == "C":
            first, last = date(2026,11,16), date(2026,11,29)
            onset = "none"
            for cand in daterange(first, last):
                ok = True
                for d in daterange(cand, last):
                    back = (d - cand).days // 7 + 1
                    if not sizes[s][d] < min(sizes[s][d - timedelta(weeks=back + n)] for n in range(4)):
                        ok = False; break
                if ok:
                    onset = "not_located" if cand == first else cand.isoformat(); break
            got = ledger.get(base + '"installs_onset"')
            print("   installs onset", s, "oracle", onset, "ledger", got)
    # contrasts for C
    if setname == "C":
        for ev, start, seg in (("ev4", date(2026,11,17), "Android"), ("ev5", date(2026,11,19), "iOS")):
            nb, kb = window(tbl, start - timedelta(days=7), start - timedelta(days=1), 1, seg)
            na, ka = window(tbl, start, start + timedelta(days=6), 1, seg)
            lo, hi = newcombe(ka, na, kb, nb, 0.95)
            c = f'contrast|seg="platform={seg}"|ev="{ev}"|age="1"|stat='
            cmp(c+'"rate_before"', q(Fraction(kb, nb), 2, 100)); cmp(c+'"rate_from"', q(Fraction(ka, na), 2, 100))
            cmp(c+'"change_pp"', q(Fraction(ka, na) - Fraction(kb, nb), 6))
            cmp(c+'"low"', f"{lo:.6f}"); cmp(c+'"high"', f"{hi:.6f}"); cmp(c+'"days_each_side"', "7")
        # which events have a contrast?
        have = sorted({k.split('"ev="')[0] if False else k for k in ledger if k.startswith("contrast|")})
        print("   contrast entries seen for:", sorted({k.split('ev="')[1].split('"')[0] for k in ledger if k.startswith("contrast|")}))
    # range of the retention total, set C
    if setname == "C":
        tiles = []
        end = date(2026,11,29)
        while end - timedelta(days=6) >= date(2026,10,19):
            n, k = window(tbl, end - timedelta(days=6), end, 1, "all"); tiles.append(Fraction(k, n)); end -= timedelta(days=7)
        ch = [tiles[i] - tiles[i+1] for i in range(len(tiles)-1)]
        cur, earlier = ch[0], ch[1:]
        ordered = sorted(ch); med = ordered[len(ordered)//2] if len(ordered) % 2 else (ordered[len(ordered)//2-1] + ordered[len(ordered)//2]) / 2
        pos = "beyond_all" if all(abs(cur - med) > abs(e - med) for e in earlier) else "within"
        r = 'range|metric="D1 retention of installs"|win="W1"|seg="all"|age="1"|stat='
        cmp(r+'"n"', str(len(earlier))); cmp(r+'"position"', pos); cmp(r+'"median"', q(med, 6)); cmp(r+'"min"', q(min(earlier), 6)); cmp(r+'"max"', q(max(earlier), 6))
        cmp(r+'"change"', q(cur, 6))
    print(f"set {setname}: compared {compared}, mismatches {bad}")
    return ledger

check("B", (1,))
check("C", (1,))
