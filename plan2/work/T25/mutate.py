"""Hand-made changes, one at a time, in a scratch copy of the project: apply, run the tests of
this task, record the first failing test, restore."""

import json
import re
import subprocess
import sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
W = P / "work" / "T25"
MUT = W / "mut" / "analyst-iv-diagnose"
PY = P / "sandbox2" / "analyst-iv-diagnose" / ".venv" / "bin" / "python"
TESTS = ["tests/test_verify.py", "tests/test_tamper.py", "tests/test_end_to_end.py", "tests/test_cli.py"]


def run(tests):
    env = {
        "PATH": "/usr/bin:/bin",
        "PYTHONPATH": str(MUT / "src"),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_ADDOPTS": "-p no:cacheprovider",
    }
    out = subprocess.run(
        [str(PY), "-m", "pytest", *tests, "-q", "-x", "--tb=no", "-k", "not python_dash_m"],
        cwd=MUT, env=env, capture_output=True, text=True, timeout=900,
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
                current = (MUT / path).read_text()
                originals.setdefault(path, current)
                if current.count(old) != 1:
                    raise SystemExit(f"mutation {number}: {old!r} found {current.count(old)} times in {path}")
                (MUT / path).write_text(current.replace(old, new))
            out, failed = run(TESTS)
        finally:
            for path, text in originals.items():
                (MUT / path).write_text(text)
        caught = bool(failed)
        print(number, "CAUGHT" if caught else "NOT CAUGHT", failed[:1], "|", what, flush=True)
        results.append({"n": number, "change": what, "caught_by": failed[0] if failed else "", "caught": caught})
        (W / "mut_results.json").write_text(json.dumps(results, indent=1))
    return results


if __name__ == "__main__":
    sys.path.insert(0, str(W))
    from mutations_list import MUTATIONS

    only = {int(a) for a in sys.argv[1:]} or None
    main(MUTATIONS, only)
