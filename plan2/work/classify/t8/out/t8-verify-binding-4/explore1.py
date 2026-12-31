import sys; sys.path.insert(0, ".")
from tests.rules_harness import fixture
for name in ("case", "retention6w"):
    fx = fixture(name)
    print(name, len(list(fx.ledger)))
    for e in fx.ledger:
        loc = e.location
        if loc.startswith(("contrast", "candidates", "installs|")) or (loc.startswith("relation") and 'ev="ev5"' in loc):
            print("  ", e.id, loc.replace('"',''), "|", e.text[:30], e.withheld)
