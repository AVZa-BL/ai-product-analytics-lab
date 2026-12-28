import sys
sys.path.insert(0, '.')
from tests.test_log_pipeline import case
from analyst_iv_diagnose.locations import family_of, parse
p = case()
print(len(p.ledger))
for e in p.ledger:
    f = family_of(e.location)
    if f in ('relation','candidates','coverage','event','range') :
        k = parse(e.location).keys
        if f=='range' and k.get('seg')=='all' and False: continue
        print(e.id, e.location.replace('|metric="Daily active players"',''), '=>', e.text[:100], 'W' if e.withheld else '')
print([ (b.code,b.where) for b in p.gates.blockers])
print(p.gates.events)
