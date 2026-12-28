import re, subprocess, sys
from pathlib import Path
copy = Path(sys.argv[1])
sys.path.insert(0, str(copy))
from tests.blanks import BLANK_CHARACTERS
PY = sys.argv[2]
p = copy / "src/analyst_iv_diagnose/figures.py"
cur = p.read_text()
old = "    return ord(char) in _IGNORABLE or char == _BRAILLE_BLANK"
assert cur.count(old) == 1
env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": str(copy / "src"), "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_ADDOPTS": "-p no:cacheprovider"}
for c in BLANK_CHARACTERS:
    p.write_text(cur.replace(old, f"    if char == chr({ord(c)}):\n        return False\n" + old))
    try:
        out = subprocess.run([PY, "-m", "pytest", "tests/test_figures.py", "tests/test_verify_figures.py", "-q", "--tb=no", "-rf"], cwd=copy, env=env, capture_output=True, text=True).stdout
    finally:
        p.write_text(cur)
    failed = re.findall(r"^FAILED (\S+)", out, re.M)
    fig = [f for f in failed if f.startswith("tests/test_figures.py")]
    grid = [f for f in failed if "draws_as_nothing_is_read" in f]
    print(f"U+{ord(c):04X} test_figures={len(fig)} grid={len(grid)} other_verify_figures={len(failed)-len(fig)-len(grid)}", flush=True)
