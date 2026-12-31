import sys
sys.path.insert(0, '.')
from tests.test_verify_binding import *
stats = ("base", "current", "change", "own_change_pct", "contribution_pp", "rank")
cites = [split(seg, stat) for seg in (IOS, ANDROID) for stat in stats]
found = lines("x", cites, section="what_moved", segment="all", windows="W0")
print(len(found))
for f in found[:4] + found[17:]:
    print("   ", f[:110])
print({f.split(" ")[0] for f in found})
