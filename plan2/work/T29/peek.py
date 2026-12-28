import sys
sys.path.insert(0,'.')
from tests import rules_harness as h
for name in ('case','noretention'):
    fx = h.fixture(name)
    print('==', name)
    for e in fx.ledger:
        if e.location.startswith('gate|') and '"ev5"' in e.location or e.location.startswith(('parameters|name="L"','parameters|name="share','parameters|name="dur','parameters|name="within','coverage')):
            print(e.id, e.location, '=>', e.text)
    for g in fx.gates.events:
        if g.ev=='ev5':
            print(g.line); print(g.unread); print(g.rivals); print(g.conditions)
