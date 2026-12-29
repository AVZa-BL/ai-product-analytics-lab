import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules")
from probe import *
for name in sys.argv[1:]:
    fx = fixture(name)
    print("==", name)
    for e in fx.ledger:
        f = family_of(e.location) if False else None
        if e.location.startswith("retention|") and any(s in e.location for s in ('newcombe', 'interval_level', 'cell_state')):
            print(e.id, e.location.split("|", 2)[2], "->", repr(e.text), e.value, e.withheld)
        if e.location.startswith("looks|"):
            print(e.id, e.location, e.text)
