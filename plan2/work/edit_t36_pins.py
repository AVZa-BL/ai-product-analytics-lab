"""Add the 24 pin files to T36: template text (Files, Why, Step 4, Step 6, Limits) and the final.json record."""
import json, pathlib, re, sys

P2 = pathlib.Path(sys.argv[1])
tpl_path = P2 / "sections" / "T36.tpl.md"
tpl = tpl_path.read_text(encoding="utf-8")
pins = sorted(p.name for p in (P2 / "sandbox2/analyst-iv-diagnose/tests").glob("test_pins_*.py"))
assert len(pins) == 24, pins
full = [f"analyst-iv-diagnose/tests/{n}" for n in pins]


def once(old, new):
    global tpl
    assert tpl.count(old) == 1, (tpl.count(old), old[:80])
    tpl = tpl.replace(old, new)


# Files: Create
once("`analyst-iv-diagnose/tests/replays/retention.json`\n- Modify:",
     "`analyst-iv-diagnose/tests/replays/retention.json`, and the 24 pin files "
     + ", ".join(f"`{f}`" for f in full) + "\n- Modify:")

# Why: third paragraph
once("\n**Files.**\n",
     "\nThe task ends with 24 files that hold no new rule: `tests/test_pins_<module>.py` pin, module by module, behaviour that "
     "a run of a tool over the finished package showed no test ran. The run changed the code by rule, a few lines at a time, "
     "and each change that no test refused was read and judged. A change to a result or a format that the code gets right and "
     "no test executed became a test, and so did a change to a boundary, a reference value, a fence, an error category, an "
     "order that is written out or a name that another module reads; the report that follows the mutation table of this "
     "document gives the rule, the counts and what was left without a test. The files are written against the code of this "
     "task, so they pass at once, and Step 4 quotes them.\n\n**Files.**\n")

# Step 4: the pin block before the whole-suite command
once("which also run the scaffold's guard over the new files (nothing here imports Referee, numpy, scipy or yaml, and the only names taken from slice 1 are the ones the guard allows), are the last command; its output is not quoted, since it changes with every task.\n",
     "which also run the scaffold's guard over the new files (nothing here imports Referee, numpy, scipy or yaml, and the only names taken from slice 1 are the ones the guard allows), are the last command, given after the pin files below; its output is not quoted, since it changes with every task.\n"
     "\n**The pin files.** A run of a tool over the finished package (it is reported after the mutation table of this document) "
     "changed the code by rule, and some of the changes were refused by no test although the code is right: a reader could "
     "break that behaviour and the suite would stay green. Each such change was read and judged, and the ones that altered a "
     "result, a format, a boundary, a reference value, a fence, an error category, an order that is written out or a name that "
     "another module reads became the tests below, one file for each module. They use parametrized tests and the helpers of "
     "the ordinary test files (`tests/test_cli.py`, `tests/case_data.py`, `tests/recipes.py` and the like), and no pin file "
     "imports another pin file. They are written after the run and pass at once on the code of Step 3, which is why they have no "
     "red step: a test here that fails shows a difference between this plan and the tree on which they were tried. Each change "
     "that a file pins was put into the code, and the file written for it failed under it; each test of the files fails under at "
     "least one of those changes, and a test that no change reaches was looked for and not found.\n\n"
     + "\n\n".join(f"@@FILE {f}@@" for f in full)
     + "\n\n@@RUN python -m pytest tests/test_pins_*.py -q@@\n\n@@RUN ruff check tests/test_pins_*.py@@\n")

# Step 6: git add list and subject
once(" analyst-iv-diagnose/tests/case/case_numbers.py &&\n  git commit -m \"feat(analyst-iv-diagnose): check the retention words and binding, replay the retention table and delete the stand-in script\"",
     " " + " ".join(full) + " analyst-iv-diagnose/tests/case/case_numbers.py &&\n  git commit -m \"feat(analyst-iv-diagnose): check the retention words and binding, replay the retention table, delete the stand-in script and pin what the mutation run found untested\"")

# Limits
once("- The changes of Step 5 are hand-made and not exhaustive.\n",
     "- The changes of Step 5 are hand-made and not exhaustive.\n"
     "- The pin files were tried against the changes that were named for them and against no others: a different change to the same "
     "line may pass them. They hold what the code does at the points that the run reached, and the run has limits of its own "
     "(a fixed set of operators, at most four changes to a line, changes that only a subprocess runs); the changes that were judged "
     "equivalent, unreachable or a matter of wording have no test, and neither have the record flags and the contract-silent "
     "details that the report lists. No later task changes the code or the tests that they read.\n")
tpl_path.write_text(tpl, encoding="utf-8")

# final.json: exact form
fp = P2 / "final.json"
raw = fp.read_text(encoding="utf-8")
d = json.loads(raw)
assert json.dumps(d, indent=1, ensure_ascii=False) == raw, "final.json round trip"
t = next(x for x in d["tasks"] if x["id"] == "T36")
assert not any("test_pins_" in f for f in t["test_files"])
t["test_files"] += full
lines = sum(len((P2 / "sandbox2/analyst-iv-diagnose/tests" / n).read_text(encoding="utf-8").splitlines()) for n in pins)
t["est_test_lines"] += lines
t["assertions"].append(
    "The 24 files tests/test_pins_<module>.py add 211 tests that pass at once on the code of this task; each of the changes "
    "that they pin fails the file written for it, and each test fails under at least one of them")
t["behaviours_guarded"].append(
    "[211] behaviour that a run of a tool over the finished package showed no test ran (a result, a format, a boundary, a reference "
    "value, a fence, an error category, an order that is written out or a name that another module reads), one file for each module")
fp.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
print("ok", lines, "lines added to est_test_lines; test_files", len(t["test_files"]))
