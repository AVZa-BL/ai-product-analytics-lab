import random, sys, tempfile, datetime as dt, collections
from pathlib import Path
import gen, cmp, ref, harness
stats = collections.Counter(); bad = 0; tot = 0
for hist in (28, 35, 41, 42, 43, 48, 49, 56):
    for s in range(12):
        rnd = random.Random(hist * 100 + s)
        folder = Path(tempfile.mkdtemp(prefix=f"h{hist}-", dir="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/numbers/tmp"))
        dims = rnd.choice([["platform"], ["platform", "country"]])
        last = dt.date(2026, 11, 29)
        try:
            cur, base, first = gen.make_breakdown(folder, rnd, last=last, dims=dims, hist=hist, drop=None)
        except Exception as e:
            print("gen", hist, e); continue
        (folder / "changelog.csv").write_text("start,end,kind,scope,rollout_share,text\n" + f"{base[0]},,release,all,,Dummy: x\n")
        r0 = harness.ref_all(folder)
        gen.make_events(folder, rnd, cur=cur, base=base, onsets=list(r0["onsets"].values()), dims=dims)
        try:
            r, prep, diffs, n = cmp.compare(folder)
        except Exception as e:
            stats[f"crash:{hist}:{type(e).__name__}"] += 1
            if stats[f"crash:{hist}:{type(e).__name__}"] == 1: print("CRASH", hist, type(e).__name__, str(e)[:200])
            continue
        tot += n
        stats[f"h{hist}:pos={r.get('pos')}"] += 1
        if diffs:
            bad += 1; print("SCENARIO", hist, s, diffs[:4])
print("comparisons", tot, "diff scenarios", bad); print(dict(stats))
