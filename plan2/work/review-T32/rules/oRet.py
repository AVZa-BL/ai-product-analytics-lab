from lib import *
for name in ("retention6w","case"):
    try:
        fx = fixture(name)
    except Exception as e:
        print(name, "EXC", e); continue
    locs = [e.location for e in fx.ledger]
    print(name, len(locs), "retention metric entries:", sum('retention' in l and 'D1' in l for l in locs))
    for l in locs:
        if ("retention" in l.split("|")[0] or l.startswith("movement")) and ("D1" in l or 'age="1"' in l or "change_pp" in l) and "all" in l:
            print("  ", l)
    print(fx.closed.metrics)
