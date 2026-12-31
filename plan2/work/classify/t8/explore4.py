import sys
sys.path.insert(0, '.')
from tests.test_verify_binding import *
found = lines("x", [MOVE, split(IOS, "own_change_pct")], section="what_moved", metric=D1, age=1, segment="all", windows="W1")
for f in found: print(f[:120])
