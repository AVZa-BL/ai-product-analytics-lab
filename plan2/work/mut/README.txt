mutate_run.py - mutation testing for the sandbox package, standard library + `coverage`
=======================================================================================

WHAT IT DOES
  It changes the source of the package one small step at a time (a "mutant": == to !=, a constant
  plus one, a call removed, ...) and runs only the test functions that execute the changed line.
  A mutant that makes a test fail is "killed"; one that no selected test notices "survived" and is
  either equivalent (the program behaves the same) or a gap in the tests. Nothing in the project is
  ever modified: each worker has a private copy of src/, tests/, pyproject.toml (and README.md,
  docs/, examples/ when present: test_independence.py reads them).

  Three things to know before you read a result:
  1. "survived" means: none of the SELECTED tests noticed it. Tests that only consume a value built
     elsewhere (a fixture, a module constant, a cached helper) are not selected. Before you
     classify a survivor as equivalent or a gap, confirm it: `--confirm` runs the whole suite
     against it. survivors.md says for each survivor whether that has been done.
  2. A test function that fails when run alone on the unmutated code (it needs another test
     first) cannot judge a mutant. It is left out, and a mutant that only the others survive is not
     a survivor but "unjudged" (an error row): `--confirm` settles it too.
  3. "timeout" is reported only when the same tests, unmutated, finish well inside the limit.

WHERE THINGS ARE (all under work/mut)
  mutate_run.py        the tool (one file)
  pylib/               `coverage` 7.18.1, installed with
                         uv pip install --python <baseline2 python> --target pylib coverage
                       because baseline2's venv has no pip. It is put on PYTHONPATH only for the
                       baseline run; no venv was touched.
  run/                 default --work folder: copies, baseline, results (see OUTPUT)
  selftest/            the toy projects and the tests of the tool
  repro/sab/run_sab.py puts one defect at a time into a copy of the tool and runs the self-test on
                       it: 21 defects (no restore, no guard, no pragma, no fails-alone exclusion, no
                       one-time cost, signals handled late, no stop check, no timeout control, a
                       list that writes, a confirm that leaves tests out, ...), all caught; the
                       list and the test that caught each is in repro/sab/results.txt
  repro/               the first version of the tool and the scripts that reproduced the defects
                       found in review (kept for the record; nothing needs them)

THE INTERPRETER
  Run the tool with the sandbox's python (Python 3.12): the tool checks that a mutant still
  compiles with its own interpreter, and refuses to start if the test interpreter has another
  minor version. Always set PYTHONDONTWRITEBYTECODE=1 so that nothing is written below the sandbox.

    SB=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose
    M=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut
    cd $M
    export PYTHONDONTWRITEBYTECODE=1
    PY=$SB/.venv/bin/python

COMMANDS
  list (count mutants per module and operator, run nothing, WRITE NOTHING, not even the work
  folder; the 'uncovered' column appears when a baseline for the current sources exists;
  --show-dropped prints every mutant the caps left out):
    $PY mutate_run.py --list
    $PY mutate_run.py --list --modules periods.py,vocab.py --show-dropped

  baseline only. Three passes, each reused afterwards while src/, tests/ and the Python version
  are unchanged: the suite under `coverage run` (395 s here), the suite once more plain (177 s),
  and every test function ALONE in a fresh pytest process, 4 at a time (the alone-runs, 36 min
  here, saved per function so that a stop continues where it was):
    $PY mutate_run.py --baseline --workers 4

  dry run on one module with 2 workers (the first run of a work folder makes the baseline too):
    $PY mutate_run.py --modules analyst_iv_diagnose/periods.py --workers 2 --fresh

  confirm: the whole suite, in its own order, against every survivor and every unjudged mutant that
  is not confirmed yet (one suite run each, about 3 min; --modules limits which; it can be
  stopped and repeated, it skips what is confirmed):
    $PY mutate_run.py --confirm --workers 2

  estimate of a full run (about 1 minute, writes nothing). Two bounds that hold whatever the tests
  do (every mutant survives / every mutant is killed by the first test it runs; the upper one counts
  no timeout) and, only from a random sample, a central value with a 95% range measured on it. A
  sample over all modules for that: `--max-per-module 6` (about 17 minutes with 4 workers, 41
  modules). See "THE ESTIMATE":
    $PY mutate_run.py --estimate

  full run with 4 workers (the same --work folder: the baseline is reused and, with --resume, the
  mutants already in results.jsonl are skipped):
    nohup $PY mutate_run.py --workers 4 --resume > run/full.log 2>&1 &
    nohup $PY mutate_run.py --confirm --workers 4 > run/confirm.log 2>&1 &    # afterwards

  resume after a stop (Ctrl-C, kill, reboot):    $PY mutate_run.py --workers 4 --resume
  start again, old results moved aside:          $PY mutate_run.py --workers 4 --fresh
  self-test (about 100 seconds, 49 tests):
    $PY -m pytest -p no:cacheprovider -q selftest/test_selftest.py

