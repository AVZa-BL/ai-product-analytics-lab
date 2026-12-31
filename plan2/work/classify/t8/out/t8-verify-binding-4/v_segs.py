import sys; sys.path.insert(0, ".")
from collections import defaultdict
from tests import recipes
from tests.rules_harness import fixture
from analyst_iv_diagnose.locations import family_of, parse
names = ["case"] + list(recipes.DATA)
print(names)
for name in names:
    try:
        fx = fixture(name)
    except Exception as exc:
        print(name, "ERR", type(exc).__name__, exc); continue
    rel = defaultdict(set); con = defaultdict(set); desc = {}
    for e in fx.ledger:
        f = family_of(e.location)
        if f in ("relation", "contrast"):
            k = parse(e.location).keys
            if f == "relation": rel[k["ev"]].add(k["seg"])
            else: con[(k["ev"], k["age"])].add(k["seg"])
        if f == "event":
            k = parse(e.location).keys
            if k["stat"] == "description": desc[k["ev"]] = len(e.text.split(" | "))
    print(name, "max relation segs/ev", max((len(v) for v in rel.values()), default=0),
          "max contrast segs/(ev,age)", max((len(v) for v in con.values()), default=0),
          "events", len(desc), "min description fields", min(desc.values(), default=None))
