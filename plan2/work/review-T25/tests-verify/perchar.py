import re, subprocess, sys
from pathlib import Path
B = Path(__file__).parent
sys.path.insert(0, str(B/"base/analyst-iv-diagnose"))
from tests.blanks import BLANK_CHARACTERS
copy = sys.argv[1]
p = B/copy/"analyst-iv-diagnose/src/analyst_iv_diagnose/figures.py"
cur = p.read_text()
anchor = "    return ord(char) in _IGNORABLE or char == _BRAILLE_BLANK or"
assert cur.count(anchor) == 1
for c in BLANK_CHARACTERS:
    p.write_text(cur.replace(anchor, f"    if char == chr({ord(c)}):\n        return False\n" + anchor))
    try:
        out = subprocess.run([str(B/"rv.sh"), copy, "tests/test_figures.py", "tests/test_verify_figures.py", "-q", "--tb=no", "-rf"], capture_output=True, text=True).stdout
    finally:
        p.write_text(cur)
    failed = re.findall(r"^FAILED (\S+)", out, re.M)
    fig = [f for f in failed if f.startswith("tests/test_figures.py")]
    grid = [f for f in failed if "draws_as_nothing_is_read" in f]
    other = [f for f in failed if f not in fig and f not in grid]
    print(f"{copy} U+{ord(c):04X} test_figures={len(fig)} grid={len(grid)} other={len(other)}", flush=True)
