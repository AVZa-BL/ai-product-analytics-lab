"""usage: mutate.py SPEC.json [JOBS]
SPEC: list of {"name","file","old","new","tests":[...], "many":false}
Each mutation runs in its own fresh copy of copy/ (src+tests) so runs are independent. Prints one line per mutation: CAUGHT (a test failed) / SURVIVED."""
import json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
C = os.path.dirname(os.path.abspath(__file__))
S = C.replace('critique2/recorded-gaps','sandbox2/analyst-iv-diagnose')
spec = json.load(open(sys.argv[1]))
jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
def run(m):
    d = tempfile.mkdtemp(prefix="mut-", dir=C)
    try:
        for part in ("src","tests","pyproject.toml"):
            p = os.path.join(C,"copy",part)
            (shutil.copytree if os.path.isdir(p) else shutil.copy)(p, os.path.join(d,part), **({"ignore":shutil.ignore_patterns("__pycache__","*.egg-info")} if os.path.isdir(p) else {}))
        for x in m.get("extra",[]): shutil.copy(os.path.join(C,"extra_tests",x), os.path.join(d,"tests",x))
        f = os.path.join(d, m["file"]); t = open(f).read()
        n = t.count(m["old"])
        if n != 1 and not m.get("all"):
            return m["name"], f"BAD-OLD ({n} occurrences)", ""
        open(f,"w").write(t.replace(m["old"], m["new"]))
        env = dict(os.environ, PYTHONPATH=f"{d}/src:{d}")
        r = subprocess.run([f"{S}/.venv/bin/python","-m","pytest","-q","-p","no:cacheprovider","--no-header","-x" if not m.get("full") else "-q"]+m["tests"], cwd=d, env=env, capture_output=True, text=True)
        out = r.stdout.strip().splitlines()
        tail = out[-1] if out else r.stderr[-200:]
        fails = [l for l in out if l.startswith("FAILED") or l.startswith("ERROR")][:3]
        return m["name"], ("SURVIVED" if r.returncode == 0 else "CAUGHT"), tail + " | " + " ; ".join(x[:160] for x in fails)
    finally:
        shutil.rmtree(d, ignore_errors=True)
with ThreadPoolExecutor(jobs) as ex:
    for name, verdict, info in ex.map(run, spec):
        print(f"{verdict:9} {name}  [{info}]", flush=True)
