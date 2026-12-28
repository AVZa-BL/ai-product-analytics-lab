import csv, datetime as dt, random, tempfile
from pathlib import Path
import gen

D = dt.timedelta
TMP = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/numbers/tmp")

def players_world(rnd, lo, hi, cur_first, n=80, special=True, inconsistent=0):
    """Players with first_seen and active days within [lo, hi]. Returns {pid: (first_seen, [days])}."""
    span = (hi - lo).days
    world = {}
    for i in range(n):
        fs = lo + D(days=rnd.randint(-20, span))
        p = rnd.choice([0.15, 0.4, 0.7, 0.95])
        act = [fs + D(days=k) for k in range(0, (hi - fs).days + 1) if k == 0 or rnd.random() < p] if fs >= lo else \
              [lo + D(days=k) for k in range(span + 1) if rnd.random() < p]
        act = [a for a in act if lo <= a <= hi]
        if act:
            world[f"P{i:03d}"] = (fs, act)
    if special:
        world["Pone"] = (cur_first, [cur_first])                          # first seen on the later window's first day, active that day only
        world["Pevery"] = (lo - D(days=3), [lo + D(days=k) for k in range(span + 1)])   # active every day
        world["Pbetween"] = (cur_first - D(days=3), [cur_first, cur_first + D(days=1)])     # first seen between the windows
        world["Plast"] = (hi, [hi])
    for j in range(inconsistent):  # first_seen after a day the player is active
        pid = f"Pbad{j}"
        world[pid] = (hi - D(days=rnd.randint(0, 3)), [lo + D(days=rnd.randint(0, span))])
    return world

def write_players(folder, world):
    rows = []
    for pid, (fs, act) in world.items():
        for a in act:
            rows.append((pid, a.isoformat(), fs.isoformat()))
    rnd = random.Random(1); rnd.shuffle(rows)
    gen.write_csv(Path(folder) / "players.csv", ["player_id", "date", "first_seen"], rows)

def day_pair(rnd, last, **kw):
    folder = Path(tempfile.mkdtemp(prefix="lf-", dir=TMP))
    cur = (last, last); base = (last - D(days=7), last - D(days=7)); before = (last - D(days=14),) * 2
    lo = before[0] - D(days=rnd.choice([0, 0, 2])); hi = last
    world = players_world(rnd, lo, hi, last, **kw)
    write_players(folder, world)
    # breakdown: 60 days, platform split, (total) row = the number of active players
    perday = {}
    for pid, (fs, act) in world.items():
        for a in act:
            perday.setdefault(a, {}).setdefault(("iOS", "Android")[hash(pid) % 2 if False else sum(map(ord, pid)) % 2], 0)
            perday[a][("iOS", "Android")[sum(map(ord, pid)) % 2]] += 1
    rows = []
    for i in range(60):
        day = last - D(days=59 - i)
        c = perday.get(day, {})
        tot = 0
        for p in ("iOS", "Android"):
            v = c.get(p, rnd.randint(50, 90)) if day >= lo else rnd.randint(50, 90)
            tot += v
            rows.append((day.isoformat(), p, v))
        if day >= lo and day in perday:
            tot = sum(c.values())
        rows.append((day.isoformat(), "(total)", tot))
    gen.write_csv(folder / "breakdown.csv", ["period", "platform", "value"], rows)
    (folder / "header.md").write_text(gen.header_text(cur, base, agg=rnd.choice(["sum", "mean"]), basis="day_vs_week_earlier", extra=""))
    return folder, cur, base, world

def week_pair(rnd, cur_monday, **kw):
    folder = Path(tempfile.mkdtemp(prefix="lw-", dir=TMP))
    cur = (cur_monday, cur_monday + D(days=6)); base = (cur[0] - D(days=7), cur[1] - D(days=7)); before = (base[0] - D(days=7), base[1] - D(days=7))
    world = players_world(rnd, before[0], cur[1], cur[0], **kw)
    write_players(folder, world)
    rows = []
    for k, wk in enumerate((before, base, cur)):
        label = "%04d-W%02d" % wk[0].isocalendar()[:2]
        members = set()
        for pid, (fs, act) in world.items():
            if any(wk[0] <= a <= wk[1] for a in act): members.add(pid)
        for p in (0, 1):
            rows.append((label, ("iOS", "Android")[p], sum(1 for m in members if sum(map(ord, m)) % 2 == p)))
        rows.append((label, "(total)", len(members)))
    gen.write_csv(folder / "breakdown.csv", ["period", "platform", "value"], rows)
    (folder / "header.md").write_text(gen.header_text(cur, base, agg="as_given", basis="week_over_week"))
    return folder, cur, base, world
