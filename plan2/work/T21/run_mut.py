"""Run the mutations of mut_spec on a copy of the project: python run_mut.py DIR START STEP OUT.json"""
import json, subprocess, sys, os, re, time
sys.path.insert(0, os.path.dirname(__file__))
from mut_spec import M
d, start, step, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
py = f"{P}/sandbox2/analyst-iv-diagnose/.venv/bin/python"
target = f"{d}/src/analyst_iv_diagnose/verify_claims.py"
orig = open(f"{P}/sandbox2/analyst-iv-diagnose/src/analyst_iv_diagnose/verify_claims.py").read()
env = {**os.environ, "PYTHONPATH": f"{d}/src:{d}", "PYTEST_ADDOPTS": "-p no:cacheprovider", "RUFF_NO_CACHE": "true"}
tests = ["tests/test_claims_b.py", "tests/test_each_form.py", "tests/test_verify_claims.py", "tests/test_rules.py"]
results = []
ONLY = [int(x) for x in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else None
for i in (ONLY if ONLY is not None else range(start, len(M), step)):
    change, o, *n = M[i]
    pairs = o if isinstance(o, list) else [(o, n[0])]
    text = orig
    for old, new in pairs:
        assert text.count(old) == 1, (i, change)
        text = text.replace(old, new)
    open(target, "w").write(text)
    t = time.time()
    r = subprocess.run([py, "-m", "pytest", *tests, *([] if os.environ.get("NOX") else ["-x"]), "-q", "--tb=no", "-rf"], cwd=d, env=env, capture_output=True, text=True)
    failed = re.findall(r"^(?:FAILED|ERROR) (\S+?\]?)(?: - .*)?$", r.stdout, re.M)
    tail = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]
    results.append({"i": i, "change": change, "caught_by": failed[0] if failed else "", "all_failed": failed, "caught": bool(failed), "tail": tail, "secs": round(time.time() - t)})
    print(i, bool(failed), failed[:1], tail, flush=True)
    json.dump(results, open(out, "w"), indent=1)
open(target, "w").write(orig)
