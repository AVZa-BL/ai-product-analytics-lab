import sys
sys.path.insert(0, '.')
from tests.test_verify_binding import ledger, fixture
L = ledger("rich")
for e in L:
    if e.location.startswith("para") or e.location.startswith("line") or e.location.startswith("event"):
        print(e.id, e.location, repr(e.text)[:140])
