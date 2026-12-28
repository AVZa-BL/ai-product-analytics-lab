import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests import rules_harness as h
name = sys.argv[1] if len(sys.argv) > 1 else "case"
fx = h.fixture(name)
for e in fx.ledger:
    print(e.id, "|", e.location, "|", e.text, "|", getattr(e,'value',None), "|", getattr(e,'withheld',None))
