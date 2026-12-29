import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.rules_harness import fixture
from analyst_iv_diagnose.locations import parse, family_of
for name in sys.argv[1:]:
    fx = fixture(name)
    print("==", name)
    for e in fx.ledger:
        if family_of(e.location) == "retention":
            k = parse(e.location).keys
            if k["stat"] in ("cell_state",):
                print(e.id, e.location, "->", e.text)
