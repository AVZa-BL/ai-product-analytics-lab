"""Apply each hand-made change in a private copy of the project (3 copies at a time), run the
tests of T27, then, for a change they let through, the tests of the files it touches; record the
first failing test; the live sandbox is never changed."""

import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = P / "sandbox2/analyst-iv-diagnose"
W = P / "work/T27"
PY = SB / ".venv/bin/python"
MINE = ["tests/test_log_pipeline.py", "tests/test_rules.py"]
WIDER = [
    "tests/test_quality.py", "tests/test_computed_table.py", "tests/test_tables.py",
    "tests/test_gates.py", "tests/test_diagnose.py", "tests/test_report_sections.py",
    "tests/test_cli.py", "tests/test_premise.py", "tests/test_report.py",
]
sys.path.insert(0, str(W))
from mutations_list import MUTATIONS  # noqa: E402


def prepare(n):
    dest = W / f"copy{n}"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir()
    ignore = shutil.ignore_patterns("__pycache__")
    shutil.copytree(SB / "src", dest / "src", ignore=ignore)
    shutil.copytree(SB / "tests", dest / "tests", ignore=ignore)
    shutil.copy(SB / "pyproject.toml", dest / "pyproject.toml")
    return dest


def run(dest, tests):
    env = {
        "PATH": "/usr/bin:/bin",
        "PYTHONPATH": f"{dest}/src:{dest}",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_ADDOPTS": "-p no:cacheprovider",
    }
    out = subprocess.run(
        [str(PY), "-m", "pytest", *tests, "-x", "-q", "--tb=no"],
        cwd=dest, env=env, capture_output=True, text=True, timeout=1500,
    ).stdout
    failed = re.findall(r"^(?:FAILED|ERROR) (\S+)", out, re.M)
    return failed[0] if failed else "", out.strip().splitlines()[-1] if out.strip() else ""


def one(slot, number, item):
    path, old, new, what = item
    dest = WORKERS[slot]
    original = (dest / path).read_text()
    if original.count(old) != 1:
        return {"n": number, "change": what, "caught_by": f"NOT APPLIED: {original.count(old)} matches", "caught": False}
    (dest / path).write_text(original.replace(old, new))
    try:
        failed, tail = run(dest, MINE)
        tier = "mine"
        if not failed:
            failed, tail = run(dest, WIDER)
            tier = "wider"
    finally:
        (dest / path).write_text(original)
    print(number, "CAUGHT" if failed else "SURVIVED", tier, failed or tail, "|", what, flush=True)
    return {"n": number, "change": what, "caught_by": failed, "caught": bool(failed), "tier": tier}


if __name__ == "__main__":
    only = {int(a) for a in sys.argv[1:]}
    todo = [(n, m) for n, m in enumerate(MUTATIONS) if not only or n in only]
    WORKERS = [prepare(i) for i in range(3)]

    def chain(slot):
        return [one(slot, n, m) for n, m in todo[slot::3]]

    with ThreadPoolExecutor(3) as pool:
        parts = list(pool.map(chain, range(3)))
    results = sorted((r for part in parts for r in part), key=lambda r: r["n"])
    target = W / "mut_results.json"
    kept = {r["n"]: r for r in json.loads(target.read_text())} if target.exists() else {}
    kept.update({r["n"]: r for r in results})
    target.write_text(json.dumps([kept[n] for n in sorted(kept)], indent=1) + "\n")
