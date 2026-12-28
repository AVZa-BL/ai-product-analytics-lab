"""R2-03 skeptic probe: what the order rule (verify_reasons._order) reads, on file set A at seeds 44, 1, 2.
Prints, for every logged event, its gate state and every rival (cause kind, sources, fit state, fit reading)."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.case_data import file_set
from tests import recipes, rules_harness

out = {}
for seed in (44, 1, 2):
    made = rules_harness._run(recipes.Data(files=file_set("A", seed)))
    rows = []
    for g in made.gates.events:
        rows.append((g.ev, g.state[:60], g.scope, tuple((r.cause_kind, tuple(r.sources), r.fit.state, getattr(r.fit, "reading", None) or getattr(r.fit, "text", None)) for r in g.rivals)))
    out[seed] = rows
for ev in range(6):
    a, b, c = (out[s][ev] for s in (44, 1, 2))
    same = (a == b == c)
    print(a[0], "identical across seeds" if same else "DIFFERS")
    if not same:
        for s in (44, 1, 2):
            print("   ", s, out[s][ev])
print("ev5 at seed 44:", out[44][4])
