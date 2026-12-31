import sys; sys.path.insert(0, ".")
from collections import defaultdict
from tests import recipes
from tests.rules_harness import fixture
from analyst_iv_diagnose.locations import family_of, parse
for name in ("case", *recipes.DATA):
    try:
        fx = fixture(name)
    except Exception as exc:
        print(name, "ERR", type(exc).__name__, str(exc)[:80]); continue
    rel = defaultdict(set); con = defaultdict(set); kinds=set()
    for e in fx.ledger:
        f = family_of(e.location)
        if f not in ('relation','contrast','event'): continue
        k = parse(e.location).keys
        if f == "relation": rel[k["ev"]].add(k["seg"])
        if f == "contrast": con[(k["ev"], k["age"])].add(k["seg"])
        if f == "event" and k["stat"] == "description":
            parts = e.text.split(" | "); kinds.add((len(parts), parts[2]))
    print(name, "max relation segs/ev:", max((len(v) for v in rel.values()), default=0),
          "max contrast segs/(ev,age):", max((len(v) for v in con.values()), default=0), "events", len(kinds), sorted(kinds)[:3])
