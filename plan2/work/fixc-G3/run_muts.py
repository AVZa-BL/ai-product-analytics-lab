import json, sys
sys.path.insert(0, ".")
from mut import run
C = "src/analyst_iv_diagnose/cohorts.py"
Q = "src/analyst_iv_diagnose/quality.py"
D = "src/analyst_iv_diagnose/diagnose.py"
TC = ["tests/test_cohorts.py"]
TP = ["tests/test_retention_pipeline.py"]
muts = [
 ("T33", "the older pair's leniency applies to the base window of the run too", C,
  "                    if older and window is windows.base:\n", "                    if older:\n", TC),
 ("T33", "an unread cohort of the older window gives True, not None", C,
  "        return None if unread else True\n", "        return True\n", TC),
 ("T33", "the older pair is never lenient: an absent row fails the sum", C,
  "                    if older and window is windows.base:\n", "                    if False:\n", TC),
 ("T33", "an unread cohort ends the sum at once, hiding a row that does not add up", C,
  "                        unread = True\n                        continue\n", "                        return None\n", TC),
 ("T33", "the older cell always says the size of its window before, partial or not", C,
  "                        None if older and not view.holds(windows.base, age, dim, seg) else base.size\n", "                        base.size\n", TC),
 ("T33", "the older cells are built for any table, also one that starts at the base week", C,
  "    if not any(cell.cohort_start <= windows.before.last for cell in table.cells):\n        return ()\n", "", TC),
 ("T33", "the contrast takes only the span's weeks and never a shorter count", C,
  "    for weeks in range(most, least - 1, -1):", "    for weeks in ([most] if most >= least else []):", TC),
 ("T33", "the contrast asks the weeks from the event for no hole", C,
  "        if view.holds(earlier, age, dim, seg) and view.holds(later, age, dim, seg):", "        if view.holds(earlier, age, dim, seg):", TC),
 ("T33", "the contrast asks the weeks before the event for no hole", C,
  "        if view.holds(earlier, age, dim, seg) and view.holds(later, age, dim, seg):", "        if view.holds(later, age, dim, seg):", TC),
 ("T33", "a window of whole weeks of 7-day cohorts holds only its first cohort", C,
  "                return tuple((start, start + timedelta(days=6)) for start in starts)\n", "                return ((window.first, window.first + timedelta(days=6)),)\n", TC),
 ("T33", "the contrast has no lower bound on the weeks", C,
  "    least = math.ceil(CONTRAST_MIN_DAYS / 7)\n", "    least = 0\n", TC),
 ("T34", "the retention sum failure keeps the breakdown's checkable-with text", Q,
  "            _check(\"parts_sum_to_total\", \"failed\", broken[0], _RETENTION_SUMS)\n            if broken", "            _check(\"parts_sum_to_total\", \"failed\", broken[0])\n            if broken", TP),
 ("T34", "the check with no segment column keeps the breakdown's checkable-with text", Q,
  "return _check(\"parts_sum_to_total\", \"not_checkable\", reason, _RETENTION_COLUMN)", "return _check(\"parts_sum_to_total\", \"not_checkable\", reason)", TP),
 ("T34", "the sums of the window before the base are not read by the check", Q,
  "        for cell in (*retention_cells(table, header, windows), *older_cells(table, header, windows))\n", "        for cell in retention_cells(table, header, windows)\n", TP),
 ("T34", "the run carries no cells of the base against the window before it", D,
  "    cells = retention_cells(table, header, windows) + older_cells(table, header, windows)\n", "    cells = retention_cells(table, header, windows)\n", TP),
]
only = sys.argv[1:] 
out = []
for i, (task, change, f, old, new, tests) in enumerate(muts):
    if only and str(i) not in only:
        continue
    code, lines = run(f, old, new, tests)
    print(i, task, "CAUGHT" if code else "NOT CAUGHT", "|", change, "|", [l[:200] for l in lines][:2], flush=True)
    out.append({"task": task, "change": change, "caught": code != 0, "caught_by": [l for l in lines if l.startswith("FAILED")][:1]})
json.dump(out, open("muts_out.json" if not only else "muts_out_part.json", "w"), indent=1)
