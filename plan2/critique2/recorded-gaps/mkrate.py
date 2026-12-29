"""Build a daily ratio table (conversion) from the case breakdown, plus header and the case change log."""
import csv, io, sys, random
from pathlib import Path
sys.path.insert(0,'copy')
from tests.case_data import file_set
OUT = Path(__file__).parent/"rate_case"
OUT.mkdir(exist_ok=True)
fs = file_set("A")
rows = list(csv.DictReader(open(fs["breakdown"])))
rng = random.Random(5)
def numer(r, day, platform):
    base = 0.30
    if platform in ("iOS",) and day >= "2026-11-23":
        base = 0.20   # iOS conversion collapses in the current week
    return round(int(r)*base + rng.uniform(-3,3))
out = io.StringIO()
w = csv.writer(out, lineterminator="\n")
w.writerow(["period","platform","country","numerator","denominator"])
tot = {}
for r in rows:
    d, p, c, v = r["period"], r["platform"], r["country"], r["value"]
    if p == "(total)":
        continue
    n = numer(v, d, p)
    w.writerow([d,p,c,n,v])
    t = tot.setdefault(d,[0,0]); t[0]+=n; t[1]+=int(v)
for d,(n,m) in tot.items():
    w.writerow([d,"(total)","(total)",n,m])
(OUT/"breakdown.csv").write_text(out.getvalue())
(OUT/"header.md").write_text(
 "metric: Signup conversion\n"
 "definition: players who sign up, over players who open the app, per day\n"
 "current: 2026-11-23..2026-11-29\nbase: 2026-11-16..2026-11-22\nbasis: week_over_week\n"
 "as_of: 2026-12-01\ntime_zone: UTC\n")
import shutil
shutil.copy(fs["changelog"], OUT/"changelog.csv")
shutil.copy(fs["brief"], OUT/"brief.md")
print("ok")
