import os, sys
sys.path.insert(0, os.getcwd())
import dataclasses
from datetime import date
from tests.test_cohorts import case_header, read, WEEK_HEAD, LAST_WEEK, THIS_WEEK
from analyst_iv_diagnose.cohorts import retention_cells, older_cells, installs
from analyst_iv_diagnose.periods import DateRange, build_windows

header = dataclasses.replace(
    case_header(),
    current=DateRange(first=date(2026, 11, 29), last=date(2026, 11, 29)),
    base=DateRange(first=date(2026, 11, 22), last=date(2026, 11, 22)),
    basis="day_vs_week_earlier",
    as_of=date(2026, 12, 10),
)
windows = build_windows(header.current, header.base, header.basis)
print(windows)
table = read(WEEK_HEAD + LAST_WEEK + THIS_WEEK)
try:
    print(retention_cells(table, header, windows))
except Exception as e:
    print("retention_cells raised", type(e).__name__, e)
try:
    print(installs(table, header, windows, "fall"))
except Exception as e:
    print("installs raised", type(e).__name__, e)
try:
    print(older_cells(table, header, windows))
except Exception as e:
    print("older_cells raised", type(e).__name__, e)
