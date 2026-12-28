from lib import *
for n in ["partial_failed","tier","noretention","daypair"]:
    fx=h.fixture(n)
    print(n, "actions", fx.gates.actions, "range", fx.gates.range.position, fx.gates.range.n, fx.gates.range.p_min)
    print("  checks", [(c.name,c.state,c.action,c.withholds) for c in fx.gates.checks if c.state!="passed"])
    print("  segments", fx.closed.segments[:6], "premise", fx.gates.premise_state, "ages", fx.closed.ages)
    print("  withheld", [e.location for e in fx.ledger if e.withheld][:8])
