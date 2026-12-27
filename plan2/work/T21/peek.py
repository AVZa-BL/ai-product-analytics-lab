import sys
from tests.rules_harness import fixture
fx = fixture(sys.argv[1] if len(sys.argv) > 1 else "case")
fams = sys.argv[2:] 
for e in fx.ledger:
    if not fams or e.location.split("|")[0] in fams:
        print(e.id, e.location, "=>", repr(e.text)[:150], e.trust if hasattr(e,'trust') else '')