OPTIONS
  --project DIR        project root with src/ and tests/ (default: the sandbox)
  --python EXE         interpreter for the tests (default DIR/.venv/bin/python)
  --package NAME       the package under src/ (default: the only one)
  --work DIR           copies, baseline and results (default work/mut/run)
  --modules A,B        only modules whose path (below src/) contains one of these strings; with
                       --confirm: only survivors of those modules
  --max-per-module N   keep a seeded random sample of N mutants per module (the rest are listed
                       in dropped.jsonl with the reason)
  --per-line 4         at most 4 mutants on a source line, different operators first, seeded
  --seed 0             seed of both samples; the same seed gives the same mutants and ids
  --workers 4          private copies and parallel pytest runs (also the alone-runs)
  --timeout-factor 5   limit of a run = max(--timeout-min, factor x the estimated seconds of the
  --timeout-min 20     selected tests in a fresh process); see TIMEOUTS
  --alone-timeout 600  seconds a test function may take alone in the baseline; one that needs more
                       counts as failing alone
  --import-rule wide   wide (default): a line that also ran outside a test function (import time,
                       fixtures) selects the tests of the whole file; strict: the design's literal
                       rule, only lines that no test function covers do
  --copy PATH          one more file or folder of the project that the tests read
  --show-dropped       with --list: print every dropped mutant
  --list / --estimate / --baseline / --confirm / --resume / --fresh / --rebaseline   see COMMANDS

HOW A MUTANT IS RUN
  1. The baseline (once): the whole suite under `coverage run` with dynamic_context =
     test_function gives, for each line of src, the test functions that executed it. A second,
     plain pass gives the seconds of every test function. Both passes must pass or the tool stops.
     The alone-runs give the seconds of a fresh process per test function, and the functions that
     fail alone. Why they are needed: the suite pass charges a one-time cost (here a
     functools.cache that builds the case files with two subprocesses, 17 to 25 s) to the first test
     that needs it and nothing to the others, so the suite seconds say nothing about how long a
     subset takes in a process of its own. A mutant run is such a process.
  2. A mutant is applied as a text edit of the original (never ast.unparse, so line numbers hold)
     and must compile, else it is `stillborn`.
  3. The test functions of the mutated lines are selected (a node id such as
     tests/test_x.py::Class::test_f selects every parametrized row). Those that fail alone are
     left out. Those in a test file named like the module run first; in each group the one with
     the quickest fresh process first, so that a test that must build the case data comes after the
     ones that need nothing. Run, in the worker's copy:
       python -m pytest -p no:cacheprovider -p mut_plugin -x -q -o addopts= --basetemp=... <ids>
     with PYTHONPATH=<worker>/src:<plugin folder> in front (the editable-install .pth files come
     after), PYTHONDONTWRITEBYTECODE=1, PYTHONHASHSEED=0. A guard imports the package in every
     worker before its first run and stops if package.__file__ is not the worker's copy.
  4. The file is restored and compared with the original after every run; all of src/ is compared
     too. A difference stops the worker. SIGINT/SIGTERM/SIGHUP, an exception and normal exit all
     restore every worker's files; at the next start a copy that differs from the project (after
     a kill -9) is repaired and said so. A signal is honoured in every phase, the baseline
     included: the running pytest is killed, no new one is started (the first version let the
     run that followed a killed one go on to its end).
  5. Repeats, each recorded in the row. (a) Exit 2 or 4 with "ERROR collecting <test file>": a test
     file that imports src at module level cannot even be collected under some mutants, and that
     hides every other selected test. pytest names one such file per run, so the run is repeated
     without the named files until none is named (`rerun_without` lists them all; each repeat costs
     about a second or three); if the rest then passes, the row is an `error` ("collection-only"),
     not a survivor, because only an import error noticed the mutant. (b) A timeout: see TIMEOUTS.

TIMEOUTS
  The limit of a run is max(--timeout-min, --timeout-factor x full(S)) where full(S) is the
  estimate of the seconds that the unmutated selected tests S need in one fresh process:
      fixed cost of one pytest run (the quickest alone-run)
    + the suite seconds of the functions of S
    + the largest one-time cost among them (alone-run seconds - fixed cost - suite seconds)
  Two different caches would need two one-time costs; the factor absorbs that. The row keeps
  `expected_s` (full(S)) and `timeout_s` (the limit). A run that hits the limit is not yet a
  timeout. The same tests are run once more on the unmutated code (the "control", at most 4 x the
  limit): if they need more than limit / factor, the limit was wrong (a second one-time cost, a
  loaded machine) and the mutant is run again with factor x the control's seconds (the row keeps
  `timeout_first_s`). Only a mutant that still runs out of a limit that fits the unmutated tests is a
  `timeout`; if the unmutated tests do not finish or fail, the row is an `error`
  ("timeout not confirmed"). survivors.md lists every timeout with seconds, limit, expected and
  control seconds.

