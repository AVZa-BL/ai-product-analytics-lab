"""Write the six-week retention table (D1, install-day cohorts 2026-10-19..2026-11-29) of the Tiny Kingdoms case (seed 44, UA pause 0.50) for fixture retention6w.
    python3 -B gen_retention.py [OUT_DIR]      # default ./data next to this file; run make_files.py first into the same folder: the check compares the two case weeks with its two-week table
Standard library only."""
import sys, csv, datetime as dt, pathlib
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import sim
from collections import defaultdict
WS = sim.WARM_START
def day(d): return WS + dt.timedelta(days=d)
def build(seed=44, pause=0.50, first="2026-10-19", last="2026-11-29", tutorial=None):
    if tutorial is not None: sim.TUTORIAL_D1 = tutorial
    s = sim.simulate(seed, pause)
    players, act = s["players"], s["activity"]
    lo = (dt.date.fromisoformat(first) - WS).days; hi = (dt.date.fromisoformat(last) - WS).days
    inst = defaultdict(int); ret = defaultdict(int)
    last_complete = (dt.date(2026, 11, 30) - WS).days     # as_of 2026-12-01
    for (pid, i0, p, c, ci), a in zip(players, act):
        if lo <= i0 <= hi:
            inst[(i0, p)] += 1
            if i0 + 1 <= last_complete and (i0 + 1) in set(a): ret[(i0, p)] += 1
    rows = []
    for i0 in range(lo, hi + 1):
        tn = tx = 0
        for p in sim.PLATFORMS:
            rows.append((day(i0).isoformat(), day(i0).isoformat(), 1, "day", inst[(i0, p)], ret[(i0, p)], p))
            tn += inst[(i0, p)]; tx += ret[(i0, p)]
        rows.append((day(i0).isoformat(), day(i0).isoformat(), 1, "day", tn, tx, "all"))
    return rows
if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "data"); out.mkdir(parents=True, exist_ok=True)
    rows = build()
    with open(out / "retention6w.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(("cohort_start", "cohort_end", "age", "age_unit", "cohort_size", "retained", "platform")); w.writerows(rows)
    case = [r for r in csv.DictReader(open(out / "retention.csv", newline="")) if r["age"] == "1"]
    mine = {(r[0], r[6]): (r[4], r[5]) for r in rows}
    bad = sum(1 for r in case if mine[(r["cohort_start"], r["platform"])] != (int(r["cohort_size"]), int(r["retained"])))
    print("rows", len(rows), "case rows compared", len(case), "differences", bad)
