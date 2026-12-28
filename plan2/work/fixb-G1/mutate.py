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
    ("T26", EV, "the gross floor no longer withholds the share (withheld only for a net change of 0, as before)",
     'withheld = moved == "cannot_say" or abs(delta_in)', 'withheld = delta == 0 or abs(delta_in)',
     ["tests/test_events.py"]),
    ("T26", EV, "only a share that cannot be judged or is under the floor is withheld: the cannot_say test widened to any scope that did not move (`moved != \"yes\"`)",
     'withheld = moved == "cannot_say" or abs(delta_in)', 'withheld = moved != "yes" or abs(delta_in)',
     ["tests/test_events.py"]),
    ("T26", EV, "the share floor dropped: only cannot_say withholds a share",
     'withheld = moved == "cannot_say" or abs(delta_in) < SHARE_FLOOR * abs(delta)', 'withheld = moved == "cannot_say"',
     ["tests/test_events.py"]),
    ("T26", EV, "an event whose scope matches no cell keeps a relation (the check `if not inside` removed)",
     "        if not inside:\n            continue\n", "",
     ["tests/test_events.py"]),
    ("T26", EV, "a scope is dropped only when one of its values is in no cell, not when no one cell holds all of them",
     "        if not inside:\n            continue\n",
     "        if any(all(pairs.get(n) != v for pairs, _, _ in cells) for n, v in event.scope.pairs):\n            continue\n",
     ["tests/test_events.py"]),
    ("T26", EV, "a scope value is matched without its case (`ios` reads as `iOS`)",
     "if all(pairs.get(name) == value for name, value in event.scope.pairs)",
     "if all(str(pairs.get(name)).lower() == value.lower() for name, value in event.scope.pairs)",
     ["tests/test_events.py"]),
    ("T32", HY, "a share above the share of the base reads as the same sign whether or not the scope moved (the `moved` condition removed)",
     "elif moved and base is not None and percent > Fraction(base.text):", "elif base is not None and percent > Fraction(base.text):",
     ["tests/test_gate_states.py", "tests/test_hypotheses.py"]),
    ("T32", HY, "an event's scope counts as moved unless it cannot say (`yes` or `no` both read as moved)",
     'moved = reading is not None and reading.text == "yes"', 'moved = reading is not None and reading.text != "cannot_say"',
     ["tests/test_gate_states.py", "tests/test_hypotheses.py"]),
    ("T32", HY, "an event's scope counts as moved unless it did not (`yes` or `cannot_say` both read as moved)",
     'moved = reading is not None and reading.text == "yes"', 'moved = reading is not None and reading.text != "no"',
     ["tests/test_gate_states.py", "tests/test_hypotheses.py"]),
    ("T32", HY, "an event's fit is read as moved without reading `scope_moved`",
     'moved = reading is not None and reading.text == "yes"', "moved = True",
     ["tests/test_gate_states.py", "tests/test_hypotheses.py"]),
    ("T32", HY, "a segment, which has no `scope_moved`, is read as not moved",
     "moved = True  # a segment has no scope_moved", "moved = False  # a segment has no scope_moved",
     ["tests/test_gate_states.py", "tests/test_hypotheses.py"]),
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
