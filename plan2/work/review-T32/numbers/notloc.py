import datetime as dt, tempfile
from pathlib import Path
import gen, cmp, harness
from analyst_iv_diagnose import tables
D = dt.timedelta
folder = Path(tempfile.mkdtemp(prefix="nl-", dir=gen_dir if (gen_dir := "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/numbers/tmp") else None))
last = dt.date(2026, 11, 29); hist = 84
cur = (last - D(days=6), last); base = (cur[0] - D(days=7), cur[0] - D(days=1))
rows = []
for i in range(hist):
    day = last - D(days=hist - 1 - i)
    for p, lvl in (("iOS", 2000), ("Android", 1000)):
        rows.append((day.isoformat(), p, int(lvl - 0.04 * lvl / 1000 * i * i)))
gen.write_csv(folder / "breakdown.csv", ["period", "platform", "value"], rows)
(folder / "header.md").write_text(gen.header_text(cur, base, agg="mean"))
gen.write_csv(folder / "changelog.csv", ["start", "end", "kind", "scope", "rollout_share", "text"],
              [("2026-11-18", "", "release", "platform=iOS", "", "A: x"), ("2026-11-10", "", "campaign", "all", "", "B: y")])
r, prep, diffs, n = cmp.compare(folder)
print(r["pos"], r["onsets"], "diffs", diffs, "n", n)
print("\n".join(tables.events_table(prep.ledger)[:5]))
print("\n".join(tables.gate_line(prep.gates, "ev1", final=False)[:6]))
