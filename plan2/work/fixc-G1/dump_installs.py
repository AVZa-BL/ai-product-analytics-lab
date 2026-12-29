import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules")
from probe import *
name = sys.argv[1]
fx = fixture(name)
for e in fx.ledger:
    if e.location.startswith(("installs|", "window|")):
        print(e.id, e.location, "|", e.text, "|", e.value, "|", e.label, "|", e.withheld)
