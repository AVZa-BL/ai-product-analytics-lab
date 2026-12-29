from pathlib import Path
import re

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
cmd = {}
for n in ("c1", "c2", "c3"):
    t = (P / f"work/T37/checks/{n}.sh").read_text()
    assert t.endswith("\n") and t.count("\n") == 1 and "@@" not in t, n
    cmd[n] = t.strip()
RED = P / "sections/T37.red.txt"
lines = {"c1": "1-10", "c2": "11-26", "c3": "27-30"}
assert len(RED.read_text().splitlines()) == 30

mut_para = (
    "The changes are to the names that the README lists (one dropped, one added that the code does not import, the module of "
    "the eight names changed, the line of `__version__` deleted, a name misspelt, `__version__` listed under the wrong module) "
    "and to a copy of `src` (a tenth import, `text_block` no longer imported, a star import, a package imported as a name); "
    "to each of the 15 bullets of the named list, deleted one at a time, to the heading of the list renamed, to a method moved "
    "out of the list and to a method misspelt; and to the root README (the row, the link and the bullet each deleted, the folder "
    "misspelt, the link to a file name in lower case, the bullet naming `referee/` as what the project builds on, the link "
    "without its slash)."
)
assert len(mut_para.split()) <= 150, len(mut_para.split())
unc_para = (
    "Three changes are refused by no check. A method written in lower case (`holm and benjamini-hochberg`) still counts as "
    "named, on purpose: check 2 compares without regard to case. A status that says the live run happened, and a wrong count "
    "of tests, are read by no check: a test that matched that prose would only repeat the README, and the status is the "
    "sentence that a reader must read."
)

out = []
w = out.append
w("## Task T37 — README, the root README row and three shell checks")
w("")
w("**Why.** The package has no README, so nothing in its folder says what it is, that it was built and tested offline only and has never called a model, "
  "how to install it beside slice 1, what each input flag reads, what stands in for the model in the tests, what the tests guard and what is not verified; "
  "and the root README, which lists the projects of the repository in a table, in the sentence that points to their READMEs and in the first bullet of how "
  "the repository is organised, does not name it. This task writes the README (design 12, and design 15 for what is not verified; contract 2.1 and 2.2 for "
  "the roles, the flags and the header keys) and puts the project in those three places of the root README. Three of its lists can drift from the code with no "
  "test failing: the nine names that the package imports from slice 1 (design 3), the methods that the report names and never computes (contract 9.6), and "
  "the three places of the root README. A test that read the prose of a README would only repeat it, so the guard is three shell checks of one command each, "
  "run here and not committed: each reads one list and fails when the list and its source differ. The risk is low, since no code changes; the whole suite "
  "is run last, because `tests/test_independence.py` scans the README for the name of the lab's package.")
w("")
w("**Files.**")
w("- Create: `analyst-iv-diagnose/README.md`")
w("- Modify: `README.md`")
w("")
w("**Depends on.** T36 (the last task that changes code: the package that the README describes, its command, its exit codes, its report and the tests that it names).")
w("")
w("### Step 1 — write the failing tests")
w("")
w("This task adds no test file: a test that read the counts or the status of a README would only repeat its prose, and nothing in the lists below can be guarded "
  "by one that is not a check of the list against its source. Each check is one shell command that reads a list and its source and prints what it counted, so "
  "that a failure names the difference. The commands are typed once, in Step 2, where they are run.")
w("")
w("| Test | Guards | Missed without it |")
w("| --- | --- | --- |")
w("| Check 1: the README lists the names that the code imports | Every line of the README that begins with a module of `analyst_iv` and a colon is read as pairs `module:name`, and every `from analyst_iv… import` in `src` is read the same way (with `ast`); the check prints the two counts and each pair that stands on one side only, and fails unless the sets are equal. The nine names are `__version__` and the eight of `analyst_iv.proposers`. | A tenth import that the README does not list, or a listed name that the code does not import: the README would state a narrower or a wider dependence on slice 1 than the package has. |")
w("| Check 2: the README names each method of contract 9.6 | The section of the README under `## Named and never computed`, up to the next heading, is searched for each of the 15 methods of contract 9.6, without regard to case and with the leading article left out; the check prints each method that is missing and the count, and fails unless all 15 stand there. | A method dropped from the list, or the list moved out of its section: a reader would take the report to have done what it only names. |")
w("| Check 3: the root README names the project in three places | `../README.md` is searched for the table row that links the folder and its README, the link to the project's README in the sentence that points to the READMEs, and the first bullet of how the repository is organised, which says that the project builds on `analyst-iv/` only; the check prints each place that is missing and the count, and fails unless all three stand. | A project that is built and left out of the table of the lab, of the sentence that links the READMEs or of the bullet that says what it depends on. |")
w("")
w("### Step 2 — run them and watch them fail")
w("")
for n, label in (("c1", "Check 1."), ("c2", "Check 2."), ("c3", "Check 3.")):
    w(f"**{label}**")
    w("")
    w(f"@@CMD {cmd[n]} expect-fail@@")
    w("")
    w(f"@@INCLUDE {RED} lines={lines[n]}@@")
    w("")
