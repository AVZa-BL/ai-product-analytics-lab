"""Compare the printed ledger entries of a run (diagnosis.json) with the reference."""
import json, re, sys
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path
import ref, ref2

def rnd(value, decimals, scale=1):
    exact = Decimal(repr(float(value))) * scale
    r = exact.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    return str(abs(r) if r == 0 else r)

def rnd_exact(frac: Fraction, decimals, scale=1):
    """Exact half-up rounding of a Fraction (no float on the way)."""
    x = frac * scale * 10**decimals
    n, d = x.numerator, x.denominator
    neg = n < 0
    q = (abs(n) * 2 + d) // (2 * d)   # half up in magnitude (away from zero on a tie)
    q = -q if neg else q
    s = f"{abs(q)}".rjust(decimals + 1, "0")
    out = (s[:-decimals] + "." + s[-decimals:]) if decimals else s
    return ("-" if q < 0 else "") + out

def parse(loc):
    parts = loc.split("|")
    keys = dict(re.fullmatch(r'(\w+)="(.*)"', p).groups() for p in parts[1:])
    return parts[0], keys

def run(out_dir, csv_path, header_path, tag):
    led = json.load(open(Path(out_dir) / "diagnosis.json"))["ledger"]
    by = {}
    for e in led:
        if e["trust"] == "computed":
            fam, k = parse(e["location"])
            by[(fam, tuple(sorted(k.items())))] = e["text"]
    def get(fam, **k):
        return by.get((fam, tuple(sorted(k.items()))))
    header_text = Path(header_path).read_text()
    rows, segcols = ref.read_rows(csv_path)
    r = ref.Ref(rows, ref.read_header(header_text))
    metric = r.h["retention.metric"]
    diffs, n = [], 0
    def chk(label, got, want):
        nonlocal n
        n += 1
        if got != want:
            diffs.append(f"{tag}: {label}: ledger {got!r} reference {want!r}")
    segs = sorted(r.segments())
    from datetime import timedelta
    windows = {"W1": (r.cur, r.base), "W0": (r.base, (r.base[0]-timedelta(days=7), r.base[1]-timedelta(days=7)))}
    for age in r.ages:
        for wl, (cur, base) in windows.items():
            for dim, seg in [(None, "all")] + segs:
                sb = r.window(base[0], base[1], age, dim, seg)
                sc = r.window(cur[0], cur[1], age, dim, seg)
                if sb[1] == 0 and sc[1] == 0:
                    continue
                keys = dict(metric=metric, win=wl, age=str(age), seg="all" if dim is None else f"{dim}={seg}")
                if dim: keys["dim"] = dim
                st = get("retention", stat="cell_state", **keys)
                if st is None:
                    continue
                state = min(sb[0], sc[0], key=ref.STRENGTH.__getitem__)
                chk(f"{wl} D{age} {seg} state", st, state)
                chk(f"{wl} D{age} {seg} size_base", get("retention", stat="cohort_size_base", **keys), str(sb[1]))
                chk(f"{wl} D{age} {seg} size_cur", get("retention", stat="cohort_size_current", **keys), str(sc[1]))
                if get("retention", stat="wilson_low_base", **keys) is not None:
                    lvl = r.level_for(dim)
                    wb = ref.wilson(sb[2], sb[1], lvl); wc = ref.wilson(sc[2], sc[1], lvl)
                    nc = ref.newcombe(sc[2], sc[1], sb[2], sb[1], lvl)
                    chk(f"{wl} D{age} {seg} retained_base", get("retention", stat="retained_base", **keys), str(sb[2]))
                    chk(f"{wl} D{age} {seg} wilson_low_base", get("retention", stat="wilson_low_base", **keys), rnd(wb[0], 2, 100))
                    chk(f"{wl} D{age} {seg} wilson_high_base", get("retention", stat="wilson_high_base", **keys), rnd(wb[1], 2, 100))
                    chk(f"{wl} D{age} {seg} wilson_low_cur", get("retention", stat="wilson_low_current", **keys), rnd(wc[0], 2, 100))
                    chk(f"{wl} D{age} {seg} wilson_high_cur", get("retention", stat="wilson_high_current", **keys), rnd(wc[1], 2, 100))
                    chk(f"{wl} D{age} {seg} newcombe_low", get("retention", stat="newcombe_low", **keys), rnd(nc[0], 6))
                    chk(f"{wl} D{age} {seg} newcombe_high", get("retention", stat="newcombe_high", **keys), rnd(nc[1], 6))
                    chk(f"{wl} D{age} {seg} level", get("retention", stat="interval_level", **keys), rnd(lvl, 1, 100))
        # movement
        keys = dict(metric=metric, win="W1", seg="all", age=str(age))
        sb = r.window(r.base[0], r.base[1], age, None, "all"); sc = r.window(r.cur[0], r.cur[1], age, None, "all")
        if get("movement", stat="base", **keys) is not None and sb[1] and sc[1]:
            fb, fc = Fraction(sb[2], sb[1]), Fraction(sc[2], sc[1])
            chk(f"movement D{age} base", get("movement", stat="base", **keys), rnd_exact(fb, 2, 100))
            chk(f"movement D{age} current", get("movement", stat="current", **keys), rnd_exact(fc, 2, 100))
            chk(f"movement D{age} change_pp", get("movement", stat="change_pp", **keys), rnd_exact(fc - fb, 6))
        # range
        g = ref2.retention_range(r, age)
        rk = dict(metric=metric, win="W1", seg="all", age=str(age))
        if g is not None and get("range", stat="n", **rk) is not None:
            chk(f"range D{age} current", get("range", stat="current", **rk), rnd_exact(g["current"], 6))
            chk(f"range D{age} n", get("range", stat="n", **rk), str(g["n"]))
            chk(f"range D{age} p_min", get("range", stat="p_min", **rk), rnd_exact(g["p_min"], 4))
            chk(f"range D{age} median", get("range", stat="median", **rk), rnd_exact(g["median"], 6))
            chk(f"range D{age} min", get("range", stat="min", **rk), "" if g["low"] is None else rnd_exact(g["low"], 6))
            chk(f"range D{age} max", get("range", stat="max", **rk), "" if g["high"] is None else rnd_exact(g["high"], 6))
            chk(f"range D{age} position", get("range", stat="position", **rk), g["position"])
        # splits: per segment column
        for col in segcols:
            vals = [s for d, s in segs if d == col]
            parts = []
            for v in vals:
                bb = r.window(r.base[0], r.base[1], age, col, v); cc = r.window(r.cur[0], r.cur[1], age, col, v)
                parts.append((bb[2], bb[1], cc[2], cc[1]))
            rate, mix, terms, tot = ref2.split_effects(parts)
            sk = dict(metric=metric, win="W1", dim=col, seg="all", age=str(age))
            if get("split", stat="rate_effect_pp", **sk) is not None:
                chk(f"split {col} D{age} rate_effect", get("split", stat="rate_effect_pp", **sk), rnd_exact(rate, 6))
                chk(f"split {col} D{age} mix_effect", get("split", stat="mix_effect_pp", **sk), rnd_exact(mix, 6))
                chk(f"split {col} D{age} sum", rnd_exact(rate + mix, 6), rnd_exact(tot, 6))
                ee = [f"{col}={v}" for v, p in zip(vals, parts) if (p[1] == 0) != (p[3] == 0)]
                chk(f"split {col} D{age} entry_exit", get("split", stat="entry_exit", **sk), ", ".join(ee) if ee else "none")
                B0 = sum(p[1] for p in parts); B1 = sum(p[3] for p in parts)
                for v, p, t in zip(vals, parts, terms):
                    ek = dict(metric=metric, win="W1", dim=col, seg=f"{col}={v}", age=str(age))
                    chk(f"split {col}={v} rate_term", get("split", stat="rate_term_pp", **ek), rnd_exact(t, 6))
                    chk(f"split {col}={v} rate_base", get("split", stat="rate_base", **ek), rnd_exact(Fraction(p[0], p[1]) if p[1] else Fraction(p[2], p[3]), 2, 100))
                    chk(f"split {col}={v} rate_cur", get("split", stat="rate_current", **ek), rnd_exact(Fraction(p[2], p[3]) if p[3] else Fraction(p[0], p[1]), 2, 100))
                    chk(f"split {col}={v} share_base", get("split", stat="share_base", **ek), rnd_exact(Fraction(p[1], B0), 1, 100))
                    chk(f"split {col}={v} share_current", get("split", stat="share_current", **ek), rnd_exact(Fraction(p[3], B1), 1, 100))
                    chk(f"split {col}={v} rate_change", get("split", stat="rate_change_pp", **ek), rnd_exact((Fraction(p[2], p[3]) - Fraction(p[0], p[1])) if p[1] and p[3] else Fraction(0), 6))
                    if p[1]:
                        chk(f"split {col}={v} den_change_pct", get("split", stat="denominator_change_pct", **ek), rnd_exact(Fraction(p[3], p[1]) - 1, 2, 100))
    # installs
    head_change = Fraction(1)
    m1 = get("movement", metric="Daily active players", win="W1", seg="all", stat="change")
    direction = "fall" if (m1 is not None and m1.startswith("-")) else "rise"
    if any(k[0] == "installs" and dict(k[1]).get("stat") == "first_day_below_base" for k in by):
        direction = "fall"
    elif any(k[0] == "installs" and dict(k[1]).get("stat") == "first_day_above_base" for k in by):
        direction = "rise"
    for dim, seg in [(None, "all")] + segs:
        res = ref2.installs(r, dim, seg, direction)
        ik = dict(win="W1", seg="all" if dim is None else f"{dim}={seg}")
        if dim: ik["dim"] = dim
        if res is None or get("installs", stat="base", **ik) is None:
            continue
        chk(f"installs {seg} base", get("installs", stat="base", **ik), str(res["base"]))
        chk(f"installs {seg} current", get("installs", stat="current", **ik), str(res["current"]))
        chk(f"installs {seg} change_pct", get("installs", stat="change_pct", **ik), rnd_exact(res["change"], 2, 100))
        side = "below" if direction == "fall" else "above"
        chk(f"installs {seg} first", get("installs", stat=f"first_day_{side}_base", **ik), str(res["first"]))
        chk(f"installs {seg} days", get("installs", stat=f"days_{side}_base", **ik), str(res["days"]))
        chk(f"installs {seg} onset", get("installs", stat="installs_onset", **ik), None if res["onset"] is None else str(res["onset"]))
    return diffs, n

if __name__ == "__main__":
    here = Path(__file__).parent
    tot = 0; alld = []
    for out, csvf in (("outB", "retention.csv"), ("outC", "retention6w.csv")):
        d, n = run(here / out, here / "case44" / csvf, here / "case44/header.md", out)
        print(out, "checks", n, "differences", len(d)); tot += n; alld += d
    for x in alld: print(x)
