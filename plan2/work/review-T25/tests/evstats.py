import sys, collections
sys.path.insert(0, ".")
from tests.rules_harness import fixture
from analyst_iv_diagnose.locations import family_of, parse
f = fixture("case")
fams = collections.Counter(family_of(e.location) for e in f.ledger)
print(fams)
print([e.location for e in f.ledger if "ev" in e.location][:6])
