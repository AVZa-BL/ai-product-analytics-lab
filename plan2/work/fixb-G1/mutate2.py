"""Mutation check of the G1 fix: apply one change at a time, run the tests, restore.
usage: mutate.py (run from the project folder with the venv python)"""
import json
import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path.cwd()
W = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixb-G1")
EV = "src/analyst_iv_diagnose/events.py"
HY = "src/analyst_iv_diagnose/hypotheses.py"
MUTANTS = [
    ("T26", EV, "a share at exactly the floor is withheld",
     'withheld = moved == "cannot_say" or abs(delta_in) < SHARE_FLOOR * abs(delta)',
     'withheld = moved == "cannot_say" or abs(delta_in) <= SHARE_FLOOR * abs(delta)',
     ["tests/test_events.py"]),
    ("T26", EV, "no share is withheld under the floor",
     'withheld = moved == "cannot_say" or abs(delta_in) < SHARE_FLOOR * abs(delta)',
     'withheld = moved == "cannot_say"',
     ["tests/test_events.py"]),
    ("T26", EV, "the cells outside the scope are read as inside",
     "if all(pairs.get(name) == value for name, value in event.scope.pairs)",
     "if all(pairs.get(name) != value for name, value in event.scope.pairs)",
     ["tests/test_events.py"]),
    ("T26", EV, "an event whose scope matches no cell is related",
     "        if not inside:\n            continue\n", "",
     ["tests/test_events.py"]),
    ("T26", EV, "the gross movement is the scope's alone",
     "gross = abs(delta_in) + abs(delta - delta_in)", "gross = abs(delta_in)",
     ["tests/test_events.py"]),
]


def run(tests):
    r = subprocess.run(
        [str(PROJECT / ".venv/bin/python"), "-m", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider", "-x", *tests],
        capture_output=True, text=True, cwd=PROJECT,
        env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "RUFF_NO_CACHE": "true"},
    )
    failed = re.findall(r"^FAILED (\S+)", r.stdout, re.M)
    return r.returncode, failed, r.stdout.strip().splitlines()[-1]


out = []
ONLY = sys.argv[1:]
for task, rel, change, old, new, tests in MUTANTS:
    if ONLY and not any(o in change for o in ONLY):
        continue
    path = PROJECT / rel
    original = path.read_text()
    assert original.count(old) == 1, (change, original.count(old))
    path.write_text(original.replace(old, new))
    try:
        code, failed, last = run(tests)
    finally:
        path.write_text(original)
    entry = {"task": task, "change": change, "caught": code != 0,
             "caught_by": failed[0].split("::", 1)[1] if failed else "", "last": last}
    out.append(entry)
    print(json.dumps(entry), flush=True)
(W / ("mutations.only.json" if ONLY else "mutations.run.json")).write_text(json.dumps(out, indent=1))
