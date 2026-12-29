"""The computed families of the Tiny Kingdoms case from the generator's files.

A stand-in for the compute modules until they exist (standard library only).

    CASE_DATA=<folder of make_files.py and gen_retention.py> python3 -B case_numbers.py

The default folder is ./data next to this file. The rank, onset, change-log, contrast and installs
families are computed here, up to the contrast; the retention headline, the lifecycle and the
looks are not.
"""

import csv
import datetime as dt
import math
import os
import pathlib
import statistics
from fractions import Fraction
from statistics import NormalDist

HERE = pathlib.Path(__file__).parent
DATA = pathlib.Path(os.environ.get("CASE_DATA", HERE / "data"))
iso = dt.date.fromisoformat
L = 14
K_WEEKS = 4
N_MIN = 4
FLOOR = Fraction(1, 10)
MOVE_FLOOR = Fraction(1, 10)
P_MIN_ACT = Fraction(1, 10)
CONTRAST_MIN_DAYS = 7
Z95 = NormalDist().inv_cdf(0.975)

# ---------------------------------------------------------------- breakdown
bd = list(csv.DictReader(open(DATA / "breakdown.csv", newline="")))
DAYS = sorted({r["period"] for r in bd})
D0 = iso(DAYS[0])
cells = {}
for r in bd:
    if r["platform"] != "(total)":
        cells[(r["period"], r["platform"], r["country"])] = int(r["value"])


def series(filt):
    return [sum(v for (d, p, c), v in cells.items() if d == day and filt(p, c)) for day in DAYS]


S = {
    "all": series(lambda p, c: True),
    "platform=iOS": series(lambda p, c: p == "iOS"),
    "platform=Android": series(lambda p, c: p == "Android"),
    "country=US": series(lambda p, c: c == "US"),
    "country=ROW": series(lambda p, c: c == "ROW"),
}
for p in ("iOS", "Android"):
    for c in ("US", "ROW"):
        S[f"platform={p};country={c}"] = series(lambda pp, cc, p=p, c=c: pp == p and cc == c)


