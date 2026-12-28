import datetime as dt, tempfile
from pathlib import Path
import gen, harness, ref
D = dt.timedelta
folder = Path(tempfile.mkdtemp(prefix="sm-", dir="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/numbers/tmp"))
last = dt.date(2026, 11, 29); hist = 84
cur = (last - D(days=6), last); base = (cur[0] - D(days=7), cur[0] - D(days=1))
rows = []
for i in range(hist):
    day = last - D(days=hist - 1 - i)
    for p, lvl in (("a", 1000), ("a;b", 1000), ("c", 800)):
        for c in ("US", "ROW"):
            v = lvl if day < cur[0] or p != "a;b" else lvl * 0.5
            rows.append((day.isoformat(), p, c, int(v)))
gen.write_csv(folder / "breakdown.csv", ["period", "platform", "country", "value"], rows)
(folder / "header.md").write_text(gen.header_text(cur, base, agg="mean"))
gen.write_csv(folder / "changelog.csv", ["start", "end", "kind", "scope", "rollout_share", "text"],
              [("2026-11-18", "", "release", "platform=a", "", "A: x"), ("2026-11-18", "", "release", "country=US", "", "B: y")])
try:
    prep = harness.run(folder)
    print("questions", prep.questions)
    for ev in ("ev1", "ev2"):
        print(ev, {st: harness.get(prep, "relation", ev=ev, stat=st) for st in ("scope_share", "scope_share_base", "scope_moved")})
except Exception as e:
    print(type(e).__name__, str(e)[:300])
import cmp
r, prep, diffs, n = cmp.compare(folder)
print("ref onsets", {k: str(v) for k, v in r["onsets"].items()})
for ev, rel in r["rels"].items():
    print("ref", ev, rel["scope_moved"], rel["scope_share"] and float(rel["scope_share"]), float(rel["scope_share_base"]))
print("diffs", diffs[:6])
