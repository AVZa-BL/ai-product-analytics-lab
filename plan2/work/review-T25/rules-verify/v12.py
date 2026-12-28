from vlib import *
fx=h.fixture("ratio")
locs=[e.location for e in fx.ledger.entries]
print([l for l in locs if l.startswith(("looks",))])
print([l for l in locs if l.startswith("range")][:12])
print([l for l in locs if "age=" in l or "[D1]" in l][:20])
print(fx.ledger.entries[0].location)
