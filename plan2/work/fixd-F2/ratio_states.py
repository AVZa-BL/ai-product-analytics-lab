from tests import rules_harness
fx = rules_harness.fixture("ratio")
for g in fx.gates.events:
    print(g.ev, "OPEN" if g.open else "closed", "|", g.state[:100])
print(fx.header.headline)
