import random, sys, tempfile, datetime as dt
from pathlib import Path
import gen, cmp, ref

N = int(sys.argv[1]); seed0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
tot = 0; bad = 0; withrel = 0; nonbeyond = 0
for s in range(seed0, seed0 + N):
    rnd = random.Random(s)
    folder = Path(tempfile.mkdtemp(prefix=f"sc{s}-", dir="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/numbers/tmp"))
    dims = rnd.choice([["platform"], ["platform", "country"], ["platform", "country"], ["country", "platform", "tier"]])
    last = dt.date(2028, 3, 5) + dt.timedelta(days=rnd.choice([0, 1, 2, 3, -3, -5, 20, 200]))
    cur, base, first = gen.make_breakdown(folder, rnd, last=last, dims=dims, tie=(s % 7 == 3), drop=None)
    # onsets from the reference on this breakdown (with a dummy log), to anchor events
    (folder / "changelog.csv").write_text("start,end,kind,scope,rollout_share,text\n" + f"{base[0]},,release,all,,Dummy: x\n")
    import harness
    r0 = harness.ref_all(folder)
    gen.make_events(folder, rnd, cur=cur, base=base, onsets=list(r0["onsets"].values()), dims=dims)
    r, prep, diffs, n = cmp.compare(folder)
    tot += n
    if r["rels"]: withrel += 1
    if r.get("pos") != "beyond_all": nonbeyond += 1
    if diffs:
        bad += 1
        print("SCENARIO", s, folder, "pos", r.get("pos"), "dims", dims)
        for x in diffs[:8]: print("   ", x)
print(f"scenarios {N}, with relations {withrel}, not beyond_all {nonbeyond}, comparisons {tot}, scenarios with diffs {bad}")
