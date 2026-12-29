import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.rules_harness import fixture
name = sys.argv[1]
fam = sys.argv[2:] 
fx = fixture(name)
for e in fx.ledger:
    if not fam or any(e.location.startswith(f) for f in fam):
        print(e.id, e.location, "=>", repr(e.text[:100]), e.value, "WITHHELD" if e.withheld else "")
