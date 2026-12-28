import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.test_end_to_end import case_run
r = case_run(True)
for e in r.ledger:
    print(e.id, e.location, '=>', e.text[:100].replace('\n',' '), '| withheld' if e.withheld else '')
print(len(list(r.ledger)))
print(r.closed.sections, r.closed.actions, r.closed.metrics, r.closed.segments)
