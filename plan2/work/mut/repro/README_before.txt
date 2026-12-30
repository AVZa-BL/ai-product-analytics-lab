mutate_run.py - mutation testing for the sandbox package, standard library + `coverage`
=======================================================================================

WHAT IT DOES
  It changes the source of the package one small step at a time (a "mutant": == to !=, a constant
  plus one, a call removed, ...) and runs only the test functions that execute the changed line.
  A mutant that makes a test fail is "killed"; one that no selected test notices "survived" and is
  either equivalent (the program behaves the same) or a gap in the tests. Nothing in the project is
  ever modified: each worker has a private copy of src/, tests/, pyproject.toml (and README.md,
  docs/, examples/ when present: test_independence.py reads them).

WHERE THINGS ARE (all under work/mut)
  mutate_run.py        the tool (one file)
  pylib/               `coverage` 7.18.1, installed with
                         uv pip install --python <baseline2 python> --target pylib coverage
                       because baseline2's venv has no pip (see the notes in the report). It is put
                       on PYTHONPATH only for the baseline run; no venv was touched.
  run/                 default --work folder: copies, baseline, results (see OUTPUT)
  selftest/            the toy project and the tests of the tool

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
  list (count mutants per module and operator, run nothing; adds the 'uncovered' counts when a
  baseline for the current sources exists):
    $PY mutate_run.py --list
    $PY mutate_run.py --list --modules periods.py,vocab.py

  baseline only (suite under coverage + one plain timed pass + overhead probe; reused afterwards
  while src/, tests/ and the Python version are unchanged; about 10 min on this machine: 395 s
  under coverage, 177 s plain, a few seconds of probes):
    $PY mutate_run.py --baseline --workers 1

  dry run on one module with 2 workers:
    $PY mutate_run.py --modules analyst_iv_diagnose/periods.py --workers 2

  estimate of the full run, from the baseline and the results so far (about 1 minute). It fits
  one number, the share of the selected tests' time that a mutant really runs, on the finished
  results; that share is about 1.2 for a survivor (it runs everything, a little slower with
  workers in parallel) and about 0.05 for a kill, so the estimate moves with the survival rate of
  the modules already run: with the periods.py dry run (6% survivors) it says 5.7 h, at 20%
  survivors it would be about 12 h, at 30% about 17 h (4 workers):
    $PY mutate_run.py --estimate

  full run with 4 workers (the same --work folder as the dry run: the baseline is reused and, with
  --resume, the mutants already in results.jsonl are skipped):
    nohup $PY mutate_run.py --workers 4 --resume > run/full.log 2>&1 &

  resume after a stop (Ctrl-C, kill, reboot):    $PY mutate_run.py --workers 4 --resume
  start again, old results moved aside:          $PY mutate_run.py --workers 4 --fresh
  self-test (about 30 seconds):
    $PY -m pytest -p no:cacheprovider -q selftest/test_selftest.py

OPTIONS
  --project DIR        project root with src/ and tests/ (default: the sandbox)
  --python EXE         interpreter for the tests (default DIR/.venv/bin/python)
  --package NAME       the package under src/ (default: the only one)
  --work DIR           copies, baseline and results (default work/mut/run)
  --modules A,B        only modules whose path (below src/) contains one of these strings
  --max-per-module N   keep a seeded random sample of N mutants per module (the rest are listed
                       in dropped.jsonl with the reason)
  --per-line 4         at most 4 mutants on a source line, different operators first, seeded
  --seed 0             seed of both samples; the same seed gives the same mutants and ids
  --workers 4          private copies and parallel pytest runs
  --timeout-factor 5   timeout of a run = max(--timeout-min, factor x baseline seconds of the
  --timeout-min 20     selected test functions)
  --import-rule wide   wide (default): a line that also ran outside a test function (import time,
                       fixtures) selects the tests of the whole file; strict: the design's literal
                       rule, only lines that no test function covers do
  --copy PATH          one more file or folder of the project that the tests read
  --list / --estimate / --baseline / --resume / --fresh / --rebaseline   see COMMANDS

