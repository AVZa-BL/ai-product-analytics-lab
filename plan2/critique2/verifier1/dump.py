import sys
sys.path.insert(0, 'copy/src'); sys.path.insert(0, 'copy')
from tests import rules_harness as h
name = sys.argv[1]
fx = h.fixture(name)
for e in fx.ledger:
    print(e.id, '|', e.location, '|', repr(e.text)[:100], '|', e.value, e.unit, 'W' if e.withheld else '', e.trust)
