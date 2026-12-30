import subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]); fixed = Path(sys.argv[2]); label, old, new = sys.argv[3:6]
src = root / "src/analyst_iv_diagnose/cohorts.py"
text = fixed.read_text()
assert text.count(old) == 1, (label, text.count(old))
try:
    src.write_text(text.replace(old, new))
    r = subprocess.run(
        [str(root / ".venv/bin/python"), "-m", "pytest", "tests/test_cohorts.py", "tests/test_retention_pipeline.py", "-q", "-p", "no:cacheprovider", "--tb=no", "-k",
         "segment_sum_asks or lacks_fails or only_when_it_is_due or older_pair", "-rf"],
        cwd=root, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith("FAILED") or " passed" in l or " failed" in l]
    print(label); print("\n".join(l[:230] for l in lines))
finally:
    src.write_text(text)
