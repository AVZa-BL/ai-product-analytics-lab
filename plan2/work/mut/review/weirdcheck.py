import ast, sys, importlib.util
from pathlib import Path
M = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut")
spec = importlib.util.spec_from_file_location("mutate_run", M / "mutate_run.py")
mr = importlib.util.module_from_spec(spec); sys.modules["mutate_run"] = mr; spec.loader.exec_module(mr)
text = (M / "review/weird/weird_src.py").read_text(encoding="utf-8")
muts, unplaced = mr.generate("weird_src.py", text)
print("unplaced", unplaced)
lines = text.split("\n")
for m in muts:
    new = mr.apply_edits(text, m.edits)
    # show the changed lines only
    a, b = text.split("\n"), new.split("\n")
    ch = [(i+1, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y] if len(a)==len(b) else [("len", len(a), len(b))]
    print(f"{m.id:<45} {m.original[:30]!r:>34} -> {m.mutated[:30]!r}")
    for i, x, y in ch: print(f"      L{i}: {x!r}\n         {y!r}")
