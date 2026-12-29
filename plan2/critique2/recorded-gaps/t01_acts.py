import sys, json, copy
sys.path.insert(0,'copy')
from tests import rules_harness as h
rows = h.load_rows()
base = [ (k,r) for k,r in rows.items() if r['action']=='product_action' and r['ok']]
print([k for k,_ in base])
k,r = base[0]
print(k, r['kind'], r['section'], r['fixture'])
for kind in ['acts','describes','hypothesis','coincides','accounts']:
    rr = copy.deepcopy(r); rr['kind']=kind
    try:
        pr = h.run(rr)
        print(kind, [f"{p.code} {p.message[:90]}" for p in pr])
    except Exception as e:
        print(kind, 'ERR', type(e).__name__, str(e)[:200])
# the other direction: kind acts with other actions
others = [ (k,r) for k,r in rows.items() if r['action'] in ('provide_data','monitor','rerun_when_complete','investigate') and r['ok'] and r['section']=='recommendations']
for k,r in others[:8]:
    rr = copy.deepcopy(r); rr['kind']='acts'
    try:
        pr = h.run(rr)
        print(k, r['action'], r['kind'],'->acts', [f"{p.code} {p.message[:70]}" for p in pr])
    except Exception as e:
        print(k, 'ERR', type(e).__name__, str(e)[:200])
