from datetime import date, timedelta
from fractions import Fraction
from analyst_iv_diagnose.periods import parse_period, build_windows
from analyst_iv_diagnose.rank import find_onset
cur = parse_period("2026-11-23..2026-11-29"); base = parse_period("2026-11-16..2026-11-22")
w = build_windows(cur, base, "week_over_week")
start = base.first - timedelta(weeks=6)
def series(fn, skip=None):
    d = {}
    day = start
    while day <= cur.last:
        if day != skip:
            d[day] = Fraction(fn(day))
        day += timedelta(days=1)
    return d
# 1: falls on 2026-11-24 to 2026-11-26 (3 days) then back to 100 for the last 3 days
fell_then_back = series(lambda d: 80 if date(2026,11,24) <= d <= date(2026,11,26) else 100)
print("fell 3 days then recovered:", find_onset(fell_then_back, w, direction="fall"))
# 2: falls from 2026-11-24 to the end (onset)
fell_stays = series(lambda d: 80 if d >= date(2026,11,24) else 100)
print("fell and stayed:", find_onset(fell_stays, w, direction="fall"))
# 3: one day missing from the 42 needed
print("one missing day:", find_onset(series(lambda d: 100, skip=date(2026,10,20)), w, direction="fall"))
