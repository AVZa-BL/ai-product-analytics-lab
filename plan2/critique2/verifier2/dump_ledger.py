import sys
from tests import rules_harness as h
for name in sys.argv[1:]:
    fx = h.fixture(name)
    print("=== fixture", name, len(list(fx.ledger)))
    for e in fx.ledger:
        print(e.id, "|", e.location, "|", e.text[:110].replace("\n"," "), "|", e.value)
