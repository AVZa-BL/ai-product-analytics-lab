"""Run one-line mutants of the sandbox copy: each in its own src copy, pytest -x over the tests."""
import json, os, shutil, subprocess, sys, time, re
BASE = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/coverage"
COPY = f"{BASE}/copy"
PY = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python"
MUT = f"{BASE}/mut"

def run(m, pytest_args):
    d = f"{MUT}/{m['name']}"
    if os.path.exists(d): shutil.rmtree(d)
    shutil.copytree(f"{COPY}/src", f"{d}/src", ignore=shutil.ignore_patterns("__pycache__"))
    path = f"{d}/src/analyst_iv_diagnose/{m['file']}"
    text = open(path, encoding="utf-8").read()
    cnt = text.count(m["old"])
    want = m.get("count", 1)
    if cnt != want:
        return dict(name=m["name"], status="BAD-MUTANT", detail=f"old occurs {cnt}x, wanted {want}")
    text = text.replace(m["old"], m["new"])
    open(path, "w", encoding="utf-8").write(text)
    env = dict(os.environ, PYTHONPATH=f"{d}/src:{COPY}", PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0")
    t = time.time()
    args = [PY, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", "--no-header"] + (m.get("tests") or ["tests"]) + pytest_args
    p = subprocess.run(args, cwd=COPY, env=env, capture_output=True, text=True)
    out = p.stdout + p.stderr
    status = "survived" if p.returncode == 0 else ("killed" if p.returncode == 1 else f"rc{p.returncode}")
    first = re.findall(r"^FAILED (\S+)", out, re.M)
    summ = out.strip().splitlines()[-1] if out.strip() else ""
    shutil.rmtree(d, ignore_errors=True)
    return dict(name=m["name"], status=status, first_failure=first[:1], summary=summ, secs=round(time.time()-t))

if __name__ == "__main__":
    mutants = json.load(open(sys.argv[1]))
    outp = sys.argv[2]
    only = sys.argv[3:] 
    done = {}
    if os.path.exists(outp):
        for l in open(outp): 
            r = json.loads(l); done[r["name"]] = r
    for m in mutants:
        if only and m["name"] not in only: continue
        if m["name"] in done and done[m["name"]]["status"] != "BAD-MUTANT": continue
        r = run(m, [])
        r["what"] = m.get("what", "")
        open(outp, "a").write(json.dumps(r) + "\n")
        print(r, flush=True)
