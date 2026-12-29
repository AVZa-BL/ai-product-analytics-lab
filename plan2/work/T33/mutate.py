"""Apply one hand-made change at a time to the T33 sources, run the two test files, restore."""
import json
import os
import subprocess
import sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
PROJECT = P / "work/T33/mut"
PYTHON = P / "sandbox2/analyst-iv-diagnose/.venv/bin/python"
SRC = PROJECT / "src/analyst_iv_diagnose"
FILES = {"cohorts": SRC / "cohorts.py", "retention": SRC / "readers/retention.py"}
ORIG = {name: path.read_text() for name, path in FILES.items()}
env = {**os.environ, "PYTEST_ADDOPTS": "-p no:cacheprovider", "RUFF_NO_CACHE": "true", "PYTHONPATH": str(PROJECT / "src")}

mutations = json.loads(Path(sys.argv[1]).read_text())
only = set(sys.argv[2:])
results = []
try:
    for number, m in enumerate(mutations):
        if only and str(number) not in only:
            continue
        text = ORIG[m["file"]]
        assert text.count(m["old"]) == 1, (number, m["old"], text.count(m["old"]))
        FILES[m["file"]].write_text(text.replace(m["old"], m["new"]))
        run = subprocess.run(
            [str(PYTHON), "-m", "pytest", "tests/test_cohorts.py",
             "tests/test_retention_reader.py", "-q", "--no-header", "--tb=no"],
            cwd=PROJECT, env=env, capture_output=True, text=True,
        )
        FILES[m["file"]].write_text(text)
        failed = [line.split(" - ")[0].replace("FAILED ", "").replace("ERROR ", "")
                  for line in run.stdout.splitlines() if line.startswith(("FAILED", "ERROR"))]
        caught = run.returncode != 0
        results.append({"n": number, "change": m["change"], "caught": caught,
                        "caught_by": failed[0] if failed else "", "all_failed": failed})
        print(number, "CAUGHT" if caught else "SURVIVED", len(failed), m["change"], "|", results[-1]["caught_by"], flush=True)
finally:
    for name, path in FILES.items():
        path.write_text(ORIG[name])
Path(sys.argv[1]).with_suffix(".out.json").write_text(json.dumps(results, indent=1))
