import sys; sys.path.insert(0, '.')
from lib import *
from tests import recipes
names = ["case","noretention","retention6w","partial_failed","campaign_logged","short","tiny","within","lean","installs_up","installs_small","rise","weekcohorts","ratio","daypair","tier","lag1"]
for n in names:
    try:
        fx = fixture(n)
    except Exception as e:
        print(n, "ERR", e); continue
    print("==", n, "actions", fx.gates.actions)
    for g in fx.gates.events:
        print("  ", g.ev, "OPEN" if g.open else "closed", "|", g.state[:90], "| rivals:", [(r.ev, r.cause_kind, r.fit.state) for r in g.rivals])
