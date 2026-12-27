import sys
sys.path.insert(0, '.')
from tests.rules_harness import fixture
fx = fixture("case")
print(len(fx.ledger.entries))
from collections import Counter
c = Counter(e.location.split('|')[0] for e in fx.ledger)
print(c)
for e in fx.ledger:
    fam = e.location.split('|')[0]
    if fam in ('window','premise','parameters','check','coverage','gate','looks') or e.id in ('E1','E2','E3'):
        print(e.id, repr(e.location), '|', repr(e.text)[:140], '|', e.value, e.unit, e.withheld, e.trust)
