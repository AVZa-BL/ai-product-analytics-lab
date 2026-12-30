# Survivors

0 survivors, 0 confirmed against the whole suite, 0 judged by the selected tests only.

The selected tests are the test functions that executed the changed line (for a line that also ran at import time or in a fixture: every test function that executes any line of the file, plus the tests of the test files named like the module). A test that only CONSUMES a value built elsewhere (in a fixture, a module constant, a cached helper, a file the code wrote) executes no line of the module in its own right and is not selected, so a survivor below may still be killed by the whole suite. Do not classify it before it is confirmed: `mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.

Classify each confirmed survivor as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

No survivors.

## Errors and timeouts (not kills)

A timeout is reported only when the same tests, unmutated, finish well inside the limit (`control` below); an `unjudged` error is a mutant that survived the tests that pass alone while others, which fail alone, were left out: confirm it.

- `tp/m.py:2:15:int:1->0` error (0.6 s, 1 test functions (whole-suite)): E     File "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut/review/r2/toyR_work/workers/w1/src/tp/m.py", line 2
