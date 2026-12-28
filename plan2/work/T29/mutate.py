"""Run hand-made mutations of T29's files in private copies of the project, 3 at a time."""
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = P / "sandbox2/analyst-iv-diagnose"
WORK = P / "work/T29"
TESTS = ["tests/test_reasons_step5.py", "tests/test_rules.py", "tests/test_each_form.py",
         "tests/test_verify_reasons.py", "tests/test_verify_gates.py", "tests/test_end_to_end.py", "tests/test_report_sections.py"]
sys.path.insert(0, str(WORK))
from mutations_list import MUTATIONS  # noqa: E402


def prepare(n):
    dest = WORK / f"copy{n}"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir()
    for part in ("src", "tests"):
        shutil.copytree(SB / part, dest / part, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(SB / "pyproject.toml", dest / "pyproject.toml")
    return dest


def run(slot, m):
    rel, change, old, new = m
    dest = WORKERS[slot]
    orig = (SB / rel).read_text()
    if orig.count(old) != 1:
        return {"change": change, "caught_by": f"OLD STRING FOUND {orig.count(old)} TIMES", "caught": False}
    (dest / rel).write_text(orig.replace(old, new))
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": f"{dest}/src:{dest}", "PYTEST_ADDOPTS": "-p no:cacheprovider"}
    out = subprocess.run([str(SB / ".venv/bin/python"), "-m", "pytest", *TESTS, "-x", "-q", "--tb=no", "-p", "no:randomly"],
                         cwd=dest, env=env, capture_output=True, text=True, timeout=1200).stdout
    (dest / rel).write_text(orig)
    failed = [l for l in out.splitlines() if l.startswith(("FAILED", "ERROR"))]
    return {"change": change, "caught_by": failed[0].split(" - ")[0].replace("FAILED ", "") if failed else "", "caught": bool(failed)}


if __name__ == "__main__":
    only = sys.argv[1:]
    todo = [m for m in MUTATIONS if not only or any(o in m[1] for o in only)]
    WORKERS = [prepare(i) for i in range(3)]
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": f"{WORKERS[0]}/src:{WORKERS[0]}", "PYTEST_ADDOPTS": "-p no:cacheprovider"}
    base = subprocess.run([str(SB / ".venv/bin/python"), "-m", "pytest", *TESTS, "-q", "--tb=line"], cwd=WORKERS[0], env=env, capture_output=True, text=True)
    print("baseline:", base.stdout.strip().splitlines()[-1], flush=True)
    if base.returncode != 0:
        sys.exit("the unmutated copy fails: " + base.stdout[-3000:])
    def chain(slot):
        return [run(slot, m) for m in todo[slot::3]]
    with ThreadPoolExecutor(3) as pool:
        parts = list(pool.map(chain, range(3)))
    results = [r for part in parts for r in part]
    order = {m[1]: i for i, m in enumerate(MUTATIONS)}
    results.sort(key=lambda r: order[r["change"]])
    (WORK / "mutation_results.json").write_text(json.dumps(results, indent=1) + "\n")
    for r in results:
        print(("CAUGHT  " if r["caught"] else "MISSED  ") + r["change"] + "  <-  " + r["caught_by"])