w("This is the right failure. The README does not exist and the root README does not name the project, so each check fails on the list that it reads and "
  "counts none of what the README should hold: check 1 counts the nine names that `src` imports and none listed (it reads a missing README as empty, so that it "
  "prints the difference and does not stop on a missing file), check 2 finds none of the 15 methods, and check 3 finds none of the three places. A check that "
  "failed on a typing error or a missing file would say nothing about the lists.")
w("")
w("### Step 3 — write the implementation")
w("")
w("The README gives the status first (built and tested offline only, no live run), then how to install beside slice 1 and run, the flag, the file and the exit code of "
  "each input role, what the report holds, what stands in for the model in each test file, what the tests guard, what is not verified, the limits, the imported "
  "names, the methods that are named and never computed, and the decisions of the owner as a table that stands alone. Two parts are written for the checks to read: "
  "the imported names stand in a fenced block of two lines, one module on each line followed by its names, and the 15 methods stand as bullets under "
  "`## Named and never computed`, which ends at the next heading. The root README gets the project in its three places: a table row, the project's README in "
  "the sentence that points to the READMEs, and a clause in the first bullet that says the project builds on `analyst-iv/` only, installed from its folder first.")
w("")
w("@@FILE analyst-iv-diagnose/README.md@@")
w("")
w("@@PATCH README.md@@")
w("")
w("The diff is applied from the root of the repository with `git apply`.")
w("")
w("### Step 4 — run the tests and lint and watch them pass")
w("")
for n in ("c1", "c2", "c3"):
    w(f"@@RUN {cmd[n]}@@")
    w("")
w("Each check passes and prints the counts that it compared: 9 names listed and 9 imported, 15 of 15 methods named, 3 of 3 places in the root README. The whole "
  "suite and the linter are the last command; they run `tests/test_independence.py` over the new README (it names neither the lab's package nor an import of "
  "another project), and the output is not quoted, since it changes with every task.")
w("")
w("@@CMD python -m pytest -q && ruff check src tests@@")
w("")
w("### Step 5, evidence (a record, not a step)")
w("")
w("@@MUTATIONS@@")
w(mut_para)
w("")
w(unc_para)
w("")
w("### Step 6 — commit")
w("")
w("```bash")
w("(")
w('  cd "$(git rev-parse --show-toplevel)" &&')
w("  git add analyst-iv-diagnose/README.md README.md &&")
w('  git commit -m "docs(analyst-iv-diagnose): add the README and name the project in the root README"')
w(")")
w("```")
w("")
w("**Limits.**")
w("- The live run has not happened and the README says so; no check reads that sentence, so nothing fails if a later change makes it untrue.")
w("- Only three lists of the README are read by a check. Its counts (4,136 tests, 209 rows, 487 forms), its flags, its exit codes and its descriptions of the report are written from the code and the tests as they stand and are not compared with them; the counts of rows and forms are pinned by `tests/test_completeness.py`, the README's copy of them is not.")
w("- The three checks are not part of the suite: a later import of a tenth name from slice 1 fails check 1 only when someone runs it, and no test fails.")
w("- The figures of the large text brief (about 9 seconds, about 860 MB, a 90 MB `diagnosis.json`, status 5) come from one run on one machine.")
w("- The Word reader was run on hand-built files only, never on a file written by Word.")
w("- The README counts 164 example sentences; the contract's own count is 165, and the one that its tables do not print as a cell was not identified.")
w("- The offline demo of the README was run once as written, on the synthetic case; it is not part of the suite.")

Path(P / "sections/T37.tpl.md").write_text("\n".join(out) + "\n")
print(len("\n".join(out)))
