"""Generate hand-made scenarios: breakdown + change log (+ players)."""
import csv
import datetime as dt
import random
from pathlib import Path
from fractions import Fraction as F

import ref

D = dt.timedelta
VALUES = {"platform": ["iOS", "Android", "Web"], "country": ["US", "ROW"], "tier": ["free", "paid"]}
WEEK = [1.0, 0.98, 0.97, 1.0, 1.05, 1.12, 1.1]
KINDS = ["release", "campaign", "incident", "holiday", "experiment_ramp", "definition_change", "tracking_change"]


def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def header_text(cur, base, agg="mean", basis="week_over_week", extra=""):
    return (
        "metric: Daily active players\n"
        "definition: distinct players with at least one session on a UTC calendar day\n"
        f"current: {cur[0]}..{cur[1]}\nbase: {base[0]}..{base[1]}\nbasis: {basis}\n"
        f"aggregation: {agg}\nas_of: {cur[1] + D(days=2)}\ntime_zone: UTC\n{extra}"
    )


def make_breakdown(folder, rnd, *, last, dims, hist=84, tie=False, with_total=None, drop=None):
    folder = Path(folder)
    cur = (last - D(days=6), last)
    base = (cur[0] - D(days=7), cur[0] - D(days=1))
    first = last - D(days=hist - 1)
    keys = [()]
    for dm in dims:
        keys = [k + (v,) for k in keys for v in VALUES[dm]]
    level = {k: rnd.randint(40, 60) if tie else rnd.randint(100, 3000) for k in keys}
    if drop is None:
        drops = []
        for _ in range(rnd.choice([1, 1, 2])):
            scope = rnd.choice([[], [("platform", "iOS")], [("platform", "Android")], [("country", "US")], [("platform", "Android"), ("country", "US")]])
            scope = [(a, b) for a, b in scope if a in dims]
            drops.append((scope, base[1] + D(days=rnd.randint(-1, 5)), rnd.choice([0.5, 0.65, 0.8, 0.9, 1.1, 1.3, 1.6])))
    else:
        drops = [drop]
    with_total = rnd.random() < 0.5 if with_total is None else with_total
    rows = []
    for i in range(hist):
        day = first + D(days=i)
        tot = 0
        for k in keys:
            v = level[k] * WEEK[day.weekday()] * (1 if tie else (1 + rnd.uniform(-0.02, 0.02)))
            for scope, dday, factor in drops:
                if day >= dday and all(k[dims.index(a)] == b for a, b in scope):
                    v *= factor
            v = round(v, 1)
            if tie:
                v = int(level[k] - sum(5 * (1 if factor < 1 else -1) for scope, dday, factor in drops if day >= dday and all(k[dims.index(a)] == b for a, b in scope)))
            tot += v
            rows.append((day.isoformat(), *k, v))
        if with_total:
            rows.append((day.isoformat(), *(["(total)"] * len(dims)), round(tot, 1)))
    write_csv(folder / "breakdown.csv", ["period", *dims, "value"], rows)
    (folder / "header.md").write_text(header_text(cur, base))
    return cur, base, first


def make_events(folder, rnd, *, cur, base, onsets, dims, n_extra=3):
    """Events anchored on the reference onsets (boundaries), plus random ones."""
    folder = Path(folder)
    vals = [(dm, v) for dm in dims for v in VALUES[dm]]
    scopes = ["all"]
    scopes += [f"{a}={b}" for a, b in vals]
    if len(dims) >= 2:
        scopes += [f"{vals[0][0]}={vals[0][1]};{vals[-1][0]}={vals[-1][1]}"]
        scopes += [f"{dims[0]}={VALUES[dims[0]][0]};{dims[1]}={VALUES[dims[1]][1]}"]
    scopes += ["region=EU", f"{dims[0]}=Windows"]
    anchors = []
    for on in onsets:
        if isinstance(on, dt.date):
            for off in (-15, -14, -13, -1, 0, 1, 13, 14, 15):
                anchors.append(on + D(days=off))
    anchors += [base[0], cur[1], base[0] - D(days=14), cur[1] + D(days=14)]
    ev = []
    pool = anchors[:]
    rnd.shuffle(pool)
    for a in pool[: rnd.randint(3, 9)]:
        ev.append(a)
    for _ in range(n_extra):
        ev.append(base[0] + D(days=rnd.randint(-40, 14)))
    if ev and rnd.random() < 0.7:   # two events on one day
        ev.append(rnd.choice(ev))
    rows = []
    for a in ev:
        end = "" if rnd.random() < 0.5 else (a + D(days=rnd.choice([0, 0, 1, 3, 10, 14, 30]))).isoformat()
        rows.append((a.isoformat(), end, rnd.choice(KINDS), rnd.choice(scopes),
                     rnd.choice(["", "", "10%", "50%"]), f"Event {len(rows) + 1}: something"))
    if not rows:
        rows.append((base[0].isoformat(), "", "release", "all", "", "Only: one"))
    write_csv(folder / "changelog.csv", ["start", "end", "kind", "scope", "rollout_share", "text"], rows)
    return rows
