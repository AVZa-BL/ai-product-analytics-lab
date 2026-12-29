import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
exec(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline/p05_tables.py").read().split("B = files")[0])
from datetime import date, timedelta
C = files("C"); B = files("B")
rs = rows(CASE / "retention6w.csv")
head, body = rs[0], rs[1:]
# aggregate to 7-day cohorts, weeks start on Mondays 2026-10-19 ...; age 1 day -> use age_unit week with age 1? 
def weekly(body, age_unit, age_map=lambda a: a, drop_last_weeks=0):
    agg = {}
    for r in body:
        d = date.fromisoformat(r[0])
        ws = d - timedelta(days=(d - date(2026,10,19)).days % 7)
        key = (ws, r[2], r[6])
        a = agg.setdefault(key, [0,0, r[3]])
        a[0] += int(r[4]); a[1] += int(r[5]) if r[5] else 0
    out = []
    for (ws, age, seg), (n, k, unit) in sorted(agg.items()):
        out.append([ws.isoformat(), (ws+timedelta(days=6)).isoformat(), str(age_map(int(age))), age_unit, str(n), str(k), seg])
    return out
w = weekly(body, "week", age_map=lambda a: a)   # D1 relabelled as week 1 (cohort = week)
f = {**C, "retention": write_rows([head, *w])}
res = info("7-day cohorts (age 1 week), set C", run(f), ("## Retention", "## Installs"))
code, err, out, md, js, o = res
print("   gates:", [l for l in md.splitlines() if "gate.state" in l][:8])
print("   What moved:", section(md, "## What moved"))
print("   Data checks:", [l[:200] for l in section(md,"## Data checks")])
for l in section(md,"## Where")[-12:]: print("   W>", l[:240])
print("   range:", [l[:200] for l in section(md, "## Outside the usual range?") if "retention" in l])
# 2-week only
w2 = [r for r in w if r[0] >= "2026-11-16"]
f2 = {**B, "retention": write_rows([head, *w2])}
res = info("7-day cohorts, two weeks only, set B", run(f2), ("## Retention", "## Installs"))
