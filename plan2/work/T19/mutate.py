"""Run the hand-made changes of T19, one text replacement in one source file each.

    python3 work/T19/mutate.py [id ...]     (from the plan folder; no id runs all)

Each change is applied to a private copy of the project (work/T19/mut/w0..w3, made by
mkcopies.sh), the test files are run in order until one fails, and the file is restored.
Results go to work/T19/mutations.detail.json; mutations.json is written when all ran.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
from pathlib import Path
from queue import Queue

P = Path(__file__).resolve().parents[2]
VENV_PY = P / "sandbox2/analyst-iv-diagnose/.venv/bin/python"
sys.path.insert(0, str(Path(__file__).parent))
from mutations_t19 import MUTATIONS  # noqa: E402

TESTS = ["tests/test_verify_figures.py", "tests/test_figures.py", "tests/test_rules.py"]
ENV = {
    "PATH": "/usr/bin:/bin",
    "PYTEST_ADDOPTS": "-p no:cacheprovider",
    "RUFF_NO_CACHE": "true",
}


def run_tests(work: Path, files: list[str]) -> tuple[bool, str]:
    """(caught, first failing test id) over the files, stopping at the first failure."""
    for name in files:
        done = subprocess.run(
            [str(VENV_PY), "-m", "pytest", name, "-q", "-x", "--tb=no", "-rf"],
            cwd=work,
            env={**ENV, "PYTHONPATH": str(work / "src")},
            capture_output=True,
            text=True,
            timeout=900,
        )
        if done.returncode != 0:
            fails = re.findall(r"^FAILED (\S+::.*?)(?: - .*)?$", done.stdout, re.M)
            if fails:
                return True, fails[0].split("::", 1)[-1]
            return True, f"{name}: " + done.stdout.strip().splitlines()[-1]
    return False, ""


def one(work: Path, mutation: dict) -> dict:
    out = {"id": mutation["id"], "change": mutation["desc"]}
    if mutation.get("file") is None:
        caught, by = run_tests(work, TESTS)
        return {**out, "caught": caught, "caught_by": by}
    path = work / "src/analyst_iv_diagnose" / mutation["file"]
    original = path.read_text()
    count = original.count(mutation["old"])
    if count != mutation.get("count", 1):
        return {**out, "caught": None, "caught_by": f"old text found {count} times"}
    try:
        path.write_text(original.replace(mutation["old"], mutation["new"]))
        caught, by = run_tests(work, TESTS)
    finally:
        path.write_text(original)
    return {**out, "caught": caught, "caught_by": by}


def main() -> None:
    wanted = set(sys.argv[1:])
    todo = [m for m in MUTATIONS if not wanted or m["id"] in wanted]
    jobs: Queue = Queue()
    for m in todo:
        jobs.put(m)
    results: dict[str, dict] = {}
    lock = threading.Lock()

    def worker(index: int) -> None:
        work = P / f"work/T19/mut/w{index}"
        while True:
            try:
                m = jobs.get_nowait()
            except Exception:
                return
            r = one(work, m)
            with lock:
                results[m["id"]] = r
                print(r["id"], r["caught"], r["caught_by"], flush=True)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    detail = P / "work/T19/mutations.detail.json"
    old = json.loads(detail.read_text()) if detail.exists() else {}
    old.update(results)
    detail.write_text(json.dumps(old, indent=1) + "\n")


if __name__ == "__main__":
    main()
