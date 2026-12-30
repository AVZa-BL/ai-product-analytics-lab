# Survivors

5 survivors, 5 confirmed against the whole suite, 0 judged by the selected tests only.

The selected tests are the test functions that executed the changed line (for a line that also ran at import time or in a fixture: every test function that executes any line of the file, plus the tests of the test files named like the module). A test that only CONSUMES a value built elsewhere (in a fixture, a module constant, a cached helper, a file the code wrote) executes no line of the module in its own right and is not selected, so a survivor below may still be killed by the whole suite. Do not classify it before it is confirmed: `mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.

Classify each confirmed survivor as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## toypkg/calc.py (4 survivors)

### is_adult

#### toypkg/calc.py:9:15:cmp:GtE->Gt

cmp / GtE->Gt; 15 test functions selected (whole-suite), 15 test items ran. CONFIRMED: the whole suite (15 test functions, 15 items) does not notice it either.

```diff
--- a/toypkg/calc.py
+++ b/toypkg/calc.py
@@ -6,7 +6,7 @@
 
 
 def is_adult(age):
-    return age >= 18
+    return age > 18
 
 
 def scale(x):
```

Classification: 

#### toypkg/calc.py:9:18:int:18->19

int / 18->19; 15 test functions selected (whole-suite), 15 test items ran. CONFIRMED: the whole suite (15 test functions, 15 items) does not notice it either.

```diff
--- a/toypkg/calc.py
+++ b/toypkg/calc.py
@@ -6,7 +6,7 @@
 
 
 def is_adult(age):
-    return age >= 18
+    return age >= 19
 
 
 def scale(x):
```

Classification: 

### scale

#### toypkg/calc.py:13:13:arith:Mult->Div

arith / Mult->Div; 15 test functions selected (whole-suite), 15 test items ran. CONFIRMED: the whole suite (15 test functions, 15 items) does not notice it either.

```diff
--- a/toypkg/calc.py
+++ b/toypkg/calc.py
@@ -10,7 +10,7 @@
 
 
 def scale(x):
-    return x * 1
+    return x / 1
 
 
 def remember(x):
```

Classification: 

### recall

#### toypkg/calc.py:21:17:int:1->0

int / 1->0; 15 test functions selected (whole-suite), 15 test items ran. CONFIRMED: the whole suite (15 test functions, 15 items) does not notice it either.

```diff
--- a/toypkg/calc.py
+++ b/toypkg/calc.py
@@ -18,7 +18,7 @@
 
 
 def recall():
-    return SEEN[-1]
+    return SEEN[-0]
 
 
 def label():
```

Classification: 

## toypkg/state.py (1 survivors)

### top

#### toypkg/state.py:10:18:int:1->0

int / 1->0; 15 test functions selected (whole-suite), 15 test items ran. CONFIRMED: the whole suite (15 test functions, 15 items) does not notice it either.

```diff
--- a/toypkg/state.py
+++ b/toypkg/state.py
@@ -7,5 +7,5 @@
 
 
 def top():
-    return STATE[-1]
+    return STATE[-0]
 
```

Classification: 

## Errors and timeouts (not kills)

A timeout is reported only when the same tests, unmutated, finish well inside the limit (`control` below); an `unjudged` error is a mutant that survived the tests that pass alone while others, which fail alone, were left out: confirm it.

- `toypkg/boot.py:1:11:arith:Mult->Div` error (0.4 s, 2 test functions (file)): E   TypeError: unsupported operand type(s) for /: 'list' and 'int' (first output line: ==================================== ERRORS ====================================)
- `toypkg/calc.py:25:11:return:return-None` error (1.1 s, 5 test functions (file)): collection-only: tests/test_late.py, tests/test_late2.py cannot be imported, the other 5 selected test functions pass; left out, fail alone: tests/test_toy.py::test_recall
- `toypkg/spin.py:2:10:cond:while-True` timeout (3.3 s, 1 test functions (line); limit 3 s = factor x expected 0.3 s, control 0.3 s): no result in 3 s; the same tests finish in 0.3 s unmutated

## Uncovered (not run: no in-process test executes the line)

- `toypkg/boot.py`: 9-10
