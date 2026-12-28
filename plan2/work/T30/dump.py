import sys
from tests.rules_harness import fixture
from analyst_iv_diagnose.locations import family_of, parse
name = sys.argv[1]
fams = set(sys.argv[2].split(","))
fx = fixture(name)
for e in fx.ledger:
    fam = family_of(e.location)
    if fam in fams:
        print(e.id, e.location, "=>", repr(e.text), e.value, "W" if e.withheld else "")
print("closed events:", fx.closed.events)
print("segments:", fx.closed.segments)