STATUSES (results.jsonl, summary.json)
  killed     pytest exit code 1 (a test failed). The killing test passes alone on the unmutated code
             (functions that fail alone are never selected), and in the confirm run the suite
             passes unmutated in its own order. `killed_by` is the first failing test, `kill_phase`
             says call, setup or teardown (the summary counts the kills that are not in the call
             phase: look at those first). A kill found only by --confirm has selection
             "whole-suite" and `status_before_confirm`.
  survived   exit code 0 and at least one test ran, and nothing was left out. Equivalent mutant or
             a test gap: classify it by hand, survivors.md has the diff with 3 lines of context.
             `confirm` is "survived" once the whole suite has run against it; before that it is
             judged by the selected tests only (see LIMITS).
  timeout    the mutant ran out of a limit that fits the unmutated tests (see TIMEOUTS): counted
             apart, never a kill.
  error      pytest exit code 2, 3, 4 or 5 (collection error, internal error, usage error, no test
             selected), exit 1 with no recorded failing test, exit 0 with no test run, a run that
             passes only because the test files that cannot be imported under the mutant were left
             out (step 5a), a timeout that the control does not confirm, or `unjudged`: the tests
             that pass alone did not notice the mutant, but test functions that fail alone were left
             out (or all of them were), and one of those may notice it. Never a kill; `first_line`,
             `hint`, `output_tail` and `excluded_alone_failing` say why. `--confirm` takes the
             unjudged ones too.
  stillborn  the mutated text does not compile; not run, never a kill.
  uncovered  not run, for one of two reasons (`reason` in the row): no in-process test and no
             import executes the line (some are run by subprocess tests, see LIMITS); or it runs
             only at import time and no test function covers any line of the file (vocab.py: types
             only), so no test can be chosen for it.
  score = killed / (killed + survived), a fraction, per module and per operator. A kill found by
  --confirm counts as a kill, so the score of survivors that were never confirmed is the upper
  end of what the suite achieves.

THE ESTIMATE (--estimate)
  full(S) is what a survivor costs (it runs all its selected tests); first(S) is what a kill that
  happens at the first test costs (the alone-run seconds of that test). The sum over all runnable
  mutants, divided by the workers, gives the two bounds: the upper one holds when no mutant times
  out (a mutant that loops costs its limit, 5 x full(S) or at least 20 s, plus the control run), the
  lower one holds always. They are far apart (here 63 h and 5.9 h) because the time depends on how
  many mutants survive and how early the killing test comes: only a measurement can say.
  The central value is the stratified estimate of the sum of the seconds of a mutant: per module
  the mean seconds of its finished mutants times the module's runnable count; standard error
  sqrt(sum N^2 (1 - n/N) s^2 / n); the range is central +- 1.96 standard errors, held between the
  bounds. It is printed only when 100 mutants in at least 5 modules have finished AND every module
  has 2 or more finished (or all of its mutants), because it is valid for a random sample only.
  `--max-per-module 6` makes one (a seeded random sample of each module). A stopped full run is NOT
  such a sample (it ran the first lines of the first modules): then use the bounds. The seconds
  of a mutant are NOT proportional to full(S) (a kill costs the one-time cost of its first test, a
  survivor all of full(S)), so the estimate does not scale full(S). It also prints the cost of the
  optional --confirm stage: survivors (stratified the same way) x the seconds of a whole-suite run / workers.

