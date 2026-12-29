import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/numbers-verify")
from datetime import date
from own import table_csv, contrast
first = date(2026, 10, 19)
t = table_csv(first, 6, 7, "week")  # cohorts: 10-19, 10-26, 11-02, 11-09, 11-16, 11-23 (weeks)
print(t)
for s in [date(2026,10,26), date(2026,11,2), date(2026,11,9), date(2026,11,16)]:
    contrast("6 week cohorts", t, s)
t8 = table_csv(first, 8, 7, "week")
for s in [date(2026,11,2), date(2026,11,9), date(2026,11,16)]:
    contrast("8 week cohorts", t8, s)
