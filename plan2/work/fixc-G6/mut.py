"""Apply one text change to a file of the scratch copy, run pytest there, restore the file.

usage: mut.py FILE OLD NEW OUT [pytest args...]   (FILE relative to the project; OLD must occur once)
"""
import os
import pathlib
import subprocess
import sys

base = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
root = pathlib.Path(base + "/work/fixc-G6/mc/analyst-iv-diagnose")
py = base + "/sandbox2/analyst-iv-diagnose/.venv/bin/python"
file, old, new, out, *args = sys.argv[1:]
path = root / file
backup = path.read_bytes()
text = backup.decode()
assert text.count(old) == 1, text.count(old)
try:
    path.write_text(text.replace(old, new))
    env = {"PYTEST_ADDOPTS": "-p no:cacheprovider", "PATH": "/usr/bin:/bin", "PYTHONPATH": str(root / "src"), "HOME": os.environ.get("HOME", "/root")}
    r = subprocess.run([py, "-m", "pytest", "-q", *args], cwd=root, env=env, capture_output=True, text=True)
    pathlib.Path(out).write_text(r.stdout[-8000:] + r.stderr[-2000:])
    print("rc", r.returncode)
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("FAILED", "ERROR")) or " passed" in l or " failed" in l)[-3000:])
finally:
    path.write_bytes(backup)
    assert path.read_bytes() == backup
