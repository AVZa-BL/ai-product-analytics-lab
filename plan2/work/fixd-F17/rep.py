from pathlib import Path
SECT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections")
def rep(name, pairs):
    """Apply (old, new) pairs to sections/<name> : each old must occur exactly once."""
    p = SECT / name
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert t.count(old) == 1, (name, t.count(old), old[:90])
        t = t.replace(old, new)
    p.write_text(t, encoding="utf-8")
    print("edited", name, len(pairs))
