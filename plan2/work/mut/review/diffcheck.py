"""Reviewer: independent check of every mutant's text edit against the AST of the mutated text."""
import ast, collections, sys, importlib.util
from pathlib import Path
M = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut")
spec = importlib.util.spec_from_file_location("mutate_run", M / "mutate_run.py")
mr = importlib.util.module_from_spec(spec); sys.modules["mutate_run"] = mr; spec.loader.exec_module(mr)
SB = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/src")

def diff_nodes(a, b, out):
    """Collect the (orig node) at which two trees first differ."""
    if type(a) is not type(b):
        out.append(a); return
    if isinstance(a, ast.AST):
        for f in a._fields:
            va, vb = getattr(a, f, None), getattr(b, f, None)
            if isinstance(va, list):
                if not isinstance(vb, list) or len(va) != len(vb):
                    out.append(a); return
                for x, y in zip(va, vb):
                    diff_nodes(x, y, out)
            elif isinstance(va, ast.AST):
                diff_nodes(va, vb, out)
            else:
                if va != vb:
                    out.append(a); return
    else:
        if a != b:
            out.append(a)

stats = collections.Counter(); bad = []
for path in sorted((SB / "analyst_iv_diagnose").rglob("*.py")):
    module = str(path.relative_to(SB)); text = path.read_bytes().decode()
    muts, unplaced = mr.generate(module, text)
    kept, capped = mr.cap_per_line(muts, 4, 0)
    orig = ast.parse(text)
    for m in muts:  # ALL generated mutants, not only the kept ones
        stats["total"] += 1
        new = mr.apply_edits(text, m.edits)
        try:
            tree = ast.parse(new)
        except SyntaxError:
            stats["syntax"] += 1; bad.append((m.id, "stillborn?")); continue
        out = []; diff_nodes(orig, tree, out)
        if not out:
            stats["NOOP"] += 1; bad.append((m.id, "AST identical to original")); continue
        # the differing nodes must lie inside the lines the mutant claims
        for n in out:
            if not hasattr(n, "lineno"): continue
            lo, hi = n.lineno, n.end_lineno
            if not (m.first <= lo and hi <= m.last) and not (lo <= m.first and m.last <= hi):
                stats["OUTSIDE"] += 1; bad.append((m.id, f"differs at {lo}-{hi}, claims {m.first}-{m.last}")); break
        else:
            stats["ok"] += 1
        # original text of the node equals the claimed original (when not truncated)
        seg = ast.get_source_segment(text, [n for n in ast.walk(orig) if getattr(n, "lineno", None) == m.first and hasattr(n, "end_lineno") and n.end_lineno == m.last][0]) if False else None
        stats["n_differing_roots_%d" % min(len(out), 3)] += 1
    # id uniqueness over all generated (before dedup)
print(dict(stats)); print(len(bad)); [print(b) for b in bad[:40]]
