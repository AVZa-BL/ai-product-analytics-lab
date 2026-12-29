"""Hand-made retention tables (more than forty), each with its own header; compared with the reference."""
import csv, io, random, traceback
from datetime import date, timedelta
from pathlib import Path
import harness

HERE = Path(__file__).parent
OUT = HERE / "tables"
OUT.mkdir(exist_ok=True)

HEADER = """metric: D1 retention of installs
headline: retention
definition: share of installs that returned
current: {cur}
base: {base}
basis: week_over_week
as_of: {as_of}
time_zone: UTC
retention.metric: D1 retention of installs
retention.kind: on
retention.return_event: any session
retention.anchor_event: install
retention.denominator: all_installs
retention.window_model: {model}
retention.lag_days: {lag}
retention.ages: {ages}
"""

def d(s): return date.fromisoformat(s)

def week_str(last):  # the 7 days ending at `last`
    return f"{last - timedelta(days=6)}..{last}"

def make(name, *, first, days, grain="day", ages=(1,), unit="day", segs=None, size=None, kept=None,
         cur_last=None, as_of=None, model="calendar", lag=0, ages_header=None, blank=(), skip=(), drop_total=False):
    """segs: {column: [values]}; size(day, seg, col) -> int; kept(day, seg, col, age, size) -> int."""
    segs = segs or {}
    cols = list(segs)
    size = size or (lambda day, seg, col: 100)
    kept = kept or (lambda day, seg, col, age, n: n * 4 // 10)
    rows = []
    step = 7 if grain == "week" else 1
    n_cohorts = days // step
    for i in range(n_cohorts):
        start = first + timedelta(days=i * step)
        end = start + timedelta(days=step - 1)
        for age in ages:
            for col, seg in [(None, "all")] + [(c, v) for c in cols for v in segs[c]]:
                if (start, age, seg) in skip:
                    continue
                n = size(start, seg, col)
                r = kept(start, seg, col, age, n)
                rec = {"cohort_start": start, "cohort_end": end, "age": age, "age_unit": unit,
                       "cohort_size": n, "retained": "" if (start, age, seg) in blank else r}
                for c in cols:
                    rec[c] = seg if c == col else "all"
                rows.append(rec)
    fields = ["cohort_start", "cohort_end", "age", "age_unit", "cohort_size", "retained"] + cols
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader(); w.writerows(rows)
    path = OUT / f"{name}.csv"
    path.write_text(buf.getvalue())
    cur_last = cur_last or (first + timedelta(days=days - 1))
    as_of = as_of or (cur_last + timedelta(days=40))
    hdr = HEADER.format(cur=week_str(cur_last), base=week_str(cur_last - timedelta(days=7)), as_of=as_of,
                        model=model, lag=lag, ages=",".join(map(str, ages_header or ages)))
    return name, path, hdr

CASES = []
def add(*a, **k):
    CASES.append(make(*a, **k))

rng = random.Random(20261229)
base_first = d("2026-10-05")

# 1-8: shapes of one dimension
add("one_cohort", first=d("2026-11-23"), days=1, cur_last=d("2026-11-29"))
add("two_windows_exact", first=d("2026-11-16"), days=14)
add("history_6w", first=d("2026-10-19"), days=42, segs={"platform": ["iOS", "Android"]})
add("zero_retained", first=d("2026-10-19"), days=42, kept=lambda *a: 0, segs={"platform": ["iOS", "Android"]})
add("all_retained", first=d("2026-10-19"), days=42, kept=lambda day, seg, col, age, n: n, segs={"platform": ["iOS", "Android"]})
add("size_1", first=d("2026-10-19"), days=42, size=lambda *a: 1, kept=lambda day, seg, col, age, n: (day.day % 2), segs={"platform": ["iOS", "Android"]})
add("size_5", first=d("2026-10-19"), days=42, size=lambda *a: 5, kept=lambda day, seg, col, age, n: (day.day % 6) if (day.day % 6) <= 5 else 5)
add("size_10000", first=d("2026-10-19"), days=42, size=lambda *a: 10000, kept=lambda day, seg, col, age, n: 4000 + (day.toordinal() * 37) % 50, segs={"platform": ["iOS", "Android"]})
# 9-12: identical segments, empty segment, tiny segments
add("identical_segments", first=d("2026-10-19"), days=42, segs={"platform": ["iOS", "Android"]}, size=lambda *a: 200, kept=lambda day, seg, col, age, n: 77)
add("segment_no_installs", first=d("2026-10-19"), days=42, segs={"platform": ["iOS", "Android", "Web"]},
    size=lambda day, seg, col: 0 if seg == "Web" else (100 if col is None else 50), kept=lambda day, seg, col, age, n: 0 if n == 0 else n * 3 // 10)
add("segment_no_base_installs", first=d("2026-10-19"), days=42, segs={"platform": ["iOS", "Web"]},
    size=lambda day, seg, col: (0 if (seg == "Web" and day < d("2026-11-23")) else (60 if col else 120)), kept=lambda day, seg, col, age, n: n // 3)
add("tiny_segment", first=d("2026-10-19"), days=42, segs={"platform": ["iOS", "Tiny"]},
    size=lambda day, seg, col: (1 if seg == "Tiny" else (500 if col else 501)), kept=lambda day, seg, col, age, n: (n // 2))
# 13-17: window edges
add("edge_first_cohort_is_base_first", first=d("2026-11-16"), days=14, cur_last=d("2026-11-29"))
add("edge_one_day_short_at_start", first=d("2026-11-17"), days=13, cur_last=d("2026-11-29"))
add("edge_one_day_short_at_end", first=d("2026-11-16"), days=13, cur_last=d("2026-11-29"))
add("edge_last_cohort_one_day_after", first=d("2026-11-16"), days=15, cur_last=d("2026-11-29"))
add("edge_as_of_is_last_cohort_day_plus_1", first=d("2026-10-19"), days=42, cur_last=d("2026-11-29"), as_of=d("2026-11-30"))
add("edge_as_of_is_last_cohort_day_plus_2", first=d("2026-10-19"), days=42, cur_last=d("2026-11-29"), as_of=d("2026-12-01"))
add("edge_as_of_is_last_cohort_day", first=d("2026-10-19"), days=42, cur_last=d("2026-11-29"), as_of=d("2026-11-29"))
# 18-19: leap day and year end
add("leap_day", first=d("2028-01-17"), days=42, cur_last=d("2028-02-29"), segs={"platform": ["iOS", "Android"]}, as_of=d("2028-03-05"))
add("leap_day_in_base", first=d("2028-01-24"), days=42, cur_last=d("2028-03-06"), segs={"platform": ["iOS", "Android"]}, as_of=d("2028-03-10"))
add("year_end", first=d("2026-11-16"), days=42, cur_last=d("2026-12-27"), segs={"platform": ["iOS", "Android"]}, as_of=d("2027-01-05"))
# 21-24: ages
add("ages_1_7_30_late_cohorts", first=d("2026-09-14"), days=84, cur_last=d("2026-12-06"), ages=(1, 7, 30), segs={"platform": ["iOS", "Android"]}, as_of=d("2026-12-08"))
add("ages_1_7_recent_not_observable", first=d("2026-10-19"), days=42, cur_last=d("2026-11-29"), ages=(1, 7), segs={"platform": ["iOS", "Android"]}, as_of=d("2026-12-03"))
add("age_0", first=d("2026-10-19"), days=42, ages=(0, 1), kept=lambda day, seg, col, age, n: n if age == 0 else n // 3)
add("lag_2", first=d("2026-10-19"), days=42, lag=2, as_of=d("2026-12-01"), segs={"platform": ["iOS", "Android"]})
add("model_24h", first=d("2026-10-19"), days=42, model="24h", as_of=d("2026-12-01"), segs={"platform": ["iOS", "Android"]})
# 25-28: week cohorts
add("week_cohorts_age1week", first=d("2026-10-05"), days=56, grain="week", unit="week", cur_last=d("2026-11-29"), segs={"platform": ["iOS", "Android"]}, size=lambda *a: 700, kept=lambda day, seg, col, age, n: 210 + day.day)
add("week_cohorts_age7days", first=d("2026-10-05"), days=56, grain="week", unit="day", ages=(7,), cur_last=d("2026-11-29"), size=lambda *a: 700, kept=lambda day, seg, col, age, n: 200)
add("week_cohorts_two_ages", first=d("2026-10-05"), days=56, grain="week", unit="week", ages=(1, 2), cur_last=d("2026-11-29"), as_of=d("2026-12-03"), segs={"platform": ["iOS", "Android"]})
add("week_cohorts_blank", first=d("2026-10-05"), days=56, grain="week", unit="week", cur_last=d("2026-11-29"), blank={(d("2026-11-16"), 1, "all")})
# 29-32: ties in the rank
add("rank_ties_constant_rate", first=d("2026-10-19"), days=42, kept=lambda day, seg, col, age, n: n * 4 // 10)
add("rank_ties_two_levels", first=d("2026-10-19"), days=42, kept=lambda day, seg, col, age, n: 40 if (day - d("2026-10-19")).days // 7 % 2 == 0 else 41, size=lambda *a: 100)
add("rank_equal_to_median_edge", first=d("2026-10-19"), days=42, kept=lambda day, seg, col, age, n: 40 + ((day - d("2026-10-19")).days // 7) * 2, size=lambda *a: 100)
add("rank_current_equal_to_extreme", first=d("2026-10-19"), days=42, kept=lambda day, seg, col, age, n: [40, 42, 40, 42, 40, 42][(day - d("2026-10-19")).days // 7], size=lambda *a: 100)
# 33-36: holes, blanks, missing rows
add("blank_in_current", first=d("2026-10-19"), days=42, blank={(d("2026-11-25"), 1, "all")}, segs={"platform": ["iOS", "Android"]})
add("blank_in_history", first=d("2026-10-19"), days=42, blank={(d("2026-10-30"), 1, "all")})
add("row_missing_in_current", first=d("2026-10-19"), days=42, skip={(d("2026-11-26"), 1, "iOS")}, segs={"platform": ["iOS", "Android"]})
add("row_missing_hole_in_future_of_event", first=d("2026-10-19"), days=42, skip={(d("2026-11-27"), 1, "all")})
# 37-: random tables
for k in range(30):
    ndays = rng.choice([14, 21, 28, 35, 42, 49])
    first = base_first + timedelta(days=rng.randrange(0, 30))
    cur_last = first + timedelta(days=ndays - 1)
    nseg = rng.choice([0, 1, 2, 3])
    values = ["A", "B", "C"][:nseg]
    ages = rng.choice([(1,), (1, 7), (1, 7, 30), (7,), (3, 14)])
    rate = rng.choice([0.001, 0.02, 0.1, 0.4, 0.5, 0.9, 0.99, 0.999])
    base_n = rng.choice([1, 3, 20, 150, 800, 10000])
    jitter = rng.choice([0, 0.1, 0.5])
    model = rng.choice(["calendar", "24h"])
    lag = rng.choice([0, 0, 1, 3])
    as_of = cur_last + timedelta(days=rng.choice([2, 3, 8, 15, 31, 35]))
    def size(day, seg, col, base_n=base_n, jitter=jitter, nseg=nseg, rr=random.Random(k)):
        n = int(base_n * (1 + jitter * (rr.random() - 0.5)))
        n = max(n, 0 if k % 7 == 0 else 1)
        return n if col is None else max(0, n // max(nseg, 1) + (rr.randrange(3)))
    def kept(day, seg, col, age, n, rate=rate, rr=random.Random(k + 1000)):
        r = min(1.0, max(0.0, rate * (1 + 0.2 * (rr.random() - 0.5))))
        return min(n, int(round(n * r)))
    add(f"random_{k:02d}", first=first, days=ndays, ages=ages, segs={"platform": values} if values else None,
        size=size, kept=kept, cur_last=cur_last, as_of=as_of, model=model, lag=lag)

if __name__ == "__main__":
    total = 0; bad = 0; crashes = []
    for name, path, hdr in CASES:
        try:
            first_start = min(date.fromisoformat(r["cohort_start"]) for r in csv.DictReader(open(path)))
            diffs, n = harness.compare_all(name, path, hdr, events=[first_start + timedelta(days=7*i) for i in range(1, 6)])
        except Exception as exc:
            crashes.append((name, repr(exc)))
            traceback.print_exc(limit=3)
            continue
        total += n
        bad += len(diffs)
        status = "ok" if not diffs else f"{len(diffs)} DIFFS"
        print(f"{name:45s} checks {n:4d}  {status}")
        for x in diffs[:6]:
            print("    ", x)
    print("tables", len(CASES), "checks", total, "differences", bad, "crashes", crashes)
