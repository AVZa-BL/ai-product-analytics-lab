import sys
sys.path.insert(0,'.')
from lib import *
from analyst_iv_diagnose.tables import named_cause_row
for name in ["case","within","short","tiny","partial_failed","noretention","retention6w","campaign_logged"]:
    fx = fixture(name)
    print("==", name, "range:", fx.gates.range.position, fx.gates.range.n, "premise_state", fx.gates.premise_state)
    for l in named_cause_row(fx.ledger, fx.gates): print("  ", l[:400])
    ents=[e for e in fx.ledger if e.location.startswith('premise|stat="cause')]
    print("  ", [(e.id,e.text) for e in ents])
