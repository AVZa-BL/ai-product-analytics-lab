export const meta = {
  name: 'analyst-iv-diagnose-mutation-tool',
  description: 'Write a mutation-testing tool for the finished sandbox (AST mutants, coverage-selected tests, parallel workers on private copies), prove on a toy project that it reports kills and survivors correctly, then have an independent reviewer try to break it',
  phases: [
    { title: 'Write', detail: 'one writer: tool, self-test on a toy project, a dry run on one small module' },
    { title: 'Review', detail: 'one reviewer who did not write it: reads it, tries to make it lie, runs its own checks' },
    { title: 'Repair', detail: 'the writer answers each problem; the reviewer re-checks until none is open (at most two rounds)' },
  ],
}

const P2 = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
const SB = P2 + "/sandbox2/analyst-iv-diagnose"
const TOOLDIR = P2 + "/work/mut"

const COMMON = [
  "Project: the replayable plan for Analyst's IV Diagnose (package analyst_iv_diagnose, 16,368 lines in src/analyst_iv_diagnose and src/analyst_iv_diagnose/readers, 4,481 tests in tests/). The finished package is the SANDBOX " + SB + " (venv .venv with Python 3.12.3 and pytest 8.4.2; the package and slice 1's analyst_iv are installed there as editable installs that point to the sandbox's own src). The whole suite takes about 150 to 190 seconds on this 4-core machine. Scratch workspace P2 = " + P2 + ". Your own work folder is " + TOOLDIR + " (create it). Nothing outside that folder may be created or changed, and the sandbox must stay byte-identical: never write into it, never run pytest with the sandbox as the current directory without -p no:cacheprovider and PYTHONDONTWRITEBYTECODE=1, and check with 'find " + SB + " -newer <your marker file> -type f -not -path \"*/.venv/*\"' at the end that nothing changed (the .pyc and cache folders are excluded by the two settings above). Do not run the plan's gate, replay or assemble.sh. Do not touch the repository /home/user/ai-product-analytics-lab.",
  "Goal: a mutation-testing tool, tool file " + TOOLDIR + "/mutate_run.py, with notes in " + TOOLDIR + "/README.txt (how to run, what each status means). Python standard library only, plus the 'coverage' package, which you install with  " + P2 + "/baseline2/venv/bin/python -m pip install --target " + TOOLDIR + "/pylib coverage  (package registries are reachable through the proxy; the target folder is put on PYTHONPATH when the tool runs the sandbox's python; do not install into any venv).",
  "Design (follow it; where you must depart, say so in your notes). (1) COPIES: each worker gets a private copy of src/, tests/ and pyproject.toml (and anything else the tests read: look at tests/conftest.py and at how tests locate data files and the package) under " + TOOLDIR + "/workers/wN/, runs the sandbox's python with PYTHONPATH=<worker>/src first (PYTHONPATH precedes the editable-install .pth files), and a guard in every worker's first run proves that analyst_iv_diagnose.__file__ is the worker's copy. The original is never mutated. (2) BASELINE: run the whole suite once under 'coverage run' with dynamic_context = test_function (a .coveragerc written by the tool) and read the .coverage data with the coverage API into a map: source file -> line -> set of test functions (module + class + function names, mapped back to pytest node ids 'tests/test_x.py::Class::test_f', which select every parametrized row of that function). The suite must pass in the baseline run, else stop. Lines executed only outside a test function (import time) have an empty context: for a mutant on such a line select every test function that covers any line of the same file. A line no in-process test covers is reported as 'uncovered' and is NOT run (the report lists them; some are run only by subprocess tests). (3) MUTANTS, generated from the AST of each module under src (skip docstrings, annotations, 'if TYPE_CHECKING', __all__, __version__, lines marked '# pragma: no mutate'): comparison operator flips (== to !=, < to <=, <= to <, > to >=, >= to >, in to not in, is to is not), and/or swap, removal of 'not', arithmetic operator swaps (+ and -, * and /, // and %), integer constants n to n+1 (and 0 to 1, 1 to 0), True/False swap, 'return <expr>' to 'return None', the test of an if/while/ternary/comprehension condition replaced by True and by False, string constants that are dictionary keys or compared with == / in (append 'X') but NOT docstrings and NOT f-string parts, a call statement (an expression statement) replaced by 'pass', and the deletion of one element from a list/tuple/set literal of two or more elements. Each mutant has a stable id 'relative/path.py:LINE:COL:operator:variant' and is applied by regenerating the source with ast.unparse of the one changed tree? NO: unparse changes every line of the file and breaks the line map; instead apply each mutant as a TEXT edit of the original source at the node's exact position (lineno, col_offset, end_lineno, end_col_offset), and check with ast.parse that the mutated text parses (a mutant that does not parse is 'stillborn', counted apart, never a kill). At most 4 mutants per source line (prefer different operators); a --seed makes any sampling reproducible; options: --modules (substring filter), --max-per-module, --workers (default 4), --timeout-factor, --resume (skip ids already in the results file), --list (count mutants per module and operator without running). (4) RUN: for each covered mutant run  python -m pytest -p no:cacheprovider -x -q -o addopts='' <node ids, those whose file name matches the mutated module first>  in the worker with a hard timeout of max(20 s, 5 x the baseline time of the selected tests) (measure the baseline time of each test function from the coverage run or from one timed pass; say how). Status: 'killed' only when pytest exits with code 1 (a test failed); 'timeout' counted apart from kills (an infinite loop caused by the mutant); exit code 0 = 'survived'; exit codes 2, 3, 4 or 5 (collection error, internal error, no tests selected) = 'error', counted apart and listed with the first line of the output (an error is never a kill). The killing test id is recorded for every kill. (5) RESULTS: one JSON line per mutant in results.jsonl (id, module, line, col, operator, original and mutated text of the node, status, seconds, tests_selected, killed_by, output tail for error and survivors), summary.json (per module and per operator: mutants, killed, survived, timeout, error, stillborn, uncovered, score = killed/(killed+survived) as a fraction), and survivors.md: survivors grouped by module and function with 3 lines of context before and after and the diff of the mutation, so that a person can classify each as equivalent or as a test gap. (6) SAFETY: a worker restores its file after each mutant (compare the file with the original after each run; if it differs, stop the worker and say so); the tool never leaves a mutated file in a worker at exit (signal handlers and try/finally); the sandbox's own files are only read. (7) SELF-TEST: tests under " + TOOLDIR + "/selftest/ for a toy project that you write (a package of three small modules and a pytest file, about 40 lines): it has one function whose mutant is killed by an exact assertion, one whose mutant survives because the test is weak, one equivalent mutant (x * 1), an infinite-loop mutant (timeout), a mutant that breaks import (error, not a kill) and a line only a subprocess runs (uncovered). Running the tool on it must report exactly the statuses you designed; include the check that a mutated file is restored and that the sandbox-style guard fails when PYTHONPATH points at the wrong copy. (8) DRY RUN: run the tool for real on ONE small module of the sandbox (for example src/analyst_iv_diagnose/periods.py or vocab.py), with --workers 2, and report: mutants generated per operator, the status counts, the wall time, the cost per mutant, and the full list of survivors with your classification of each (equivalent: why; or gap: which behaviour no test pins). Estimate, from the baseline and the per-mutant cost, the time of the full run over all modules with 4 workers, and say which modules dominate it.",
  "Keep the tool simple and honest: no external mutation framework; no silent caps (if you skip or sample anything, print and record it); every number the tool prints must be one it counted. Write clear code with short comments; ruff-clean is not required but syntax must be Python 3.12. Return the structured object only.",
].join("\n\n")

