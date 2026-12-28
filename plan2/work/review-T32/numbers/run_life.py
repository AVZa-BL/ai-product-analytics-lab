import random, sys, datetime as dt, collections
import gen_life, life, harness, ref

N = int(sys.argv[1]); seed0 = int(sys.argv[2])
stats = collections.Counter(); bad = 0; tot = 0
lasts = [dt.date(2026, 11, 29), dt.date(2028, 3, 7), dt.date(2028, 2, 29), dt.date(2028, 3, 1), dt.date(2026, 12, 31), dt.date(2027, 1, 3)]
for s in range(seed0, seed0 + N):
    rnd = random.Random(s)
    kind = "week" if s % 3 == 0 else "day"
    inc = 0 if s % 5 else 2
    if kind == "day":
        folder, cur, base, world = gen_life.day_pair(rnd, rnd.choice(lasts), n=rnd.choice([0, 1, 5, 30, 120]), inconsistent=inc)
        prep = harness.run(folder, roles=("header", "breakdown", "players"), current=cur[0].isoformat(), base=base[0].isoformat())
    else:
        mon = dt.date(2026, 11, 23) + dt.timedelta(days=7 * rnd.choice([0, 1, 5, -3, 60]))
        folder, cur, base, world = gen_life.week_pair(rnd, mon, n=rnd.choice([1, 5, 30, 120]), inconsistent=inc)
        prep = harness.run(folder, roles=("header", "breakdown", "players"))
    stats[kind] += 1
    if prep.questions:
        stats["questions"] += 1
        print("Q", s, kind, prep.questions[:1]); continue
    ties = [c for c in prep.computed.checks if c.name == "players_tie_out"][0]
    stats["tie:" + ties.state] += 1
    out, n, r = life.compare_life(folder, prep, cur, base)
    tot += n
    stats["identities:" + ("yes" if r["W1"]["identities"] and r["W0"]["identities"] else "no")] += 1
    if r["W1"]["quick_ratio"] is None: stats["churn0"] += 1
    if out:
        bad += 1
        print("SCENARIO", s, kind, folder, ties.state)
        for x in out[:8]: print("   ", x)
print(f"scenarios {N}, comparisons {tot}, with diffs {bad}")
print(dict(stats))
