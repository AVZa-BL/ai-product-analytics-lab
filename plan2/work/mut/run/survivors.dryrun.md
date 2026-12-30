# Survivors

4 survivors, 4 confirmed against the whole suite, 0 judged by the selected tests only.

The selected tests are the test functions that executed the changed line (for a line that also ran at import time or in a fixture: every test function that executes any line of the file, plus the tests of the test files named like the module). A test that only CONSUMES a value built elsewhere (in a fixture, a module constant, a cached helper, a file the code wrote) executes no line of the module in its own right and is not selected, so a survivor below may still be killed by the whole suite. Do not classify it before it is confirmed: `mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.

Classify each confirmed survivor as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## analyst_iv_diagnose/periods.py (4 survivors)

### DateRange

#### analyst_iv_diagnose/periods.py:25:18:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/periods.py
+++ b/analyst_iv_diagnose/periods.py
@@ -22,7 +22,7 @@
     """A period text outside the grammar: an ISO date, an `a..b` range of them or an ISO week."""
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class DateRange:
     """A range of calendar days, both ends included."""
 
```

Classification: 

#### analyst_iv_diagnose/periods.py:25:32:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/periods.py
+++ b/analyst_iv_diagnose/periods.py
@@ -22,7 +22,7 @@
     """A period text outside the grammar: an ISO date, an `a..b` range of them or an ISO week."""
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class DateRange:
     """A range of calendar days, both ends included."""
 
```

Classification: 

### Windows

#### analyst_iv_diagnose/periods.py:63:18:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/periods.py
+++ b/analyst_iv_diagnose/periods.py
@@ -60,7 +60,7 @@
         return f"{year:04d}-W{week:02d}"
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Windows:
     """The three windows of a run: current against base (W1), base against before (W0)."""
 
```

Classification: 

#### analyst_iv_diagnose/periods.py:63:32:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/periods.py
+++ b/analyst_iv_diagnose/periods.py
@@ -60,7 +60,7 @@
         return f"{year:04d}-W{week:02d}"
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Windows:
     """The three windows of a run: current against base (W1), base against before (W0)."""
 
```

Classification: 
