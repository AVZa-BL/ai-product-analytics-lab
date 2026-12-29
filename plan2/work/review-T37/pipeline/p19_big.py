import sys, time, random
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
exec(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline/p05_tables.py").read().split("B = files")[0])
from datetime import date, timedelta
random.seed(5)
def table(nseg, ages, days=42, start=date(2026,10,19)):
    out = [["cohort_start","cohort_end","age","age_unit","cohort_size","retained","platform"]]
    for d in range(days):
        c = start + timedelta(days=d)
        for a in ages:
            tot_n = tot_r = 0
            for s in range(nseg):
                n = random.randint(20, 60); r = int(n * (0.5 / (a ** 0.3)) + random.randint(-3, 3)); r = max(0, min(n, r))
                out.append([c.isoformat(), c.isoformat(), str(a), "day", str(n), str(r), f"P{s:03d}"]); tot_n += n; tot_r += r
            out.append([c.isoformat(), c.isoformat(), str(a), "day", str(tot_n), str(tot_r), "all"])
    return out
def hdr(ages):
    t = (CASE / "header.md").read_text()
    q = tmp()/"header.md"; q.write_text(t.replace("retention.ages: 1", "retention.ages: "+", ".join(map(str, ages)))); return q



C = files("C")
import collections
from analyst_iv_diagnose import diagnose as D
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.locations import family_of, parse
D.LEDGER_CHARACTERS = 10**9
ages=[1]
f = {**C, "header": hdr(ages), "retention": write_rows(table(40, ages))}
r = prepare(DiagnoseRequest(paths=f, current=None, base=None, no_model=True, max_repairs=2))
fam = collections.Counter(); segs = collections.defaultdict(set); chars = collections.Counter()
lines = r.ledger.render().split("\n")
for e, line in zip(r.ledger, lines):
    if e.location.startswith("paragraph") or "|" not in e.location:
        fam["text"]+=1; chars["text"]+=len(line); continue
    fm = family_of(e.location); fam[fm]+=1; chars[fm]+=len(line)
    k = parse(e.location).keys
    if "seg" in k: segs[fm].add(k["seg"])
print({k:(fam[k], chars[k], len(segs[k])) for k in fam})
