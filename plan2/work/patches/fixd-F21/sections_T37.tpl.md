## Task T37 — README, the root README row and three shell checks

**Why.** The package has no README, so nothing in its folder says what it is, that it was built and tested offline only and has never called a model, how to install it beside slice 1, what each input flag reads, what stands in for the model in the tests, what a live run sends to the provider and what is not verified; and the root README, which lists the projects of the repository in a table, in the sentence that points to their READMEs and in the first bullet of how the repository is organised, does not name it. This task writes the README (design 12, and design 15 for what is not verified; contract 2.1 and 2.2 for the roles, the flags and the header keys) and puts the project in those three places of the root README. Three of its lists can drift from the code with no test failing: the README's list of the nine names that the package imports from slice 1 (design 3; `tests/test_independence.py` refuses a tenth name in `src` and `tests`, and does not read the README), the methods that the report names and never computes (contract 9.6), and the three places of the root README. A test that read the prose of a README would only repeat it, so the guard is three shell checks of one command each, run here and not committed: each reads one list and fails when the list and its source differ. The risk is low, since no code changes; the whole suite is run last, because `tests/test_independence.py` scans the README for the name of the lab's package.

**Files.**
- Create: `analyst-iv-diagnose/README.md`
- Modify: `README.md`

**Depends on.** T36 (the last task that changes code: the package that the README describes, its command, its exit codes, its report and the tests that it names).

### Step 1 — write the failing tests

This task adds no test file: a test that read the status of a README would only repeat its prose, and nothing in the lists below can be guarded by one that is not a check of the list against its source. The README prints no count of tests, of rule rows or of forms, because nothing reads such a number and it goes stale with the next test; `tests/test_completeness.py` pins the rows and the forms. Each check is one shell command that reads a list and its source and prints what it counted, so that a failure names the difference. The commands are typed once, in Step 2, where they are run.

| Test | Guards | Missed without it |
| --- | --- | --- |
| Check 1: the README lists the names that the code imports | Every line of the README that begins with a module of `analyst_iv` and a colon is read as pairs `module:name`, and every `from analyst_iv… import` in `src` is read the same way (with `ast`); the check prints the two counts and each pair that stands on one side only, and fails unless the sets are equal. The nine names are `__version__` and the eight of `analyst_iv.proposers`. The check reads `src` only, because the test `tests/test_independence.py` already refuses a name beyond the nine in `src` and in `tests`; what it adds is the comparison with the README. | A listed name that the code does not import, or one of the nine that the README leaves out: the README would state a narrower or a wider dependence on slice 1 than the package has. (A tenth import is not missed: the suite refuses it.) |
| Check 2: the README names each method of contract 9.6 | The section of the README under `## Named and never computed`, up to the next heading or the end of the file, is searched for each of the 15 methods of contract 9.6, without regard to case and with the leading article left out; the check prints each method that is missing and the count, and fails unless all 15 stand there. | A method dropped from the list, or the list moved out of its section: a reader would take the report to have done what it only names. |
| Check 3: the root README names the project in three places | `../README.md` is searched for the table row that links the folder and its README, the link to the project's README in the sentence that points to the READMEs, and the first bullet of how the repository is organised, which says that the project builds on `analyst-iv/` only; the check prints each place that is missing and the count, and fails unless all three stand. | A project that is built and left out of the table of the lab, of the sentence that links the READMEs or of the bullet that says what it depends on. |

### Step 2 — run them and watch them fail

**Check 1.**

@@CMD python -I -c "import ast,pathlib,re,sys;r=re.compile(r'analyst_iv(\.\w+)*');code={f'{n.module}:{a.name}' for p in pathlib.Path('src').rglob('*.py') for n in ast.walk(ast.parse(p.read_text())) if isinstance(n,ast.ImportFrom) and r.fullmatch(n.module or '') for a in n.names};f=pathlib.Path('README.md');doc={f'{m}:{n}' for m,names in re.findall(r'^(analyst_iv[\w.]*): ([^\n]+)',f.read_text() if f.exists() else '',re.M) for n in names.split()};print(len(code),'names imported in src,',len(doc),'listed in README.md');[print(x) for x in sorted(code^doc)];sys.exit(code!=doc)" expect-fail@@

