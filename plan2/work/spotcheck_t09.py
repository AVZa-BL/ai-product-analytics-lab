"""Independent spot check of T09's hand-made changes, on a private copy (never the shared sandbox).

usage: python3 spotcheck_t09.py [STEP]      STEP = 7: every 7th change is run (default); 0: only the static checks

Static checks, for every change of the task's own catalogue (work/T09/mutants.py): the text to change is found
exactly once in the task's report.py, the change is not a no-op, and the changed module still compiles (a change
that does not compile is "refused" by any test, which proves nothing). Dynamic checks, for the sample: a control
run of the unchanged copy passes, and each sampled change makes at least one test fail (not a collection error).
Only tests/test_report.py runs, so a file that another writer is working on in the sandbox does not matter.
"""

import importlib.util
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
SANDBOX = P2 / "sandbox" / "analyst-iv-diagnose"
COPY = P2 / "work" / "spot-t09" / "project"
TARGET = "src/analyst_iv_diagnose/report.py"
TESTS = "tests/test_report.py"


def load_catalogue() -> list[tuple[str, str, str, str]]:
    spec = importlib.util.spec_from_file_location("t09_mutants", P2 / "work/T09/mutants.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return list(mod.MUTANTS)


def pytest(extra: list[str]) -> tuple[int, str]:
    env = {**os.environ, "PYTHONPATH": f"{COPY / 'src'}:{COPY}", "PYTEST_ADDOPTS": "-p no:cacheprovider",
           "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run(
        [str(SANDBOX / ".venv/bin/python"), "-m", "pytest", TESTS, "-q", "--tb=no", "-rf", *extra],
        cwd=COPY, env=env, capture_output=True, text=True, timeout=900, check=False,
    )
    return done.returncode, done.stdout + done.stderr


def main() -> int:
    step = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    changes = load_catalogue()
    original = (SANDBOX / TARGET).read_text(encoding="utf-8")
    names = [c[0] for c in changes]
    print(f"{len(changes)} changes in the catalogue, {len(set(names))} distinct names", flush=True)
    problems = 0
    for name, text, old, new in changes:
        found = original.count(old)
        if found != 1 or old == new:
            print(f"STATIC  {name}: found {found} time(s), no-op {old == new}")
            problems += 1
            continue
        try:
            compile(original.replace(old, new), "report.py", "exec")
        except SyntaxError as err:
            print(f"STATIC  {name}: the changed module does not compile ({err.msg}, line {err.lineno})")
            problems += 1
    print(f"static checks: {len(changes) - problems} of {len(changes)} changes apply once, differ and compile", flush=True)
    if step == 0:
        return 1 if problems else 0

    if COPY.parent.exists():
        shutil.rmtree(COPY.parent)
    COPY.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache")
    shutil.copytree(SANDBOX / "src", COPY / "src", ignore=ignore)
    shutil.copytree(SANDBOX / "tests", COPY / "tests", ignore=ignore)
    shutil.copy(SANDBOX / "pyproject.toml", COPY / "pyproject.toml")
    target = COPY / TARGET
    where = subprocess.run(
        [str(SANDBOX / ".venv/bin/python"), "-c", "import analyst_iv_diagnose.report as t; print(t.__file__)"],
        cwd=COPY, env={**os.environ, "PYTHONPATH": f"{COPY / 'src'}:{COPY}"}, capture_output=True, text=True, check=False,
    ).stdout.strip()
    print("module under test:", where, flush=True)
    assert where == str(target), "the private copy is not the module under test"

    code, out = pytest([])
    print("control (unchanged copy):", out.strip().splitlines()[-1], flush=True)
    assert code == 0, "the control run does not pass"

    sample = changes[::step]
    refused = 0
    for name, text, old, new in sample:
        target.write_text(original.replace(old, new), encoding="utf-8")
        code, out = pytest(["-x"])
        target.write_text(original, encoding="utf-8")
        failed = re.findall(r"^FAILED (\S+)", out, re.M)
        ok = code != 0 and bool(failed)
        refused += ok
        print(("refused " if ok else "NOT REFUSED ") + name, "->", (failed[0].split("::")[-1][:70] if failed else out.strip().splitlines()[-1]), flush=True)
    print(f"sample: {refused} of {len(sample)} refused by a failing test")
    return 0 if (refused == len(sample) and not problems) else 1


if __name__ == "__main__":
    raise SystemExit(main())