const WROTE = {
  type: "object",
  properties: {
    files: { type: "array", items: { type: "string" } },
    how_to_run: { type: "string", description: "exact command lines for: list, dry run on one module, full run with 4 workers, resume" },
    departures: { type: "array", items: { type: "string" }, description: "where you departed from the design, and why" },
    selftest: { type: "object", properties: { command: { type: "string" }, passed: { type: "boolean" }, statuses_expected_and_seen: { type: "array", items: { type: "string" } } }, required: ["command", "passed", "statuses_expected_and_seen"] },
    dry_run: {
      type: "object",
      properties: {
        module: { type: "string" }, mutants_by_operator: { type: "string" }, status_counts: { type: "string" },
        wall_seconds: { type: "number" }, seconds_per_mutant: { type: "number" },
        survivors: { type: "array", items: { type: "string" }, description: "each survivor: id, the change, your classification and why" },
      },
      required: ["module", "mutants_by_operator", "status_counts", "wall_seconds", "seconds_per_mutant", "survivors"],
    },
    baseline: { type: "object", properties: { suite_seconds_under_coverage: { type: "number" }, tests_functions_mapped: { type: "number" }, uncovered_lines: { type: "number" } }, required: ["suite_seconds_under_coverage", "tests_functions_mapped", "uncovered_lines"] },
    full_run_estimate: { type: "string", description: "mutants in all, hours with 4 workers, the modules that dominate" },
    sandbox_untouched: { type: "boolean" },
    limits: { type: "array", items: { type: "string" }, description: "what the tool cannot tell (e.g. tests that only a subprocess runs)" },
  },
  required: ["files", "how_to_run", "departures", "selftest", "dry_run", "baseline", "full_run_estimate", "sandbox_untouched", "limits"],
}
const REVIEWED = {
  type: "object",
  properties: {
    verdict: { type: "string", enum: ["ready", "problems"] },
    problems: {
      type: "array",
      items: {
        type: "object",
        properties: {
          id: { type: "string" }, severity: { type: "string", enum: ["blocks_the_run", "wrong_numbers", "weak_evidence", "minor"] },
          claim: { type: "string" }, how_shown: { type: "string", description: "the command you ran and what it printed, or the file and line you read" },
        },
        required: ["id", "severity", "claim", "how_shown"],
      },
    },
    checked: { type: "array", items: { type: "string" }, description: "what you tried, including the things that held" },
    sandbox_untouched: { type: "boolean" },
  },
  required: ["verdict", "problems", "checked", "sandbox_untouched"],
}

