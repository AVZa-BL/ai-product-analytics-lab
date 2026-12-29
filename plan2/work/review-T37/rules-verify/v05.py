import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
fx = fixture("case")
val = {e.location: e for e in fx.ledger}
for e in fx.ledger:
    if e.location.startswith("retention") and ("newcombe" in e.location or "interval_level" in e.location or "definition" in e.location):
        print(e.id, e.location[-90:], "|", e.text[:60], "| value", e.value)
