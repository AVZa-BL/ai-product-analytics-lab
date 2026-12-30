# Survivors

1 survivors, 0 confirmed against the whole suite, 1 judged by the selected tests only.

The selected tests are the test functions that executed the changed line (for a line that also ran at import time or in a fixture: every test function that executes any line of the file, plus the tests of the test files named like the module). A test that only CONSUMES a value built elsewhere (in a fixture, a module constant, a cached helper, a file the code wrote) executes no line of the module in its own right and is not selected, so a survivor below may still be killed by the whole suite. Do not classify it before it is confirmed: `mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.

Classify each confirmed survivor as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## slowpkg/slow.py (1 survivors)

### pick

#### slowpkg/slow.py:19:17:arith:Mult->Div

arith / Mult->Div; 2 test functions selected (line), 2 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/slowpkg/slow.py
+++ b/slowpkg/slow.py
@@ -16,5 +16,5 @@
 
 def pick(which):
     value = base() if which == 0 else extra()  # pragma: no mutate
-    return value * 1
+    return value / 1
 
```

Classification: 
