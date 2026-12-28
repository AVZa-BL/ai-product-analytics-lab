import random, sys, tempfile, datetime as dt, collections
from pathlib import Path
import gen_dec as gen, cmp, ref, harness

N = int(sys.argv[1]); seed0 = int(sys.argv[2])
stats = collections.Counter(); bad = 0; tot = 0
for s in range(seed0, seed0 + N):
    rnd = random.Random(s)
    folder = Path(tempfile.mkdtemp(prefix=f"sc{s}-", dir="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/numbers/tmp"))
    dims = rnd.choice([["platform"], ["platform", "country"], ["platform", "country"], ["country", "platform", "tier"]])
    last = dt.date(2028, 3, 5) + dt.timedelta(days=rnd.choice([0, 1, 2, 3, -3, -5, 20, 200]))
    cur, base, first = gen.make_breakdown(folder, rnd, last=last, dims=dims, tie=(s % 7 == 3), drop=None)
    (folder / "changelog.csv").write_text("start,end,kind,scope,rollout_share,text\n" + f"{base[0]},,release,all,,Dummy: x\n")
    r0 = harness.ref_all(folder)
    gen.make_events(folder, rnd, cur=cur, base=base, onsets=list(r0["onsets"].values()), dims=dims)
    r, prep, diffs, n = cmp.compare(folder)
    tot += n
    stats["pos:" + str(r.get("pos"))] += 1
    for seg, on in r["onsets"].items():
        stats["onset:" + ("date" if isinstance(on, dt.date) else on)] += 1
    for ev, rel in r["rels"].items():
        stats["in_window:" + rel["in_window"]] += 1
        stats["moved:" + rel["scope_moved"]] += 1
        stats["share_withheld" if rel["scope_share"] is None else "share_shown"] += 1
        if "lag_start" in rel:
            stats["lag0" if rel["lag_start"] == 0 else "lagneg" if rel["lag_start"] < 0 else "lagpos"] += 1
            if rel["lag_start"] in (14, 15) or rel["lag_end"] in (14, 15): stats["lag_edge_14_15"] += 1
    if diffs:
        bad += 1
        print("SCENARIO", s, folder, "pos", r.get("pos"), "dims", dims)
        for x in diffs[:8]: print("   ", x)
print(f"scenarios {N}, comparisons {tot}, scenarios with diffs {bad}")
print(dict(stats))
