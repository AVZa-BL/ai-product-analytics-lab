import sys
from collections import Counter
from tests.rules_harness import fixture
from analyst_iv_diagnose.locations import family_of, parse
fx = fixture("case")
fam = Counter(family_of(e.location) for e in fx.ledger)
print(fam)
for e in fx.ledger:
    f = family_of(e.location)
    if f in sys.argv[1:] or (f is None and 'parsed' in sys.argv[1:]):
        print(e.id, e.withheld, repr(e.text)[:90], e.value, e.unit, e.location)
print(fx.closed)
print(fx.gates.events, fx.gates.actions)
