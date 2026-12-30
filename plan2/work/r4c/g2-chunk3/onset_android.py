import csv
from datetime import date, timedelta
from collections import defaultdict
rows = list(csv.DictReader(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/r4c/g2-chunk3/case/breakdown.csv")))
daily = defaultdict(int)
for r in rows:
    if r["platform"] == "Android":
        daily[date.fromisoformat(r["period"])] += int(r["value"])
first, last = date(2026,11,16), date(2026,11,29)
print("day, value, lowest of same weekday in 4 weeks before, strictly below?")
d = first
below = []
while d <= last:
    prev = [daily[d - timedelta(weeks=k)] for k in range(1,5)]
    b = daily[d] < min(prev)
    below.append(b)
    print(d, d.strftime("%a"), daily[d], min(prev), b)
    d += timedelta(days=1)
print("days below own-weekday 4-week minimum:", sum(below), "of", len(below))
