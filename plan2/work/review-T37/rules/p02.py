from probe import *
fx = fixture("multi")
from analyst_iv_diagnose.locations import family_of, parse
seen=set()
for e in fx.ledger:
    f = family_of(e.location)
    if f in ("retention","movement","split","contrast","range"):
        k = parse(e.location).keys
        seen.add((f, k.get("metric"), k.get("age")))
print(sorted(seen, key=str))
print(fx.closed.ages)
