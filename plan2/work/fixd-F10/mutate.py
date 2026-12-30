"""Apply one mutation to the sandbox, run the tests of the group, restore the file."""
import json, shutil, subprocess, sys
from pathlib import Path

PLAN = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = PLAN / "sandbox2/analyst-iv-diagnose"
AFTER = PLAN / "work/patches/fixd-F10/after"
MUT = [
    ("M1", "quality.py", "        if not first <= day <= last\n", "        if False\n",
     "no day outside the table's first and last period is a hole"),
    ("M2", "quality.py", '    wanted = (("base window", windows.base), ("current window", windows.current))\n',
     '    wanted = (("current window", windows.current),)\n', "only the current window must be reached"),
    ("M3", "quality.py", "            if day > last\n", "            if day < last\n", "after and before swapped in the reason"),
    ("M4", "quality.py", "    return (window.first,) if window.week_label() else ()\n", "    return ()\n",
     "a week-grain table is never asked to reach a window"),
    ("M5", "quality.py", "    count = gaps + len(short) + repeats + absent + len(untrue)\n",
     "    count = gaps + repeats + absent + len(untrue)\n", "the unreached days are not counted"),
    ("M6", "quality.py", "    lacking = due - {(cell.cohort_start, cell.cohort_end) for cell in held}\n",
     "    lacking: set = set()\n", "a cohort with no row is not read as a blank cell by partial_window"),
    ("M7", "quality.py", "        if cell.absent_row\n", "        if False\n", "an absent row is worded as a sum that differs"),
    ("M8", "cohorts.py", "        if not (view.sized(windows.base, dim, seg) and view.sized(windows.current, dim, seg)):\n",
     "        if False:\n", "installs: a cohort with no row is 0 installs again"),
    ("M9", "cohorts.py", "                        current.size if view.sized(windows.current, dim, seg) else None\n",
     "                        current.size\n", "cells: the size of a window with an absent cohort is the sum of the rest"),
    ("M10", "cohorts.py", "                cohort_size=self.sizes.get((start, end, dim, seg), 0),  # a row of another age\n",
     "                cohort_size=0,\n", "a cell that has no row at this age has size 0"),
    ("M11", "cohorts.py", '                for row_dim, seg in ((None, "all"), *((dim, value) for value in values)):\n',
     '                for row_dim, seg in ((dim, value) for value in values):\n', "the all row is not looked for"),
    ("M12", "cohorts.py", "        return all((*cohort, dim, seg) in self.sizes for cohort in self.cohorts(window))\n",
     "        return all((*cohort, 1, dim, seg) in self.rows for cohort in self.cohorts(window))\n",
     "a size is said only from a row at the headline age"),
    ("M13", "cohorts.py", "            if older and window is windows.base:\n                continue\n            for start, end in self.cohorts(window):\n                for row_dim",
     "            for start, end in self.cohorts(window):\n                for row_dim", "first_absent reads the window before of the older pair"),
]
which = sys.argv[1]
EXTRA = sys.argv[2:]
mut = next(m for m in MUT if m[0] == which)
name, rel, old, new, what = mut
path = SB / "src/analyst_iv_diagnose" / rel
text = path.read_text()
assert text.count(old) == 1, (which, text.count(old))
path.write_text(text.replace(old, new))
try:
    run = subprocess.run(
        [str(SB / ".venv/bin/python"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
         *(EXTRA or ["-x", "tests/test_quality.py", "tests/test_cohorts.py", "tests/test_diagnose.py", "tests/test_retention_pipeline.py"])],
        cwd=SB, capture_output=True, text=True,
    )
finally:
    shutil.copy(AFTER / rel, path)
tail = run.stdout.strip().splitlines()
failed = [l for l in tail if l.startswith("FAILED")]
print(json.dumps({"id": which, "what": what, "caught": run.returncode != 0,
                  "first_failure": failed[0].split(" - ")[0] if failed else None, "summary": tail[-1]}))
