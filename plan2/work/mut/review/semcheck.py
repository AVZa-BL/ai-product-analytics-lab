"""Reviewer: operator-specific check that the AST change equals what the operator claims, and that
the changed place lies inside the lines the mutant claims (nearest ancestor with a position)."""
import ast, collections, sys, importlib.util
from pathlib import Path
M = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut")
spec = importlib.util.spec_from_file_location("mutate_run", M / "mutate_run.py")
mr = importlib.util.module_from_spec(spec); sys.modules["mutate_run"] = mr; spec.loader.exec_module(mr)
SB = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/src")

def diff(a, b, out, anc):
    if hasattr(a, "lineno"): anc = a
    if type(a) is not type(b): out.append((a, b, anc)); return
    if isinstance(a, ast.AST):
        for f in a._fields:
            va, vb = getattr(a, f, None), getattr(b, f, None)
            if isinstance(va, list):
                if not isinstance(vb, list) or len(va) != len(vb): out.append((a, b, anc)); return
                for x, y in zip(va, vb): diff(x, y, out, anc)
            elif isinstance(va, ast.AST): diff(va, vb, out, anc)
            elif va != vb: out.append((a, b, anc)); return
    elif a != b: out.append((a, b, anc))

N = lambda x: type(x).__name__
CMPF = {"Eq":"NotEq","NotEq":"Eq","Lt":"LtE","LtE":"Lt","Gt":"GtE","GtE":"Gt","In":"NotIn","NotIn":"In","Is":"IsNot","IsNot":"Is"}
ARF = {"Add":"Sub","Sub":"Add","Mult":"Div","Div":"Mult","FloorDiv":"Mod","Mod":"FloorDiv"}
bad = []; stats = collections.Counter()
for path in sorted((SB / "analyst_iv_diagnose").rglob("*.py")):
    module = str(path.relative_to(SB)); text = path.read_bytes().decode()
    muts, _ = mr.generate(module, text); orig = ast.parse(text)
    for m in muts:
        tree = ast.parse(mr.apply_edits(text, m.edits)); out = []; diff(orig, tree, out, None)
        if len(out) != 1: bad.append((m.id, f"{len(out)} roots")); continue
        (a, b, anc), = out; ok = False; op = m.operator
        # location: the ancestor-with-position of the change lies in / around the claimed lines
        loc = (m.first <= anc.lineno and anc.end_lineno <= m.last) or (anc.lineno <= m.first and m.last <= anc.end_lineno)
        if op == "cmp":      ok = CMPF.get(N(a)) == N(b)
        elif op == "boolop": ok = {N(a), N(b)} == {"And", "Or"}
        elif op == "not":    ok = isinstance(a, ast.UnaryOp) and isinstance(a.op, ast.Not) and ast.dump(b) == ast.dump(a.operand)
        elif op == "arith":  ok = ARF.get(N(a)) == N(b)
        elif op == "int":    ok = isinstance(a, ast.Constant) and type(a.value) is int and b.value == (1 if a.value == 0 else 0 if a.value == 1 else a.value + 1)
        elif op == "bool":   ok = isinstance(a, ast.Constant) and b.value is (not a.value)
        elif op == "cond":   ok = isinstance(b, ast.Constant) and isinstance(b.value, bool) and m.variant.endswith(str(b.value))
        elif op == "str":    ok = isinstance(a, ast.Constant) and b.value == a.value + "X"
        elif op == "return": ok = isinstance(b, ast.Constant) and b.value is None
        elif op == "call":   ok = isinstance(a, ast.Expr) and isinstance(a.value, ast.Call) and isinstance(b, ast.Pass)
        elif op == "elem":
            ok = type(a) is type(b) and len(b.elts) == len(a.elts) - 1
            if ok:
                k = int(m.variant.split("-")[1]); ok = [ast.dump(e) for e in b.elts] == [ast.dump(e) for i, e in enumerate(a.elts) if i != k]
        stats[(op, ok, loc)] += 1
        if not (ok and loc): bad.append((m.id, m.variant, ok, loc))
for k, v in sorted(stats.items()): print(k, v)
print(len(bad)); [print(x) for x in bad[:30]]
