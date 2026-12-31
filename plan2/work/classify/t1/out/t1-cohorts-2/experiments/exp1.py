import os
import sys

sys.path.insert(0, os.getcwd())

from datetime import date, timedelta

from tests.test_cohorts import case_header, windows_of, read
from analyst_iv_diagnose.cohorts import retention_cells, installs, older_cells

HEAD2 = "cohort_start,cohort_end,age,age_unit,cohort_size,retained,platform,country\n"


def two_dims(first=date(2026, 11, 2), days=28):
    lines = [HEAD2]
    for n in range(days):
        day = first + timedelta(days=n)
        rows = [
            (100, 40, "all", "all"),
            (60, 25, "iOS", "all"),
            (40, 15, "Android", "all"),
            (70, 30, "all", "DE"),
            (30, 10, "all", "US"),
        ]
        for size, kept, plat, ctry in rows:
            lines.append(f"{day},{day},1,day,{size},{kept},{plat},{ctry}\n")
    return "".join(lines)


header = case_header()
table = read(two_dims())
print(table.segment_columns)
cells = retention_cells(table, header, windows_of(header))
for c in cells:
    print(c.dim, c.seg, c.state, c.segment_sum, c.absent_row, c.newcombe and round(c.newcombe.level, 5))
print([(r.dim, r.seg, r.base, r.current) for r in installs(table, header, windows_of(header), "fall")])
print([(c.dim, c.seg, c.segment_sum) for c in older_cells(table, header, windows_of(header))])
