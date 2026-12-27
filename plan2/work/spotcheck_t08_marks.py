"""Which marks of `_MARKS` and which markers of `_LEAD` does tests/test_tables.py guard one by one? (private copy)

The hand-made changes of T08 leave out only three of the ten marks (`|`, `~`, the backslash) and change two of the three
block markers. For each of the other marks and for the heading marker, the change is made on a private copy of the
sandbox and tests/test_tables.py is run; a change that no test refuses is reported. Nothing in the sandbox is edited.
usage: python3 spotcheck_t08_marks.py        (output to be kept outside work/spot-t08marks, which it wipes)
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
SANDBOX = P2 / "sandbox" / "analyst-iv-diagnose"
COPY = P2 / "work" / "spot-t08marks" / "project"
TARGET = "src/analyst_iv_diagnose/tables.py"
TESTS = "tests/test_tables.py"
MARKS_OLD = 'r"[\\\\`*~\\[\\]<>|&]|(?<![^\\W_])_|_(?![^\\W_])")'
LEAD_OLD = 'r"^(?:#{1,6}(?=\\s|$)|[-+](?=[\\s-]|$)|\\d{1,9}[.)](?=\\s|$))")'

# (name, old, new): a mark left out of the set, or the heading marker left out of the block markers
CHANGES = [
    ("mark-backtick", MARKS_OLD, MARKS_OLD.replace("[\\\\`*~", "[\\\\*~")),
    ("mark-asterisk", MARKS_OLD, MARKS_OLD.replace("`*~", "`~")),
    ("mark-open-bracket", MARKS_OLD, MARKS_OLD.replace("~\\[\\]", "~\\]")),
    ("mark-close-bracket", MARKS_OLD, MARKS_OLD.replace("~\\[\\]", "~\\[")),
    ("mark-less-than", MARKS_OLD, MARKS_OLD.replace("<>|", ">|")),
    ("mark-greater-than", MARKS_OLD, MARKS_OLD.replace("<>|", "<|")),
    ("mark-ampersand", MARKS_OLD, MARKS_OLD.replace("|&]", "|]")),
    ("lead-no-heading", LEAD_OLD, LEAD_OLD.replace("#{1,6}(?=\\s|$)|", "")),
]


def pytest() -> tuple[int, str]:
    env = {**os.environ, "PYTHONPATH": f"{COPY / 'src'}:{COPY}", "PYTEST_ADDOPTS": "-p no:cacheprovider",
           "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run(
        [str(SANDBOX / ".venv/bin/python"), "-m", "pytest", TESTS, "-q", "--tb=no", "-rf", "-x"],
        cwd=COPY, env=env, capture_output=True, text=True, timeout=900, check=False,
    )
    return done.returncode, done.stdout + done.stderr


def main() -> int:
    original = (SANDBOX / TARGET).read_text(encoding="utf-8")
    if COPY.parent.exists():
        shutil.rmtree(COPY.parent)
    COPY.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache")
    shutil.copytree(SANDBOX / "src", COPY / "src", ignore=ignore)
    shutil.copytree(SANDBOX / "tests", COPY / "tests", ignore=ignore)
    shutil.copy(SANDBOX / "pyproject.toml", COPY / "pyproject.toml")
    # the case files that the tests read come from the sandbox's own generator output: slice 1 sits beside the copy
    link = COPY.parent / "analyst-iv"
    if not link.exists():
        link.symlink_to(P2 / "sandbox" / "analyst-iv")
    target = COPY / TARGET
    code, out = pytest()
    print("control:", out.strip().splitlines()[-1], flush=True)
    assert code == 0, "the control run does not pass"
    missed = 0
    for name, old, new in CHANGES:
        found = original.count(old)
        if found != 1 or old == new:
            print(f"STATIC  {name}: found {found} time(s), no-op {old == new}")
            missed += 1
            continue
        target.write_text(original.replace(old, new), encoding="utf-8")
        code, out = pytest()
        target.write_text(original, encoding="utf-8")
        failed = re.findall(r"^FAILED (\S+)", out, re.M)
        ok = code != 0 and bool(failed)
        missed += not ok
        print(("refused " if ok else "NOT REFUSED ") + name, "->", failed[0].split("::")[-1][:90] if failed else out.strip().splitlines()[-1], flush=True)
    print(f"{len(CHANGES) - missed} of {len(CHANGES)} refused")
    return 0 if not missed else 1


if __name__ == "__main__":
    sys.exit(main())
