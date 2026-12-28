"""Hand-made changes, one at a time, in a scratch copy of the project: apply, run the tests that
cover report.py and tables.py, record the first failing test, restore."""

import json
import re
import subprocess
import sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
W = P / "work" / "T24"
MUT = W / "mut" / "analyst-iv-diagnose"
PY = P / "sandbox2" / "analyst-iv-diagnose" / ".venv" / "bin" / "python"
REPORT = "src/analyst_iv_diagnose/report.py"
TABLES = "src/analyst_iv_diagnose/tables.py"
TESTS = ["tests/test_report_sections.py", "tests/test_report.py", "tests/test_tables.py"]


def run():
    env = {
        "PATH": "/usr/bin:/bin",
        "PYTHONPATH": str(MUT / "src"),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_ADDOPTS": "-p no:cacheprovider",
    }
    out = subprocess.run(
        [str(PY), "-m", "pytest", *TESTS, "-q", "-x", "--tb=no"],
        cwd=MUT, env=env, capture_output=True, text=True,
    ).stdout
    failed = re.findall(r"^(?:FAILED|ERROR) (\S+)", out, re.M)
    return out, failed


def main(mutations, only=None):
    results = []
    for number, (what, edits) in enumerate(mutations, 1):
        if only and number not in only:
            continue
        originals = {}
        try:
            for path, old, new in edits:
                text = (MUT / path).read_text()
                originals.setdefault(path, text)
                current = (MUT / path).read_text()
                if current.count(old) != 1:
                    raise SystemExit(f"mutation {number}: {old!r} found {current.count(old)} times in {path}")
                (MUT / path).write_text(current.replace(old, new))
            out, failed = run()
        finally:
            for path, text in originals.items():
                (MUT / path).write_text(text)
        caught = bool(failed)
        print(number, "CAUGHT" if caught else "NOT CAUGHT", failed[:1], "|", what, flush=True)
        results.append({"n": number, "change": what, "caught_by": failed[0] if failed else "", "caught": caught})
    return results


if __name__ == "__main__":
    sys.path.insert(0, str(W))
    from mutations_list import MUTATIONS

    only = {int(a) for a in sys.argv[1:]} or None
    res = main(MUTATIONS, only)
    (W / "mut_results.json").write_text(json.dumps(res, indent=1))
