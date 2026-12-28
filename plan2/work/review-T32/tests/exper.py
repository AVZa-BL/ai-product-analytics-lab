"""Apply a hand-made change to a COPY of the project, run pytest args against it, undo the change.
usage: python exper.py <copy> <label> <spec.json>   spec: {"edits":[[file,old,new,count],...], "args":[...], "deselect":[...]}
"""
import json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python"

def run(copy, edits, args, deselect=()):
    copy = Path(copy)
    saved = {}
    try:
        for file, old, new, count in edits:
            p = copy / "src" / "analyst_iv_diagnose" / file if not file.startswith(("src/", "tests/")) else copy / file
            text = saved.setdefault(p, p.read_text())
            cur = p.read_text()
            n = cur.count(old)
            if n != count:
                return {"applied": False, "why": f"{file}: {n} matches, wanted {count}"}
            p.write_text(cur.replace(old, new))
        env = dict(os.environ, PYTHONPATH=str(copy / "src"), PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider")
        cmd = [PY, "-m", "pytest", "-q", "--tb=no", "-rf", "-p", "no:randomly", *args]
        for d in deselect:
            cmd += ["--deselect", d]
        done = subprocess.run(cmd, cwd=copy, env=env, capture_output=True, text=True, timeout=1500)
        failed = re.findall(r"^FAILED (\S+)", done.stdout, re.M)
        tail = done.stdout.strip().splitlines()[-1] if done.stdout.strip() else done.stderr[-300:]
        return {"applied": True, "rc": done.returncode, "failed": failed, "summary": tail}
    finally:
        for p, t in saved.items():
            p.write_text(t)

if __name__ == "__main__":
    copy, label, spec = sys.argv[1:4]
    s = json.load(open(spec))
    r = run(copy, s.get("edits", []), s["args"], s.get("deselect", []))
    print(label, "->", json.dumps(r)[:3000])
