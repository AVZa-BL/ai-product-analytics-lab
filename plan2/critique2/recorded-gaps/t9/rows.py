"""usage: rows.py SPEC.json JOBS ; SPEC entries {name,file,old,new,tests,filter}. Prints the failing test ids (truncated) that contain `filter`, and the total failing count."""
import json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = C.replace('critique2/recorded-gaps','sandbox2/analyst-iv-diagnose')
spec = json.load(open(sys.argv[1])); jobs = int(sys.argv[2])
def run(m):
    d = tempfile.mkdtemp(prefix="rows-", dir=C)
    try:
        for part in ("src","tests","pyproject.toml"):
            p = f"{C}/copy/{part}"
            (shutil.copytree if os.path.isdir(p) else shutil.copy)(p, f"{d}/{part}", **({"ignore":shutil.ignore_patterns("__pycache__","*.egg-info")} if os.path.isdir(p) else {}))
        f = f"{d}/{m['file']}"; t = open(f).read()
        if t.count(m["old"]) != 1: return m["name"], f"BAD-OLD {t.count(m['old'])}", []
        open(f,"w").write(t.replace(m["old"], m["new"]))
        env = dict(os.environ, PYTHONPATH=f"{d}/src:{d}")
        r = subprocess.run([f"{S}/.venv/bin/python","-m","pytest","-q","-p","no:cacheprovider","--no-header","--tb=no","-rf"]+m["tests"], cwd=d, env=env, capture_output=True, text=True)
        fails = [l[7:].split(" - ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")]
        return m["name"], ("SURVIVED" if r.returncode==0 else f"CAUGHT({len(fails)})"), [x for x in fails if m.get("filter","") in x]
    finally:
        shutil.rmtree(d, ignore_errors=True)
with ThreadPoolExecutor(jobs) as ex:
    for name, v, rows in ex.map(run, spec):
        print(f"{v:12} {name}", flush=True)
        for x in rows[:8]: print("      ", x.split("::",1)[1][:110] if "::" in x else x[:110])
