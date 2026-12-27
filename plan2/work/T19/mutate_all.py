"""Like mutate.py, but runs every test of the two files of the task for each change (no -x) and
records all the tests that fail: work/T19/mutations.all.json maps a change to its failing tests."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
from pathlib import Path
from queue import Empty, Queue

P = Path(__file__).resolve().parents[2]
VENV_PY = P / "sandbox2/analyst-iv-diagnose/.venv/bin/python"
sys.path.insert(0, str(Path(__file__).parent))
from mutations_t19 import MUTATIONS  # noqa: E402

FILES = ["tests/test_verify_figures.py", "tests/test_figures.py"]
ENV = {"PATH": "/usr/bin:/bin", "PYTEST_ADDOPTS": "-p no:cacheprovider", "RUFF_NO_CACHE": "true"}


def failing(work: Path) -> list[str]:
    done = subprocess.run(
        [str(VENV_PY), "-m", "pytest", *FILES, "-q", "--tb=no", "-rf", "-p", "no:randomly"],
        cwd=work,
        env={**ENV, "PYTHONPATH": str(work / "src")},
        capture_output=True,
        text=True,
        timeout=1200,
    )
    return re.findall(r"^FAILED (\S+)", done.stdout, re.M) or (
        [] if done.returncode == 0 else ["ERROR " + done.stdout.strip().splitlines()[-1]]
    )


def main() -> None:
    jobs: Queue = Queue()
    for m in MUTATIONS:
        jobs.put(m)
    results: dict[str, list[str]] = {}
    lock = threading.Lock()

    def worker(index: int) -> None:
        work = P / f"work/T19/mut/w{index}"
        while True:
            try:
                m = jobs.get_nowait()
            except Empty:
                return
            if m.get("file") is None:
                res = failing(work)
            else:
                path = work / "src/analyst_iv_diagnose" / m["file"]
                original = path.read_text()
                try:
                    path.write_text(original.replace(m["old"], m["new"]))
                    res = failing(work)
                finally:
                    path.write_text(original)
            with lock:
                results[m["id"]] = res
                print(m["id"], len(res), flush=True)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    (P / "work/T19/mutations.all.json").write_text(json.dumps(results, indent=1) + "\n")


if __name__ == "__main__":
    main()
