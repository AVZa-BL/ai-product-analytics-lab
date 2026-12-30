# Survivors

1 survivors, 1 confirmed against the whole suite, 0 judged by the selected tests only.

The selected tests are the test functions that executed the changed line (for a line that also ran at import time or in a fixture: every test function that executes any line of the file, plus the tests of the test files named like the module). A test that only CONSUMES a value built elsewhere (in a fixture, a module constant, a cached helper, a file the code wrote) executes no line of the module in its own right and is not selected, so a survivor below may still be killed by the whole suite. Do not classify it before it is confirmed: `mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.

Classify each confirmed survivor as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## tp/state.py (1 survivors)

### top

#### tp/state.py:10:18:int:1->0

int / 1->0; 2 test functions selected (whole-suite), 2 test items ran. CONFIRMED: the whole suite (2 test functions, 2 items) does not notice it either.

```diff
--- a/tp/state.py
+++ b/tp/state.py
@@ -7,5 +7,5 @@
 
 
 def top():
-    return STATE[-1]
+    return STATE[-0]
 
```

Classification: 