def wk(x):
    return [Fraction(sum(x[7 * k : 7 * k + 7]), 7) for k in range(len(x) // 7)]


# ---------------------------------------------------------------- rank
# the centre is the median of all n+1 changes
def rank(x, back=0):
    w = wk(x)
    last = len(w) - 1 - back
    c = w[last] / w[last - 1] - 1
    h = [w[k] / w[k - 1] - 1 for k in range(1, last)]
    n = len(h)
    med = statistics.median(h + [c])
    dc = abs(c - med)
    if n < N_MIN:
        pos = "cannot_be_judged"
    elif all(dc > abs(v - med) for v in h):
        pos = "beyond_all"
    elif min(h) <= c <= max(h):
        pos = "within"
    else:
        pos = "edge"
    return dict(
        n=n, p_min=Fraction(1, n + 1), c=c, median=med, min=min(h), max=max(h), position=pos
    )


# ---------------------------------------------------------------- onset
# the baseline is anchored at the candidate day d
def onset(x, direction=-1, k=K_WEEKS, d0=D0):
    """The first day d, from the base window's first day on, such that every day e from d to the
    last day of the current window lies below the minimum (above the maximum, for a rise) of the
    same weekday as e over the k weeks before d (the k days of that weekday in [d - 7k, d - 1]).

    Returns (date | None | "not_located", n - d). `not_located`: d is the base window's first day
    (the fall began before the pair of windows). Needs 7 * k + 14 days (the table's last 14 days
    are the two windows).
    """
    n = len(x)
    if n < 7 * k + 14:
        return None, 0
    for d in range(n - 14, n):
        for e in range(d, n):
            m0 = (e - d) // 7 + 1  # e - 7 * m0 is the last day with e's weekday before d
            base = [x[e - 7 * (m0 + i)] for i in range(k)]
            if not (x[e] < min(base) if direction < 0 else x[e] > max(base)):
                break
        else:
            return ("not_located", 14) if d == n - 14 else (d0 + dt.timedelta(days=d), n - d)
    return None, 0


# ---------------------------------------------------------------- change log
EV = list(csv.DictReader(open(DATA / "changelog.csv", newline="")))
for i, e in enumerate(EV, 1):
    e["id"] = f"ev{i}"
    e["s"] = iso(e["start"])
    e["e"] = iso(e["end"]) if e["end"] else e["s"]
    e["name"] = e["text"].split(":")[0]


def scope_dims(sc):
    return {} if sc == "all" else dict(p.split("=") for p in sc.split(";"))


def intersects(a, b):
    da, db = scope_dims(a), scope_dims(b)
    return all(da[k] == db[k] for k in da if k in db)


def meets(e, lo, hi):
    return e["s"] <= hi and e["e"] >= lo


def series_of(scope):
    return scope if scope in ("platform=iOS", "platform=Android") else "all"


def in_L(onset_date):
    """listed events of any scope whose interval meets [onset - L, onset] (candidates.n_in_L)"""
    lo = onset_date - dt.timedelta(days=L)
    return [e for e in EV if meets(e, lo, onset_date)]


def chance(n_in_L_value):
    """the lag filter without the scope condition over the days on which the onset rule can place an
    onset, the 14 days of the pair of windows: the number of days on which it names at least
    `n_in_L_value` listed events, and the number of days checked, and the histogram"""
    days = [D0 + dt.timedelta(days=i) for i in range(len(DAYS) - 14, len(DAYS))]
    counts = [sum(1 for e in EV if meets(e, d - dt.timedelta(days=L), d)) for d in days]
    hist = {}
    for c in counts:
        hist[c] = hist.get(c, 0) + 1
    return sum(1 for c in counts if c >= n_in_L_value), len(days), hist


# ---------------------------------------------------------------- retention helpers
def load_ret(path):
    rows = [r for r in csv.DictReader(open(path, newline="")) if int(r["age"]) == 1]
    return {
        (r["platform"], iso(r["cohort_start"])): (int(r["cohort_size"]), int(r["retained"]))
        for r in rows
    }


RET2 = load_ret(DATA / "retention.csv")
RET6 = load_ret(DATA / "retention6w.csv") if (DATA / "retention6w.csv").exists() else None


def agg(R, seg, lo, hi):
    n = x = 0
    d = lo
    while d <= hi:
        a, b = R[(seg, d)]
        n += a
        x += b
        d += dt.timedelta(days=1)
    return n, x


def wilson(x, n, z):
    p = x / n
    z2 = z * z
    c = (p + z2 / (2 * n)) / (1 + z2 / n)
    h = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return c - h, c + h


def newcombe(x1, n1, x0, n0, z):
    l1, u1 = wilson(x1, n1, z)
    l0, u0 = wilson(x0, n0, z)
    p1, p0 = x1 / n1, x0 / n0
    d = p1 - p0
    return d - math.sqrt((p1 - l1) ** 2 + (u0 - p0) ** 2), d + math.sqrt(
        (u1 - p1) ** 2 + (p0 - l0) ** 2
    )


BW = (iso("2026-11-16"), iso("2026-11-22"))
CW = (iso("2026-11-23"), iso("2026-11-29"))


def contrast(R, seg, start, rng):
    """w whole weeks each side (same weekday composition), at least CONTRAST_MIN_DAYS = 7 days
    each side."""
    lo, hi = rng
    before_days = (start - lo).days
    from_days = (hi - start).days + 1
    w = min(before_days // 7, from_days // 7)
    if w < 1:
        return None
    b0, b1 = start - dt.timedelta(days=7 * w), start - dt.timedelta(days=1)
    f0, f1 = start, start + dt.timedelta(days=7 * w - 1)
    nb, xb = agg(R, seg, b0, b1)
    nf, xf = agg(R, seg, f0, f1)
    low, high = newcombe(xf, nf, xb, nb, Z95)
    return dict(
        w=w,
        days=7 * w,
        rate_before=xb / nb,
        rate_from=xf / nf,
        change=xf / nf - xb / nb,
        low=low,
        high=high,
        before=(b0, b1),
        frm=(f0, f1),
    )


def installs_timing(R, seg, direction=-1):
    """the `installs` family: base, current, change_pct over the two windows (any cohort grain); for
    day-grain cohorts first_day_below_base, days_below_base and, when the table holds 42 days up to
    the end of the current window, installs_onset by the onset rule over the pair of windows"""
    cw0 = CW[0]
    out = []
    for i in range(7):
        d = cw0 + dt.timedelta(days=i)
        b = d - dt.timedelta(days=7)
        cur, base = R[(seg, d)][0], R[(seg, b)][0]
        out.append((d, cur, base, (cur < base) if direction < 0 else (cur > base)))
    first = next((d for d, c, b, f in out if f), None)
    n = sum(1 for _, _, _, f in out if f)
    base_n = sum(R[(seg, BW[0] + dt.timedelta(days=i))][0] for i in range(7))
    cur_n = sum(R[(seg, cw0 + dt.timedelta(days=i))][0] for i in range(7))
    days = sorted({d for (s, d) in R if s == seg})
    onset_ = "not_computable"
    if len(days) >= 42:
        x = [R[(seg, d)][0] for d in days]
        onset_, _ = onset(x, direction, K_WEEKS, days[0])
    return dict(
        first=first,
        n=n,
        onset=onset_,
        detail=out,
        base=base_n,
        current=cur_n,
        change=Fraction(cur_n, base_n) - 1,
    )


if __name__ == "__main__":
    w = {k: wk(v) for k, v in S.items()}
    T0, T1 = w["all"][12], w["all"][13]
    delta = T1 - T0
    print("== total", float(T0), float(T1), float(delta), f"{float(delta / T0 * 100):+.2f}%")
    for name in ("all", "platform=iOS", "platform=Android", "country=US", "country=ROW"):
        r1, r0 = rank(S[name]), rank(S[name], 1)
        print(
            f"{name:18s} W1 {r1['position']:10s} n={r1['n']} c={float(r1['c']) * 100:+.2f} "
            f"RAW min={float(r1[chr(109)+chr(105)+chr(110)])!r} median={float(r1[chr(109)+chr(101)+chr(100)+chr(105)+chr(97)+chr(110)])!r} "
            f"max={float(r1['max']) * 100:+.2f} | W0 {r0['position']} "
            f"median={float(r0['median']) * 100:+.2f} | onset {onset(S[name], -1)}"
        )
    print("== crossed additive cells")
    cs = {}
    for p in ("iOS", "Android"):
        for c in ("US", "ROW"):
            k = f"platform={p};country={c}"
            a, b = w[k][12], w[k][13]
            d = b - a
            above = abs(d) >= FLOOR * abs(delta)
            cs[k] = (a, b, d)
            print(
                f"{k:28s} base {float(a):9.1f} cur {float(b):9.1f} chg {float(d):+8.1f} "
                f"own {float(d / a * 100):+.2f}% contribution {float(d / T0 * 100):+.2f} pp "
                f"share {float(d / delta * 100):.1f}% (withheld={not above}) "
                f"base share {float(a / T0 * 100):.1f}% cur share {float(b / T1 * 100):.1f}%"
            )
    print("== relations (headline fell; series onset in the direction of the fall)")
    ons = {s: onset(S[s], -1) for s in ("all", "platform=iOS", "platform=Android")}
    for e in EV:
        s = series_of(e["scope"])
        o, run = ons[s]
        line = (
            f"{e['id']} {e['text'][:34]:34s} scope {e['scope']:17s} series {s:16s} "
            f"onset {o} (run {run})"
        )
        if isinstance(o, dt.date):
            ov = [
                f["id"]
                for f in EV
                if f["id"] != e["id"]
                and meets(f, o - dt.timedelta(days=L), o + dt.timedelta(days=L))
            ]
            ovs = [f["id"] for f in EV if f["id"] in ov and intersects(e["scope"], f["scope"])]
            line += (
                f" lag_start {(o - e['s']).days} lag_end {(o - e['e']).days} "
                f"in_window {e['s'] <= o and e['e'] >= o - dt.timedelta(days=L)} "
                f"overlaps {ov} in scope {ovs}"
            )
        print(line)
    for s in ("all", "platform=iOS"):
        o = ons[s][0]
        if isinstance(o, dt.date):
            ins = in_L(o)
            atl, chk, hist = chance(len(ins))
            on_day = [e["id"] for e in EV if meets(e, o, o)]
            print(
                f"candidates[{s}] onset {o}: n_in_L {len(ins)} {[e['id'] for e in ins]}; "
                f"n_on_onset_day {len(on_day)}; at least {len(ins)} on {atl} of {chk} days; "
                f"histogram {hist}"
            )
    print("== retention 2-week: installs timing (direction fall)")
    for seg in ("all", "iOS", "Android"):
        t = installs_timing(RET2, seg)
        print(
            seg,
            "first",
            t["first"],
            "days_below",
            t["n"],
            f"change {float(t['change']) * 100:+.2f}% ({t['base']} -> {t['current']})",
            "onset",
            t["onset"],
        )
    if RET6:
        print("== retention 6-week: installs timing")
        for seg in ("all", "iOS", "Android"):
            t = installs_timing(RET6, seg)
            print(
                seg,
                "first",
                t["first"],
                "days_below",
                t["n"],
                f"change {float(t['change']) * 100:+.2f}%",
                "onset",
                t["onset"],
            )
        print("== contrast, 6-week table (fixture retention6w)")
        for evn, seg, start in (
            ("ev4", "Android", "2026-11-17"),
            ("ev5", "iOS", "2026-11-19"),
            ("ev6", "all", "2026-11-26"),
        ):
            c = contrast(RET6, seg, iso(start), (iso("2026-10-19"), iso("2026-11-29")))
            if c:
                print(
                    evn,
                    seg,
                    f"w={c['w']} before {c['before'][0]}..{c['before'][1]} "
                    f"from {c['frm'][0]}..{c['frm'][1]} "
                    f"rate_before {c['rate_before'] * 100:.2f}% "
                    f"rate_from {c['rate_from'] * 100:.2f}% "
                    f"change {c['change'] * 100:+.2f} pp "
                    f"[{c['low'] * 100:+.2f}, {c['high'] * 100:+.2f}]",
                )
            else:
                print(evn, seg, "too few comparable cohort days")
    print("== contrast, 2-week table (case)")
    for evn, seg, start in (
        ("ev4", "Android", "2026-11-17"),
        ("ev5", "iOS", "2026-11-19"),
        ("ev6", "all", "2026-11-26"),
    ):
        c = contrast(RET2, seg, iso(start), (iso("2026-11-16"), iso("2026-11-29")))
        print(evn, seg, "too few comparable cohort days" if c is None else c)
