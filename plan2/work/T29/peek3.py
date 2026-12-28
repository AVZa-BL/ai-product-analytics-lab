import sys, collections
sys.path.insert(0,'.')
from tests import rules_harness as h
from analyst_iv_diagnose.locations import family_of
for name in ('case','retention6w','campaign_logged','installs_up'):
    try:
        fx = h.fixture(name)
    except Exception as e:
        print(name, 'ERR', type(e).__name__, str(e)[:150]); continue
    c = collections.Counter(family_of(e.location) for e in fx.ledger)
    print(name, dict(c))
    print('  ', [(g.ev, g.state[:40]) for g in fx.gates.events])
