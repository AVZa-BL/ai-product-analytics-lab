import sys, os
sys.path.insert(0, os.getcwd())
from tests.test_verify_binding import *
from tests import test_verify_binding as t
out = []
cites_sets = {
  "def": [NEW_FROM_DEFINITION],
  "def+move": [NEW_FROM_DEFINITION, MOVE],
  "ratio age": [split(IOS, "rate_change_pp", metric=D1, age="1")],
  "plain": [MOVE],
}
for name, cites in cites_sets.items():
    for age in (None, 1, 2):
        for metric in (D1, M, None):
            out.append((name, age, metric, tuple(lines("x", cites, metric=metric, segment="all", age=age, section="where"))))
import hashlib
print(len(out), hashlib.sha256(repr(out).encode()).hexdigest()[:16])
print(sum(1 for o in out if any("age differs" in l for l in o[3])), "cases with an age-differs line")
