"""Own synthetic day-cohort table: 56 daily cohorts from 2026-10-19, one age (D1), no segment."""
import csv, io, sys
from datetime import date, timedelta
from pathlib import Path
from analyst_iv_diagnose import cohorts as C
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.periods import build_windows
from analyst_iv_diagnose.readers.changelog import Event, Scope
from analyst_iv_diagnose.readers.retention import read_retention
from analyst_iv_diagnose.readers.table import read_table

HEADER = """metric: D1 retention of installs
headline: retention
definition: share of installs that returned
current: 2026-11-23..2026-11-29
base: 2026-11-16..2026-11-22
basis: week_over_week
as_of: 2027-01-31
time_zone: UTC
retention.metric: D1 retention of installs
retention.kind: on
retention.return_event: any session
retention.anchor_event: install
retention.denominator: all_installs
retention.window_model: calendar
retention.lag_days: 0
retention.ages: 1
"""
OUT = Path(__file__).parent

def table_csv(first, n, step, unit, skip=()):
    rows = []
    for i in range(n):
        s = first + timedelta(days=i * step)
        if s in skip: continue
        rows.append(dict(cohort_start=s, cohort_end=s + timedelta(days=step - 1), age=1, age_unit=unit,
                         cohort_size=200 * step + 3 * i, retained=60 * step + (i * 7) % 11))
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    return b.getvalue()

def load(text, name="r.csv"):
    h = read_header(HEADER, source="header.md", flags={}).header
    table = read_retention(read_table(name, text.encode()), h)
    return h, table

def ev(start, ident="ev1"):
    return Event(id=ident, start=start, end=start, end_given=False, kind="release", scope=Scope(pairs=()),
                 rollout_share=None, text="Release", name="Release")

def contrast(label, text, start):
    h, t = load(text)
    r = C.event_contrast(t, h, ev(start), 1)
    print(f"{label:60s} start {start}: ", None if r is None else (r.days_each_side, float(r.change_pp)))

if __name__ == "__main__":
    first = date(2026, 10, 19)
    contrast("56 day cohorts, no hole", table_csv(first, 56, 1, "day"), date(2026, 11, 2))
    contrast("56 day cohorts, hole at 10-24 (start-9)", table_csv(first, 56, 1, "day", skip={date(2026,10,24)}), date(2026, 11, 2))
    contrast("56 day cohorts, hole at 10-30 (start-3) w=1 side", table_csv(first, 56, 1, "day", skip={date(2026,10,30)}), date(2026, 11, 2))
    contrast("56 day cohorts, hole at 10-19 (first day) ", table_csv(first, 56, 1, "day", skip={date(2026,10,19)}), date(2026, 11, 2))
