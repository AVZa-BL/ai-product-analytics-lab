import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules")
from probe import *
fx = fixture("multi")
for e in fx.ledger:
    if "age=\"7\"" in e.location and ("movement" in e.location or "definition" in e.location or "cohort_size" in e.location):
        print(e.id, e.location, "|", e.text[:200], "|", getattr(e,'label',None))
print(fx.closed.metrics if hasattr(fx.closed,'metrics') else dir(fx.closed))