OUTPUT (in --work)
  results.jsonl   one line per mutant: id, module, function, line, col, operator, variant,
                  original and mutated text of the node, edits (character offsets, enough to
                  rebuild the mutant), status, seconds (all runs of the row), tests_selected,
                  tests_run, selection ("line": the tests covering the line; "file": see LIMITS;
                  "whole-suite": a confirm run), killed_by, kill_phase, timeout_s, expected_s,
                  worker, first_line/hint/output_tail for errors, rerun_without,
                  excluded_alone_failing, unjudged, timeout_first_s and control_seconds for
                  timeouts, confirm, status_before_confirm, tests_selected_before,
                  seconds_before_confirm. A confirm run
                  appends a row for the same id; the last row of an id counts.
  summary.json    counts and score per module and per operator, totals, the options, the caps,
                  the baseline numbers (incl. fail_alone and run_no_src_line), faults, to_run,
                  recorded_by_this_run, not_run_because_stopped (= to_run - recorded: the one that
                  was running when the signal came included), the confirm counts
  survivors.md    survivors grouped by module and function with a diff (3 lines of context), a
                  CONFIRMED / NOT CONFIRMED line and an empty "Classification:" line; the note on
                  what "selected" means at the top; below it the errors and timeouts, each with its
                  reason, seconds and limit, and the uncovered lines by module
  dropped.jsonl   every mutant or mutation site that was left out and why: line-cap(4),
                  max-per-module(N), no-span (the operator's text could not be found). Written by
                  a run only, in step with its summary.json; --list --show-dropped prints it
  baseline/       coverage.data, coveragerc, meta.json (test list, seconds per test, fingerprint),
                  alone.jsonl (the alone-runs)
  workers/wN/     the private copies; plugin/ the pytest plugin the tool writes

ID: path/below/src.py:LINE:COL:operator:variant   (LINE 1-based, COL 0-based in characters, of the
first edited character; the same source and seed give the same ids)

OPERATORS
  cmp      == != < <= > >= in/not in is/is not: each flipped on its own (== to !=, < to <=,
           <= to <, > to >=, >= to >, in to not in, is to is not, and the reverse of != / not in /
           is not)
  boolop   and <-> or (all the operators of one BoolOp together)
  not      the `not` removed
  arith    + <-> -, * <-> /, // <-> %, in BinOp and in augmented assignment
  int      n to n+1; 0 to 1; 1 to 0 (bools and floats are not touched)
  bool     True <-> False
  return   `return <expr>` to `return None`
  cond     the test of an if / elif / while / conditional expression / comprehension `if`
           replaced by True and by False
  str      a string constant that is a dict key or is compared with ==, !=, in, not in (also an
           element of the tuple/list/set it is compared with) gets an "X" appended; never
           docstrings or f-string parts
  call     an expression statement that is a call replaced by `pass`
  elem     one element deleted from a list/tuple/set literal of 2 or more elements (not a target of
           an assignment, not a subscript like d[a, b]); a 2-tuple stays a tuple
  Not mutated: docstrings, annotations, `if TYPE_CHECKING:` bodies, __all__, __version__, base
  classes, lines (or multi-line statements) with `# pragma: no mutate`.

LIMITS (what the tool cannot tell)
  - SELECTION CANNOT SEE CONSUMERS. A test that only uses a value built elsewhere - in a fixture,
    a module-level constant, a functools.cache helper, a file the code wrote - runs none of the
    module's lines in its own right: the line runs in the builder's context (none at all, or that
    of the first test that needed it). Such a test is selected only if its file is named like the
    module. Mutants on those lines can therefore survive although the whole suite kills them (a
    toy shows it: selftest/toy, derived()). On the real package, test functions that execute no
    src line in process at all are counted by the baseline ("run no src line": 43 of 726 here);
    only the name rule and --confirm reach them. The consumers that DO run some src line are
    selected for that line only. This is why survivors.md
    says NOT CONFIRMED until --confirm has run the whole suite against the survivor, and why the
    notes of a survivor must not be classified before. --confirm costs one suite run (about 3 min)
    per survivor; it is the only remedy the tool has, the selection is not widened for it.
  - Tests that only a subprocess runs (test_cli's `python -m analyst_iv_diagnose`, the pytest in
    test_independence) are not measured: their lines are `uncovered` and are not run, and a mutant
    that only such a test would kill can show up as a survivor of a line the in-process tests run
    too (--confirm runs those tests too, in the suite). Coverage of subprocesses needs
    COVERAGE_PROCESS_START plus a .pth in site-packages, which this design leaves out.
  - Coverage records no event for the inner lines of a multi-line literal made of constants (the
    compiler folds it). When none of a mutant's own lines has a record, the first line of its
    statement stands for it; without that these mutants looked uncovered (108 of 11,130 here, 19
    with it).
  - A line that runs at import time or in a fixture (empty coverage context) cannot be tied to a
    test function. For those mutants ("selection": "file") the tool runs every test function that
    covers any line of the same file PLUS every test function of the test files named like the
    module, which is wider than the design's rule and slower.
  - Each mutant runs a subset of the suite, in an order that differs from the suite's. A killing
    test is trusted because it passes alone on the unmutated code; a test that passes alone but
    fails after another test has polluted shared state would count as a kill. The confirm run is
    in the suite's own order and has no such doubt.
  - The one-time cost in full(S) is the largest one, not the sum: a selection that needs two
    different caches costs more than the estimate (the factor of 5 absorbs it; the timeout control
    catches the rest).
  - Python-level equivalence is judged by a person; the tool only reports survivors.
  - Time: parallel workers share the cores; the alone-runs are timed with the workers in
    parallel, as the mutant runs are. A loaded machine raises both.
