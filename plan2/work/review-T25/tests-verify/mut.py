"""mut.py <copy> <relative src file> <old> <new> <pytest args...>: apply one replacement in the copy,
run pytest, restore the file, print the failed test ids."""
import re, subprocess, sys
from pathlib import Path
base = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T25/tests-verify")
copy, rel, old, new, *args = sys.argv[1:]
p = base / copy / "analyst-iv-diagnose" / rel
cur = p.read_text()
assert cur.count(old) == 1, (rel, cur.count(old), old)
p.write_text(cur.replace(old, new))
try:
    out = subprocess.run([str(base / "rv.sh"), copy, *args, "-q", "--tb=no", "-rf"], capture_output=True, text=True).stdout
finally:
    p.write_text(cur)
failed = re.findall(r"^FAILED (\S+)", out, re.M)
print(out.strip().splitlines()[-1])
for f in failed:
    print("  ", f)
