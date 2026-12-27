"""Run hand-made mutations of verify_binding.py in private copies of the project, 3 at a time."""
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = P / "sandbox2/analyst-iv-diagnose"
WORK = P / "work/T22"
REL = "src/analyst_iv_diagnose/verify_binding.py"
ALL = "--all" in sys.argv
if ALL:
    sys.argv.remove("--all")
MY_TESTS = ["tests/test_table_72.py", "tests/test_verify_binding.py", "tests/test_rules.py"]
ORIG = (SB / REL).read_text()

sys.path.insert(0, str(WORK))
from mutations_list import MUTATIONS  # noqa: E402


def prepare(n: int) -> Path:
    dest = WORK / f"copy{n}"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir()
    shutil.copytree(SB / "src", dest / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(SB / "tests", dest / "tests", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(SB / "pyproject.toml", dest / "pyproject.toml")
    return dest


def run(args):
    slot, (change, old, new) = args
    dest = WORKERS[slot]
    assert ORIG.count(old) == 1, (change, ORIG.count(old))
    (dest / REL).write_text(ORIG.replace(old, new))
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": f"{dest}/src:{dest}", "PYTEST_ADDOPTS": "-p no:cacheprovider"}
    out = subprocess.run(
        [str(SB / ".venv/bin/python"), "-m", "pytest", *MY_TESTS, *(["-q", "--tb=no", "-rf"] if ALL else ["-x", "-q", "--tb=no"])],
        cwd=dest, env=env, capture_output=True, text=True, timeout=900,
    ).stdout
    failed = [l for l in out.splitlines() if l.startswith("FAILED") or l.startswith("ERROR")]
    if ALL:
        return {"change": change, "failed": [l.split(" - ")[0].replace("FAILED ", "") for l in failed]}
    (dest / REL).write_text(ORIG)
    return {"change": change, "caught_by": failed[0].split(" - ")[0].replace("FAILED ", "") if failed else "", "caught": bool(failed), "tail": out.splitlines()[-1] if out else ""}


if __name__ == "__main__":
    only = sys.argv[1:]
    todo = [m for m in MUTATIONS if not only or any(o in m[0] for o in only)]
    WORKERS = [prepare(i) for i in range(3)]
    # each worker slot takes every third mutation, so a copy is never used by two at once
    def chain(slot):
        return [run((slot, m)) for m in todo[slot::3]]
    with ThreadPoolExecutor(3) as pool:
        parts = list(pool.map(chain, range(3)))
    results = [r for part in parts for r in part]
    order = {m[0]: i for i, m in enumerate(MUTATIONS)}
    results.sort(key=lambda r: order[r["change"]])
    (WORK / ("mutation_all.json" if ALL else "mutation_results.json")).write_text(json.dumps(results, indent=1) + "\n")
    for r in ([] if ALL else results):
        print(("CAUGHT  " if r["caught"] else "MISSED  ") + r["change"] + "  <-  " + r["caught_by"])
