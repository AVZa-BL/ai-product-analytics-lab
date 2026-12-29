"""Hand-made changes of the T34 code: apply one, run the tests, restore, record.

    python mut.py OUT.json            run every change of MUTATIONS
    python mut.py OUT.json id1 id2    run these ids only
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

SB = Path(
    "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763"
    "/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
)
SRC = SB / "src/analyst_iv_diagnose"
MINE = ["tests/test_retention_pipeline.py", "tests/test_rules.py"]
WIDER = [
    "tests/test_computed_table.py", "tests/test_quality.py", "tests/test_gates.py",
    "tests/test_gate_states.py", "tests/test_tables.py", "tests/test_diagnose.py",
    "tests/test_report_sections.py", "tests/test_ratio_pipeline.py", "tests/test_log_pipeline.py",
    "tests/test_lifecycle_pipeline.py", "tests/test_report.py", "tests/test_cli.py",
]  # fmt: skip

# (id, file, old, new, what the change is)
MUTATIONS: list[tuple[str, str, str, str, str]] = [
    ("q1", "quality.py",
     '(("not_yet_observable", "failed"), ("provisional", "not_checkable"))',
     '(("not_yet_observable", "not_checkable"), ("provisional", "failed"))',
     "partial_window of a retention headline: a cell not yet observable is not_checkable and a "
     "provisional one failed (the two swapped)"),
    ("q2", "quality.py",
     "age = header.retention.ages[0] if header.retention else 1\n    due",
     "age = 1\n    due",
     "partial_window reads age 1 and not the headline's first declared age"),
    ("q3", "quality.py",
     'faults.append(f"{name} is repeated at {where}")',
     "pass",
     "rows_complete does not report a repeated retention row"),
    ("q4", "quality.py",
     "ages = header.retention.ages if header.retention else (1, 7, 30)",
     "ages = (1, 7, 30)",
     "rows_complete reads the ages 1, 7 and 30 whatever the header declares"),
    ("q5", "quality.py",
     "if other := next(((a, n) for a, n in later if n != size), None):",
     "if other := None:",
     "rows_complete does not compare the cohort sizes of the ages of one cohort"),
    ("q6", "quality.py",
     "if any(cell.cohort_start <= windows.before.last for cell in table.cells):\n        pairs",
     "if False:\n        pairs",
     "parts_sum_to_total reads the current and base windows only, never the older pair"),
    ("q7", "quality.py",
     'return windows == "every" or (windows == "W1" and win in ("W1", None))',
     'return windows == "every" or (windows == "W1" and win in ("W1",))',
     "an entry with no window (the contrast) is not withheld by a check that withholds W1"),
    ("c1", "computed_table.py",
     'held = (family, keys["stat"]) != _NEVER_HELD and any(',
     "held = any(",
     "the segment_sum flag of a retention is withheld like the other retention entries"),
    ("c2", "computed_table.py",
     'if not (s.age is not None and s.rank.position == "cannot_be_judged")',
     "if True",
     "a retention range that cannot be judged counts as a series look"),
    ("c3", "computed_table.py",
     'if cell.win == "W1" and cell.state == "observable" and cell.newcombe is not None',
     'if cell.state == "observable" and cell.newcombe is not None',
     "the intervals of the older window count as looks"),
    ("c4", "computed_table.py",
     "tuple(c.low > 0 or c.high < 0 for c in computed.contrasts)",
     "tuple(c.high < 0 for c in computed.contrasts)",
     "a contrast is exceeded only when its interval lies below 0"),
    ("c5", "computed_table.py",
     'side = "above" if found.rise else "below"',
     'side = "below"',
     "the installs of a rise are written with the days below the base week"),
    ("c6", "computed_table.py",
     'if ranged.age is not None:\n            keys["age"] = str(ranged.age)',
     "if False:\n            pass",
     "a range written with no age key"),
    ("c7", "computed_table.py",
     "[split for split in computed.ratio if split.age == head],",
     "computed.ratio,",
     "the segment names include the splits of every age"),
    ("c8", "computed_table.py",
     '"interval_level": found.level / 100,',
     '"interval_level": found.level,',
     "the level of a contrast written as 95 and not 0.95"),
    ("d1", "diagnose.py",
     'way: Direction = "fall" if change is not None and change < 0 else "rise"',
     'way: Direction = "rise" if change is not None and change < 0 else "fall"',
     "the installs are looked at in the direction opposite to the headline's change"),
    ("d2", "diagnose.py",
     "if any(cell.cohort_start <= windows.before.last for cell in table.cells):\n        older",
     "if False:\n        older",
     "the cells of the older window are never made"),
    ("d3", "diagnose.py",
     'if head.kind == "additive":\n        found',
     "if True:\n        found",
     "a retention headline gets event contrasts too"),
    ("d4", "diagnose.py",
     "if (key := (cell.cohort_start, cell.dim, cell.seg)) in seen:",
     "if (key := (cell.cohort_start, cell.dim, cell.seg)) in ():",
     "the retention split counts an equal row twice"),
    ("d5", "diagnose.py",
     'if cell_state(cell, header, header.as_of) not in ("observable", "provisional"):',
     "if False:",
     "the retention split counts cells that are not observable"),
    ("d6", "diagnose.py",
     'if table.cohort_grain == "week" and (cell.cohort_start, cell.cohort_end) not in spans:',
     "if False:",
     "the retention split of 7-day cohorts counts cohorts that are none of the three windows"),
    ("d7", "diagnose.py",
     "        except ValueError:\n            assert moved.change_pp is not None",
     "        except KeyError:\n            assert moved.change_pp is not None",
     "a retention range with fewer than two tiles raises instead of being unjudged"),
    ("d8", "diagnose.py",
     "if spec is not None and m.age == spec.ages[0] and m.change_pp is not None",
     "if spec is not None and m.age == spec.ages[-1] and m.change_pp is not None",
     "the premise reads the change of the last declared age and not the first"),
    ("d9", "diagnose.py",
     "if cell.age != age or cell.retained is None:",
     "if cell.age != age:",
     "the retention split takes a blank cell as a row"),
    ("g1", "gates.py",
     'fill={"n_min + 2": str(N_MIN + 2)}',
     'fill={"n_min + 2": str(N_MIN)}',
     "retention_no_history names n_min and not n_min + 2 weeks"),
    ("g2", "gates.py",
     '                and entry.text == "cannot_be_judged"  # a withheld entry has no text\n',
     '                and entry.text != "beyond_all"\n',
     "retention_no_history is given for any range that is not beyond all, a withheld one too"),
    ("g3", "gates.py",
     'unobserved += entry.text in ("not_yet_observable", "provisional")',
     'unobserved += entry.text == "not_yet_observable"',
     "cells_not_observable leaves out the provisional cells"),
    ("g4", "gates.py",
     'if keys["metric"] == header.metric and keys["seg"] == "all" and keys.get("age") == age:',
     'if keys["metric"] == header.metric and keys["seg"] == "all":',
     "the headline's range is read from the range of any age"),
    ("g5", "gates.py",
     'splits.setdefault((keys["dim"], keys.get("age")), {})',
     'splits.setdefault((keys["dim"], None), {})',
     "the splits of the ages of one dimension are merged for the blockers"),
    ("g6", "gates.py",
     'elif keys["stat"] == "segment_sum" and entry.text == "no":',
     'elif keys["stat"] == "segment_sum" and entry.text == "yes":',
     "segment_sum_failed names the dimensions whose rows do add up"),
    ("t1", "tables.py",
     '''if keys["win"] == "W1" and not entry.withheld and "age" not in keys:''',
     '''if keys["win"] == "W1" and not entry.withheld:''',
     "the onset lines take the series of a retention too"),
    ("t2", "tables.py",
     "if ((metric, age) in rates) != rate:",
     "if False:",
     "the movement table puts a rate and a count in one table"),
    ("t3", "tables.py",
     "        if age is not None:  # a retention's split is told by its metric and its age\n"
     "            lines.append(_label(name, age))\n",
     "",
     "a retention split is printed with no line of its metric and age"),
    ("t4", "tables.py",
     'return "n/a"\n    return _withheld(held) if low.withheld or high.withheld',
     'return "n/a"\n    return _withheld(held) if low.withheld and high.withheld',
     "an interval with one withheld end is printed with its figure"),
    ("r1", "report.py",
     '("Installs", installs_table(ledger) if _holds(ledger, "retention") else []),',
     '("Installs", installs_table(ledger)),',
     "the installs section is written for a run with no retention table"),
    ("g7", "gates.py",
     '                and entry.text == "cannot_be_judged"  # a withheld entry has no text\n',
     '                and entry.text != "cannot_be_judged"\n',
     "retention_no_history is given for a range that can be judged and not for one that cannot"),
    ("g8", "gates.py",
     'unobserved += entry.text in ("not_yet_observable", "provisional")',
     "unobserved += 1",
     "cells_not_observable counts every cell of the table, observable or not"),
    ("q9", "quality.py",
     'if header.headline == "retention":\n        return _cells_complete',
     "if True:\n        return _cells_complete",
     "the partial_window of an additive headline reads the retention table"),
    ("cl1", "cli.py",
     '"retention": "CSV, long form: cohort_start',
     '"retention_file": "CSV, long form: cohort_start',
     "the command has no --retention flag"),
    ("e1", "diagnose.py",
     'if age in early and not (header.headline == "retention" and age == spec.ages[0]):',
     "if False:",
     "an age whose cells are not yet observable is compared from the cohorts that are there"),
    ("e2", "diagnose.py",
     'if age in early and not (header.headline == "retention" and age == spec.ages[0]):',
     "if age in early:",
     "the headline age of a retention run is left out when its cells are not yet observable"),
    ("x1", "diagnose.py",
     'if absent := [f"D{age}" for age in header.retention.ages if age not in held]:',
     'if (absent := [f"D{age}" for age in header.retention.ages if age not in held]) and False:',
     "a declared age that the file holds no row of is read as a table with unreached cells"),
]


def run(files: list[str]) -> tuple[bool, str]:
    """Whether a test failed, and the first failing id."""
    env = os.environ | {"PYTEST_ADDOPTS": "-p no:cacheprovider", "RUFF_NO_CACHE": "true"}
    done = subprocess.run(
        [".venv/bin/python", "-m", "pytest", *files, "-q", "-x", "--tb=no", "-rf"],
        cwd=SB, env=env, capture_output=True, text=True, timeout=900,
    )  # fmt: skip
    for line in done.stdout.splitlines():
        if line.startswith("FAILED "):
            return True, line.removeprefix("FAILED ").split(" - ")[0]
    if done.returncode not in (0, 1):
        return True, f"pytest stopped with {done.returncode}: " + done.stdout[-200:]
    return False, ""


def main() -> None:
    out = Path(sys.argv[1])
    only = set(sys.argv[2:])
    results = json.loads(out.read_text()) if out.exists() else []
    seen = {r["id"] for r in results}
    for ident, name, old, new, what in MUTATIONS:
        if (only and ident not in only) or ident in seen:
            continue
        path = SRC / name
        original = path.read_text()
        assert original.count(old) == 1, (ident, original.count(old))
        path.write_text(original.replace(old, new))
        try:
            caught, by = run(MINE)
            wider = ""
            if not caught:
                caught_wide, wide_by = run(WIDER)
                wider = wide_by if caught_wide else "none of the wider tests"
        finally:
            path.write_text(original)
        results.append(
            {"id": ident, "file": name, "change": what, "caught": caught,
             "caught_by": by if caught else wider, "caught_by_mine": caught}
        )  # fmt: skip
        out.write_text(json.dumps(results, indent=1) + "\n")
        print(ident, "caught" if caught else f"NOT CAUGHT by mine; wider: {wider}", by, flush=True)


if __name__ == "__main__":
    main()
