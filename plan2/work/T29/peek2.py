import sys
sys.path.insert(0,'.')
from tests import rules_harness as h
fx = h.fixture('case')
for e in fx.ledger:
    if ('ev="ev5"' in e.location) or e.location.startswith('premise'):
        print(e.id, e.location, '=>', repr(e.text), e.value, e.unit)
print(fx.closed.events, fx.closed.offered_events, fx.closed.actions)
print(fx.gates.actions)
for g in fx.gates.events: print(g.ev, g.name, '|', g.scope, '|', g.kind)