@@INCLUDE /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/T37.red.txt lines=1-10@@

**Check 2.**

@@CMD s=$(sed -n '/^## Named and never computed/,/^## /p' README.md 2>/dev/null || true); set -- 'interrupted time series' 'difference in differences' 'synthetic control' 'structural time series (CausalImpact)' 'STL and control charts' 'weekday-matched band with backtest coverage and a 95% label on the usual range' 'step against the weekday baseline with placebo dates' 'Holm and Benjamini-Hochberg' 'annual seasonality and holidays' 'tracking and bot audits' 'break location by install day against calendar day' 'history-based dispersion check for retention' 'last-day-shape check' 'Kaplan-Meier' 'rollback, holdout or ramp'; n=0; for m; do printf '%s\n' "$s" | grep -qiF -- "$m" || { echo "not named: $m"; n=$((n+1)); }; done; echo "$(($#-n)) of $# methods named"; test "$n" -eq 0 expect-fail@@

@@INCLUDE /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/T37.red.txt lines=11-26@@

**Check 3.**

@@CMD n=0; for p in '^| .`analyst-iv-diagnose/`.(analyst-iv-diagnose/) |' '^Start with the lab.*(analyst-iv-diagnose/README.md)' '^- .*`analyst-iv-diagnose/` builds on `analyst-iv/` only'; do grep -q -- "$p" ../README.md || { echo "../README.md lacks: $p"; n=$((n+1)); }; done; echo "$((3-n)) of 3 places name analyst-iv-diagnose in ../README.md"; test "$n" -eq 0 expect-fail@@

@@INCLUDE /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/T37.red.txt lines=27-30@@

This is the right failure. The README does not exist and the root README does not name the project, so each check fails on the list that it reads and counts none of what the README should hold: check 1 counts the nine names that `src` imports and none listed (it reads a missing README as empty, so that it prints the difference and does not stop on a missing file), check 2 finds none of the 15 methods, and check 3 finds none of the three places. A check that failed on a typing error or a missing file would say nothing about the lists.

### Step 3 — write the implementation

The README gives the status first (built and tested offline only, no live run), then how to install beside slice 1 and run (with what stands in for the model in the tests and what a live run sends to the provider: the paragraphs of the brief and the lines of the header, the text of the change log, the segment names and their figures, the closed schemas, and on a repair the previous answer and the problem lines, with the warning not to use it on files that may not be sent there), the flag, the file and the exit code of each input role, what the report holds, what is not verified, the limits, the imported names and the methods that are named and never computed. Two parts are written for the checks to read: the imported names stand in a fenced block of two lines, one module on each line followed by its names, and the 15 methods stand as bullets under `## Named and never computed`, the last section, which runs to the end of the file. The root README gets the project in its three places: a table row, the project's README in the sentence that points to the READMEs, and a clause in the first bullet that says the project builds on `analyst-iv/` only, installed from its folder first.

@@FILE analyst-iv-diagnose/README.md@@

@@PATCH README.md@@

The diff is applied from the root of the repository with `git apply`.

### Step 4 — run the tests and lint and watch them pass

@@RUN python -I -c "import ast,pathlib,re,sys;r=re.compile(r'analyst_iv(\.\w+)*');code={f'{n.module}:{a.name}' for p in pathlib.Path('src').rglob('*.py') for n in ast.walk(ast.parse(p.read_text())) if isinstance(n,ast.ImportFrom) and r.fullmatch(n.module or '') for a in n.names};f=pathlib.Path('README.md');doc={f'{m}:{n}' for m,names in re.findall(r'^(analyst_iv[\w.]*): ([^\n]+)',f.read_text() if f.exists() else '',re.M) for n in names.split()};print(len(code),'names imported in src,',len(doc),'listed in README.md');[print(x) for x in sorted(code^doc)];sys.exit(code!=doc)"@@

