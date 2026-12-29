"""usage: auto.py TESTFILE MODULE_REL N SEED JOBS  -> kill matrix of N sampled AST mutants of MODULE against TESTFILE.
Writes t9/out_<testfile>.json: {mutant: {"desc":..., "failed":[ids]}}"""
import ast, copy, json, os, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = C.replace('critique2/recorded-gaps','sandbox2/analyst-iv-diagnose')
tf, mod, N, seed, jobs = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
src = open(f"{C}/copy/{mod}").read()
tree = ast.parse(src)
FLIP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
def sites(t):
    out = []
    for i, n in enumerate(ast.walk(t)):
        if isinstance(n, ast.Compare) and type(n.ops[0]) in FLIP: out.append((i, "cmp", n.lineno))
        elif isinstance(n, ast.BoolOp): out.append((i, "boolop", n.lineno))
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not): out.append((i, "not", n.lineno))
        elif isinstance(n, ast.If): out.append((i, "if", n.lineno))
        elif isinstance(n, ast.Constant) and type(n.value) is int and 1 < abs(n.value) < 10**6: out.append((i, "const", n.lineno))
    return out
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
allsites = sites(tree)
random.Random(seed).shuffle(allsites)
picked = allsites[:N]
def run(site):
    k, kind, line = site
    d = tempfile.mkdtemp(prefix="auto-", dir=C)
    try:
        for part in ("src", "tests", "pyproject.toml"):
            p = f"{C}/copy/{part}"
            (shutil.copytree if os.path.isdir(p) else shutil.copy)(p, f"{d}/{part}", **({"ignore": shutil.ignore_patterns("__pycache__", "*.egg-info")} if os.path.isdir(p) else {}))
        open(f"{d}/{mod}", "w").write(apply(k))
        env = dict(os.environ, PYTHONPATH=f"{d}/src:{d}")
        r = subprocess.run([f"{S}/.venv/bin/python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "--no-header", "--tb=no", "-rf", f"tests/{tf}.py"], cwd=d, env=env, capture_output=True, text=True, timeout=900)
        failed = [l[7:].split(" - ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")]
        return f"{mod}:{line}:{kind}#{k}", failed, r.returncode, r.stdout.strip().splitlines()[-1][:80] if r.stdout.strip() else r.stderr[-100:]
    finally:
        shutil.rmtree(d, ignore_errors=True)
res = {}
with ThreadPoolExecutor(jobs) as ex:
    for name, failed, rc, tail in ex.map(run, picked):
        res[name] = {"failed": failed, "rc": rc, "tail": tail}
        print(f"{'CAUGHT' if rc else 'SURVIVED':8} {name} {len(failed)} failed | {tail}", flush=True)
json.dump(res, open(f"{C}/t9/out_{tf}.json", "w"), indent=1)
