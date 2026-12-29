import sys, json, copy
sys.path.insert(0,'.')
from lib import *
rows = json.load(open('copy/tests/data/rules/retention_words.json'))
fx = fixture("case")
def probe(label, text, base=17):
    r = copy.deepcopy(rows[base]); r['text']=text
    ps = run_row(fx, r)
    print(f"{'ACCEPT' if not ps else 'refuse'} {label:38} {text[:120]!r}" + ('' if not ps else '  <- '+'; '.join(p.code+' '+p.message[:80] for p in ps[:2])))
    return ps
base = "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22"
probe("control", base + ".")
for w in ["Survival at D1 fell: %s.", "Players left sooner: %s.", "Individual players returned less: %s.", "Hazard rose: %s.", "Players quit on day one: %s.", "Lifetime shortened: %s.", "Players were lost for good: %s.", "They churn faster: %s.", "The loss is final: %s.", "The drop is settled: %s.", "Retention is locked in: %s.", "Players abandoned the game: %s.", "Players are gone for good: %s.", "Churn rose: %s.", "Players churned after D1: %s."]:
    probe(w.split(':')[0][:36], w % base)
# the same words beside a lifecycle entry (refused by design)
print("--- Q5 example with the cites it needs")
def probe2(label, text, cites):
    r = copy.deepcopy(rows[17]); r['text']=text; r['cites']=cites
    ps = run_row(fx, r)
    print(f"{'ACCEPT' if not ps else 'refuse'} {label:30} {text[:110]!r}" + ('' if not ps else '  <- '+'; '.join(p.code+' '+p.message[:100] for p in ps[:3])))
M = f'movement|metric="D1 retention of installs"|win="W1"|seg="all"|age="1"|stat="change_pp"'
DEF = rows[17]['cites'][3]
probe2("Q5 example verbatim", "Survival at D1 fell in the current week.", [M, DEF])
probe2("Q5 example with figure", "Survival at D1 fell by 2.08 pp in the current week.", [M, DEF])
probe2("lifetime + figure", "Lifetime fell by 2.08 pp at D1 in the current week.", [M, DEF])
probe2("individual players + figure", "Individual players at D1 fell by 2.08 pp in the current week.", [M, DEF])
probe2("final + figure", "The fall of 2.08 pp in D1 retention of installs is final.", [M, DEF])
probe2("churned + figure", "D1 churn rose by 2.08 pp.", [M, DEF])
probe2("players left + figure", "Players left: D1 retention of installs fell by 2.08 pp.", [M, DEF])
# lifecycle sentence with a lifecycle entry (refused by contract/code)
L = [e.location for e in fx.ledger if e.location.startswith('lifecycle')][:3]
print(L)
