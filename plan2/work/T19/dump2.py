import sys
sys.path.insert(0, '.')
from tests.rules_harness import fixture
fx = fixture("case")
from collections import Counter
print(Counter((e.trust, e.file) for e in fx.ledger))
for e in fx.ledger:
    if e.trust == "parsed":
        print(e.id, repr(e.location), '|', e.label, '|', repr(e.text)[:200], '|', e.value, e.unit)
for e in list(fx.ledger)[60:75]:
    print(e.id, repr(e.location), '|', e.label, '|', repr(e.text)[:100], '|', e.value, e.unit, e.trust)
for e in fx.ledger:
    if e.location.startswith(('movement','range','looks')):
        print(e.id, repr(e.location), '|', repr(e.text)[:120], '|', e.value, e.unit)
