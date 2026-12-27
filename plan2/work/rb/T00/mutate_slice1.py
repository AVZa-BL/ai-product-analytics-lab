"""Mutate a private copy of main's slice 1 and run the load test of tests/test_independence.py against it."""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

PY = sys.argv[1]; TREE = Path(sys.argv[2]); SLICE1 = Path(sys.argv[3])
TEST = "tests/test_independence.py::test_the_modules_of_slice_1_that_are_imported_load_without_referee_or_the_sdk"

def run(src: Path):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": f"{TREE/'src'}:{src}"}
    probe = subprocess.run([PY, "-c", "import analyst_iv; print(analyst_iv.__file__)"], env=env, capture_output=True, text=True, cwd=TREE)
    r = subprocess.run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", TEST], env=env, cwd=TREE, capture_output=True, text=True)
    return probe.stdout.strip(), r.returncode, r.stdout.strip().splitlines()[-1]

def mutated(file: str, line: str) -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="m-", dir=sys.argv[4]))
    shutil.copytree(SLICE1 / "src", tmp / "src")
    path = tmp / "src" / "analyst_iv" / file
    text = path.read_text()
    lines = text.split("\n")
    assert lines[0].startswith('"""') and lines[0].endswith('"""'), (file, lines[0])
    at = max([i for i, l in enumerate(lines) if l.startswith("from __future__")] + [0]) + 1
    lines.insert(at, line)
    path.write_text("\n".join(lines))
    return tmp / "src"

print("control", run(SLICE1 / "src"))
cases = [("proposers.py", f"import {m}") for m in ("referee", "numpy", "scipy", "yaml", "anthropic")]
cases += [("documents.py", "import numpy"), ("__init__.py", "import numpy")]
# not imported by this project, so the load test does not look at it
cases += [("ledger.py", "import yaml")]
for file, line in cases:
    print(f"{file:14s} {line:18s}", run(mutated(file, line)))