HOW A MUTANT IS RUN
  1. The baseline (once): the whole suite under `coverage run` with dynamic_context =
     test_function gives, for each line of src, the test functions that executed it. A second,
     plain pass gives the seconds of every test function (the timeouts and the estimate use these,
     not the slower coverage seconds) and the fixed cost of one pytest run. Both passes must
     pass or the tool stops.
  2. A mutant is applied as a text edit of the original (never ast.unparse, so line numbers hold)
     and must compile, else it is `stillborn`.
  3. The test functions of the mutated lines are selected (a node id such as
     tests/test_x.py::Class::test_f selects every parametrized row). Those in a test file named
     like the module run first, the quickest first. Run, in the worker's copy:
       python -m pytest -p no:cacheprovider -p mut_plugin -x -q -o addopts= --basetemp=... <ids>
     with PYTHONPATH=<worker>/src:<plugin folder> in front (the editable-install .pth files come
     after), PYTHONDONTWRITEBYTECODE=1, PYTHONHASHSEED=0. A guard imports the package in every
     worker before its first run and stops if package.__file__ is not the worker's copy.
  4. The file is restored and compared with the original after every run; all of src/ is compared
     too. A difference stops the worker. SIGINT/SIGTERM/SIGHUP, an exception and normal exit all
     restore every worker's files; at the next start a copy that differs from the project (after
     a kill -9) is repaired and said so.
  5. Two kinds of repeat, each recorded in the row. (a) Exit 2 or 4 with "ERROR collecting <test file>":
     a test file that imports src at module level cannot even be collected under some mutants, and
     that hides every other selected test. pytest names one such file per run, so the run is
     repeated without the named files until none is named (`rerun_without` lists them all; each
     repeat costs about a second or three); if the rest then passes, the row is an `error` ("collection-only"), not a
     survivor, because only an import error noticed the mutant. (b) A killing test that fails
     when run alone on the unmutated code (it depends on another test) cannot judge: it is left out
     for this and every later mutant (`excluded_alone_failing`, summary.json
     tests_failing_alone_unmutated) and the run is repeated; the control run is cached per test.

STATUSES (results.jsonl, summary.json)
  killed     pytest exit code 1 (a test failed) AND the killing test fails nowhere else: it passes
             alone on the unmutated code (the "control", run once per killing test and cached).
             `killed_by` is the first failing test, `kill_phase` says call, setup or teardown (the
             summary counts the kills that are not in the call phase: look at those first).
  survived   exit code 0 and at least one test ran. Equivalent mutant or a test gap: classify it
             by hand, survivors.md has the diff with 3 lines of context.
  timeout    the run exceeded its limit (a mutant that loops): counted apart, never a kill.
  error      pytest exit code 2, 3, 4 or 5 (collection error, internal error, usage error, no test
             selected), exit 1 with no recorded failing test, exit 0 with no test run, a run that
             passes only because the test files that cannot be imported under the mutant were left
             out (step 5a), or no selected test left that passes alone (step 5b). Never a kill;
             `first_line`/`hint`/`output_tail` say why.
  stillborn  the mutated text does not compile; not run, never a kill.
  uncovered  not run, for one of two reasons (`reason` in the row): no in-process test and no
             import executes the line (some are run by subprocess tests, see LIMITS); or it runs
             only at import time and no test function covers any line of the file (vocab.py: types
             only), so no test can be chosen for it.
  score = killed / (killed + survived), a fraction, per module and per operator.

OUTPUT (in --work)
  results.jsonl   one line per mutant: id, module, function, line, col, operator, variant,
                  original and mutated text of the node, edits (character offsets, enough to
                  rebuild the mutant), status, seconds, tests_selected, tests_run, selection
                  ("line": the tests covering the line; "file": see LIMITS), killed_by,
                  kill_phase, timeout_s, worker, first_line/hint/output_tail for errors,
                  rerun_without, excluded_alone_failing, output_tail for survivors
  summary.json    counts and score per module and per operator, totals, the options, the caps,
                  the baseline numbers, faults, the number of mutants not run because of a stop
  survivors.md    survivors grouped by module and function with a diff (3 lines of context) and an
                  empty "Classification:" line; below it the errors, the timeouts, and the
                  uncovered lines by module
  dropped.jsonl   every mutant or mutation site that was left out and why: line-cap(4),
                  max-per-module(N), no-span (the operator's text could not be found)
  baseline/       coverage.data, coveragerc, meta.json (test list, seconds per test, fingerprint)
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
  - Tests that only a subprocess runs (test_cli's `python -m analyst_iv_diagnose`, the pytest in
    test_independence) are not measured: their lines are `uncovered` and are not run, and a mutant
    that only such a test would kill can show up as a survivor of a line the in-process tests run
    too. Coverage of subprocesses needs COVERAGE_PROCESS_START plus a .pth in site-packages, which
    this design leaves out.
  - Coverage records no event for the inner lines of a multi-line literal made of constants (the
    compiler folds it). When none of a mutant's own lines has a record, the first line of its
    statement stands for it; without that these mutants looked uncovered (108 of 11,130 here, 19
    with it).
  - A line that runs at import time or in a fixture (empty coverage context) cannot be tied to a
    test function. For those mutants ("selection": "file") the tool runs every test function that
    covers any line of the same file PLUS every test function of the test files named like the
    module, which is wider than the design's rule (see the report) and slower. A test that only
    reads a module-level value without running any line of that module is only found through the
    name match.
  - Each mutant runs a subset of the suite, in an order that differs from the suite's. The control
    run catches a killing test that needs another test first; it cannot catch a survivor that only
    survives because of that.
  - Python-level equivalence is judged by a person; the tool only reports survivors.
  - Time: parallel workers share 4 cores; a timeout of 5x the baseline seconds can in principle be
    hit by a loaded machine (it would be listed as timeout, never as a kill).
