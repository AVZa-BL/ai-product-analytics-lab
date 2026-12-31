import sys
sys.path.insert(0, '.')
from tests.test_verify_binding import ledger, fixture
L = ledger("rich")
for e in L:
    if e.location.startswith("para") or e.location.startswith("header") or e.location.startswith("brief"):
        print(e.id, e.location, repr(e.text)[:100])
print(len(list(L)))
c = fixture("case")
print(c.closed.segments)
print(c.closed.events)
print([e.location for e in L][:8])
