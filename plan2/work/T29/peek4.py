import sys
sys.path.insert(0,'.')
from tests import rules_harness as h
fx = h.fixture('campaign_logged')
for g in fx.gates.events:
    if g.ev in ('ev5','ev7'):
        print(g.ev, g.name, '|', g.scope, '|', g.state, '| unread', g.unread)
        print('   rivals', [(r.ev, r.cause_kind, r.predicts, r.fit.state, r.sources) for r in g.rivals])
for e in fx.ledger:
    if 'ev="ev7"' in e.location and not e.location.startswith('relation') or (e.location.startswith('relation') and 'ev="ev7"' in e.location and 'overlaps' in e.location):
        print(e.id, e.location, '=>', e.text)
    if 'ev="ev5"' in e.location and 'overlaps' in e.location: print(e.id, e.location, '=>', e.text)
fx = h.fixture('case')
for e in fx.ledger:
    if 'ev="ev2"' in e.location and (e.location.startswith(('gate','event')) or 'overlaps' in e.location or 'lag_start' in e.location): print(e.id, e.location, '=>', e.text)