@@RUN s=$(sed -n '/^## Named and never computed/,/^## /p' README.md 2>/dev/null || true); set -- 'interrupted time series' 'difference in differences' 'synthetic control' 'structural time series (CausalImpact)' 'STL and control charts' 'weekday-matched band with backtest coverage and a 95% label on the usual range' 'step against the weekday baseline with placebo dates' 'Holm and Benjamini-Hochberg' 'annual seasonality and holidays' 'tracking and bot audits' 'break location by install day against calendar day' 'history-based dispersion check for retention' 'last-day-shape check' 'Kaplan-Meier' 'rollback, holdout or ramp'; n=0; for m; do printf '%s\n' "$s" | grep -qiF -- "$m" || { echo "not named: $m"; n=$((n+1)); }; done; echo "$(($#-n)) of $# methods named"; test "$n" -eq 0@@

@@RUN n=0; for p in '^| .`analyst-iv-diagnose/`.(analyst-iv-diagnose/) |' '^Start with the lab.*(analyst-iv-diagnose/README.md)' '^- .*`analyst-iv-diagnose/` builds on `analyst-iv/` only'; do grep -q -- "$p" ../README.md || { echo "../README.md lacks: $p"; n=$((n+1)); }; done; echo "$((3-n)) of 3 places name analyst-iv-diagnose in ../README.md"; test "$n" -eq 0@@

Each check passes and prints the counts that it compared: 9 names listed and 9 imported, 15 of 15 methods named, 3 of 3 places in the root README. The whole suite and the linter are the last command; they run `tests/test_independence.py` over the new README (it names neither the lab's package nor an import of another project), and the output is not quoted, since it changes with every task.

@@CMD python -m pytest -q && ruff check src tests@@

### Step 5, evidence (a record, not a step)

@@MUTATIONS@@
The changes are to the names that the README lists (one dropped, one added that the code does not import, the module of the eight names changed, the line of `__version__` deleted, a name misspelt, `__version__` listed under the wrong module) and to a copy of `src` (a tenth import, `text_block` no longer imported, a star import, a package imported as a name); to each of the 15 bullets of the named list, deleted one at a time, to the heading of the list renamed, to a method moved out of the list and to a method misspelt; and to the root README (the row, the link and the bullet each deleted, the folder misspelt, the link to a file name in lower case, the bullet naming `referee/` as what the project builds on, the link without its slash).

Two changes are refused by no check. A method written in lower case (`holm and benjamini-hochberg`) still counts as named, on purpose: check 2 compares without regard to case. A status that says the live run happened is read by no check: a test that matched that prose would only repeat the README, and the status is the sentence that a reader must read.

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/README.md README.md &&
  git commit -m "docs(analyst-iv-diagnose): add the README and name the project in the root README"
)
```

**Limits.**
- The live run has not happened and the README says so; no check reads that sentence, so nothing fails if a later change makes it untrue.
- Only three lists of the README are read by a check. Its flags, its exit codes, its descriptions of the report and its account of what a live run sends to the provider are written from the code as it stands and are not compared with it. It prints no count of tests, rule rows or forms; `tests/test_completeness.py` pins the rows and the forms.
- The three checks are not part of the suite: a README that lists a name that the code no longer imports, or leaves out one that it imports, fails check 1 only when someone runs it, and no test fails. A tenth name is another matter: `tests/test_independence.py` refuses it, in `src` and in `tests`, but only as an import statement (not an `importlib` or `__import__` call).
- The figures of the large text brief (about 9 seconds, about 860 MB, a 90 MB `diagnosis.json`, status 5) come from one run on one machine.
- The Word reader was run on hand-built files only, never on a file written by Word.
- The README counts 164 example sentences; the contract's own count is 165, and the one that its tables do not print as a cell was not identified.
- The offline demo of the README was run once as written, on the synthetic case; it is not part of the suite.
