from lib import *
for n in ("ratio","retention6w","weekcohorts"):
    fx = fixture(n)
    print(n, fx.closed.metrics, len(fx.ledger))
    for e in fx.ledger:
        l = e.location
        if ("retention" in l.split("|")[0] or l.startswith(("looks","movement"))) and ('D1"' in l or l.startswith("looks")) :
            print("   ", l, "=>", e.text[:80])
    break
