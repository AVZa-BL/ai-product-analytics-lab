"""usage: select_verify.py TESTFILE MODULE_REL  -> choose the candidate row and re-run its mutants with it deselected."""
import ast, collections, json, os, shutil, subprocess, sys, tempfile
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = C.replace('critique2/recorded-gaps','sandbox2/analyst-iv-diagnose')
tf, mod = sys.argv[1], sys.argv[2]
d = json.load(open(f"{C}/t9/out_{tf}.json"))
killed = {m: v["failed"] for m, v in d.items() if v["rc"]}
killers = collections.defaultdict(set)
for m, ts in killed.items():
    for t in ts: killers[t].add(m)
mut_killers = {m: set(ts) for m, ts in killed.items()}
cands = [t for t, ms in killers.items() if all(len(mut_killers[m]) >= 2 for m in ms)]
print(f"{tf}: mutants {len(d)}, killed {len(killed)}, survived {len(d)-len(killed)}; tests failing somewhere {len(killers)}; failing-only-with-company {len(cands)}")
if not cands: print("  no candidate"); sys.exit()
# prefer a row of a parametrized test with the most rows in the candidate list, fewest kills
grp = collections.Counter(t.split("[")[0] for t in cands)
cands.sort(key=lambda t: (len(killers[t]), -grp[t.split("[")[0]], len(t)))
pick = cands[0]
print("  candidate:", pick[:170]); print("  its mutants:", sorted(killers[pick]), " killers per mutant:", [len(mut_killers[m]) for m in sorted(killers[pick])])
src = open(f"{C}/copy/{mod}").read()
FLIP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
def apply(k):
    t = ast.parse(src)
    for i, n in enumerate(ast.walk(t)):
        if i != k: continue
        if isinstance(n, ast.Compare): n.ops[0] = FLIP[type(n.ops[0])]()
        elif isinstance(n, ast.BoolOp): n.op = ast.Or() if isinstance(n.op, ast.And) else ast.And()
        elif isinstance(n, ast.UnaryOp): n.op = ast.UAdd()
        elif isinstance(n, ast.If): n.test = ast.UnaryOp(op=ast.Not(), operand=n.test)
        elif isinstance(n, ast.Constant): n.value = n.value + 1
        break
    return ast.unparse(t)
for m in sorted(killers[pick])[:2]:
    k = int(m.split("#")[1]); dd = tempfile.mkdtemp(prefix="sv-", dir=C)
    try:
        for part in ("src", "tests", "pyproject.toml"):
            p = f"{C}/copy/{part}"
            (shutil.copytree if os.path.isdir(p) else shutil.copy)(p, f"{dd}/{part}", **({"ignore": shutil.ignore_patterns("__pycache__", "*.egg-info")} if os.path.isdir(p) else {}))
        open(f"{dd}/{mod}", "w").write(apply(k))
        env = dict(os.environ, PYTHONPATH=f"{dd}/src:{dd}")
        r = subprocess.run([f"{S}/.venv/bin/python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "--no-header", "--tb=no", f"tests/{tf}.py", "--deselect", pick], cwd=dd, env=env, capture_output=True, text=True)
        print(f"  with it deselected, mutant {m.split(':',1)[1]}: {'CAUGHT' if r.returncode else 'SURVIVED'} ({r.stdout.strip().splitlines()[-1][:60]})")
    finally: shutil.rmtree(dd, ignore_errors=True)
