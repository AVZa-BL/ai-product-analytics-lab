from vfx import *
from tests import recipes
names = list(recipes.DATA) + list(recipes.LEDGER)
print(names)
for n in names:
    try:
        fx = H.fixture(n)
    except Exception as e:
        print(n, "ERR", type(e).__name__, str(e)[:60]); continue
    rel_n = sum(1 for e in fx.ledger if e.location.startswith("relation|"))
    print(n, fx.gates.range.position, fx.gates.range.n, "relation entries", rel_n)
