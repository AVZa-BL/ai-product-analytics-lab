import json, subprocess, sys, shutil, os
from pathlib import Path
S = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
PY = S / ".venv/bin/python"
env = {**os.environ, "PYTEST_ADDOPTS": "-p no:cacheprovider", "RUFF_NO_CACHE": "true"}
def run(rel, old, new, tests):
    f = S / rel
    orig = f.read_text()
    assert orig.count(old) == 1, (rel, old, orig.count(old))
    f.write_text(orig.replace(old, new, 1))
    try:
        r = subprocess.run([str(PY), "-m", "pytest", "-q", "-x", "--tb=no", "-rf", *tests], cwd=S, env=env, capture_output=True, text=True)
        lines = [l for l in r.stdout.splitlines() if l.startswith("FAILED") or "passed" in l or "failed" in l or "error" in l]
        return r.returncode, lines
    finally:
        f.write_text(orig)
if __name__ == "__main__":
    spec = json.loads(sys.argv[1])
    code, lines = run(spec["file"], spec["old"], spec["new"], spec["tests"])
    print(json.dumps({"caught": code != 0, "lines": lines}, indent=1))
