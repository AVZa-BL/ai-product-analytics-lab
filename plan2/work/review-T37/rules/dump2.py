import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.rules_harness import fixture
from analyst_iv_diagnose.locations import family_of, parse
name = sys.argv[1]
fx = fixture(name)
seen = {}
for e in fx.ledger:
    fam = family_of(e.location)
    if fam is None:
        seen.setdefault(("sender", e.location[:20]), 0); continue
    k = parse(e.location).keys
    key = (fam, k.get("stat"), k.get("metric","")[:12], k.get("age"), k.get("seg") if fam in ("contrast","relation","gate") else "")
    seen[key] = seen.get(key, 0) + 1
for k, v in sorted(seen.items(), key=lambda kv: str(kv[0])):
    print(k, v)
print(len(list(fx.ledger)))
print(fx.closed.segments)
print(fx.closed.ages if hasattr(fx.closed,'ages') else '')
print(fx.closed.sections)