phase('Write')
const wrote = await agent(COMMON + "\n\nYour role: the WRITER. Build the tool, its self-test and the dry run as designed. When all is done and the self-test passes, return the structured report.", { label: "writer", phase: 'Write', schema: WROTE })

phase('Review')
const REVIEW_BRIEF = "Your role: the REVIEWER. You did not write the tool; its folder is " + TOOLDIR + " and the writer's report is below. Read mutate_run.py completely and try to make it report something false. At least: (1) apply a mutant by hand to a copy and confirm the tool's mutated text equals your edit (the node positions: tabs, multi-byte characters, a node that spans lines, a decorator, a conditional expression inside an f-string, a line with two mutable nodes); (2) show that a survivor is a real survivor: take two survivors from the dry run, mutate by hand in a private copy, run the covering tests AND the whole file's tests and confirm they pass; take two kills and confirm the named killing test fails on the mutant; (3) find whether the test selection can miss tests that would kill a mutant (parametrized rows, fixtures, tests that run the code only through a subprocess or through a data file, class-based tests, module-level lines) by running the full suite once against two mutants that the tool called survivors in a module that other modules' tests exercise; (4) check the status rules (error and timeout never counted as kills; stillborn never counted; exit code 5 'no tests selected'), the restoration of mutated files after a kill signal (run the tool, send SIGTERM to it in the middle, then diff the worker copies with the sandbox), --resume, --seed reproducibility (two --list runs give identical ids), and that two workers never share a copy; (5) check that the sandbox is byte-identical to before (find -newer marker, excluding .venv and caches) and that the guard on analyst_iv_diagnose.__file__ really fails when it should; (6) look for any number in summary.json that is not counted from results.jsonl. Use scratch folders under " + TOOLDIR + "/review/. Do not edit the writer's files: report problems only. Return the structured object."

const reviewed1 = await agent(COMMON + "\n\n" + REVIEW_BRIEF + "\n\nThe writer's report:\n" + JSON.stringify(wrote), { label: "reviewer-1", phase: 'Review', schema: REVIEWED })

phase('Repair')
let wrote2 = null, reviewed2 = null, reviewed = reviewed1
if (reviewed1 && reviewed1.verdict !== "ready" && reviewed1.problems.length) {
  wrote2 = await agent(COMMON + "\n\nYour role: the WRITER again. The reviewer found the problems below. For each: reproduce it, fix the tool (or explain with evidence why it is not a defect), re-run the self-test and the dry run, and return the same structured report as before (updated) with the problem ids you fixed named in 'departures' as 'fixed <id>: <what>'.\n\nProblems:\n" + JSON.stringify(reviewed1.problems) + "\n\nYour earlier report:\n" + JSON.stringify(wrote), { label: "writer-2", phase: 'Repair', schema: WROTE })
  reviewed2 = await agent(COMMON + "\n\n" + REVIEW_BRIEF + "\n\nThis is round two. The problems you or the other reviewer found before, and the writer's new report, follow. Re-check each problem by the same means that showed it, then look for new ones in what changed.\n\nEarlier problems:\n" + JSON.stringify(reviewed1.problems) + "\n\nThe writer's new report:\n" + JSON.stringify(wrote2), { label: "reviewer-2", phase: 'Repair', schema: REVIEWED })
  reviewed = reviewed2
}
return { wrote: wrote2 || wrote, first_review: reviewed1, final_review: reviewed }
