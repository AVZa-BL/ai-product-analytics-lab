import sys, json, collections
from tests.rules_harness import fixture
from tests import recipes
from analyst_iv_diagnose.locations import parse
names = ['case','retention6w','campaign_logged','daypair','ratio','noretention','rise','weekcohorts','lean','tier','partial_failed','short','tiny','within','installs_up','installs_small']
seen = collections.defaultdict(set)   # family -> stat -> fixtures
count = {}
for n in names:
    try:
        fx = fixture(n)
    except Exception as e:
        print("FIXTURE FAIL", n, repr(e)[:200]); continue
    count[n]=len(list(fx.ledger))
    for e in fx.ledger:
        if e.trust != 'computed': continue
        loc = parse(e.location)
        fam = loc.kind if hasattr(loc,'kind') else loc[0]
        keys = dict(loc.keys) if hasattr(loc,'keys') else None
        stat = keys.get('stat') if keys else None
        seen[(fam,stat)].add(n)
print(count)
out = {f"{k[0]}.{k[1]}": sorted(v) for k,v in seen.items()}
json.dump(out, open('../s/ledger_stats.json','w'), indent=1)
print(len(out))
