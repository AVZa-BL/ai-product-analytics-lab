# Survivors

18 survivors, 18 confirmed against the whole suite, 0 judged by the selected tests only.

The selected tests are the test functions that executed the changed line (for a line that also ran at import time or in a fixture: every test function that executes any line of the file, plus the tests of the test files named like the module). A test that only CONSUMES a value built elsewhere (in a fixture, a module constant, a cached helper, a file the code wrote) executes no line of the module in its own right and is not selected, so a survivor below may still be killed by the whole suite. Do not classify it before it is confirmed: `mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.

Classify each confirmed survivor as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## analyst_iv_diagnose/cohorts.py (1 survivors)

### _cells

#### analyst_iv_diagnose/cohorts.py:197:35:int:0->1

int / 0->1; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -194,7 +194,7 @@
                 and base.whole
                 and current.whole
                 and base.size > 0
-                and current.size > 0
+                and current.size > 1
             ):
                 wilson_base = wilson(base.kept, base.size, row_level)
                 wilson_current = wilson(current.kept, current.size, row_level)
```

Classification: 

## analyst_iv_diagnose/errors.py (1 survivors)

### InputError.__init__

#### analyst_iv_diagnose/errors.py:20:8:call:pass

call / pass; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/errors.py
+++ b/analyst_iv_diagnose/errors.py
@@ -17,6 +17,6 @@
     """
 
     def __init__(self, message: str, *, problems: Sequence[str] = ()) -> None:
-        super().__init__(message)
+        pass
         self.problems: tuple[str, ...] = tuple(problems)
 
```

Classification: 

## analyst_iv_diagnose/lifecycle.py (1 survivors)

### Transition

#### analyst_iv_diagnose/lifecycle.py:25:32:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/lifecycle.py
+++ b/analyst_iv_diagnose/lifecycle.py
@@ -22,7 +22,7 @@
 }
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Transition:
     """The flows between the players active before and the players active after."""
 
```

Classification: 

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

## analyst_iv_diagnose/problems.py (3 survivors)

### Problem

#### analyst_iv_diagnose/problems.py:23:18:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/problems.py
+++ b/analyst_iv_diagnose/problems.py
@@ -20,7 +20,7 @@
 from analyst_iv_diagnose.ledger import one_line
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Problem:
     """One thing wrong with an answer: a rule code, where, and why."""
 
```

Classification: 

#### analyst_iv_diagnose/problems.py:23:32:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/problems.py
+++ b/analyst_iv_diagnose/problems.py
@@ -20,7 +20,7 @@
 from analyst_iv_diagnose.ledger import one_line
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Problem:
     """One thing wrong with an answer: a rule code, where, and why."""
 
```

Classification: 

### Question

#### analyst_iv_diagnose/problems.py:42:32:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/problems.py
+++ b/analyst_iv_diagnose/problems.py
@@ -39,7 +39,7 @@
 ]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Question:
     """Something the analyst must answer before a readout can be written. Nothing is guessed."""
 
```

Classification: 

## analyst_iv_diagnose/quality.py (1 survivors)

### _blank

#### analyst_iv_diagnose/quality.py:387:36:cond:ifexp-True

cond / ifexp-True; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -384,7 +384,7 @@
     seg: str,
 ) -> Cell:
     """The cell that a row the table lacks would be: blank, of nobody."""
-    unit = units.get(age, "week" if table.cohort_grain == "week" else "day")
+    unit = units.get(age, "week" if True else "day")
     return Cell(
         cohort_start=start, cohort_end=end, age=age, age_unit=unit,
         cohort_size=0, retained=None, dim=dim, seg=seg, line=0,
```

Classification: 

## analyst_iv_diagnose/readers/table.py (1 survivors)

### Table

#### analyst_iv_diagnose/readers/table.py:38:18:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/readers/table.py
+++ b/analyst_iv_diagnose/readers/table.py
@@ -35,7 +35,7 @@
 _DELIMITERS = ((";", "semicolon"), ("\t", "tab"), ("|", "pipe"))
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Table:
     """Every row of a CSV file, cleaned, in file order but for the blank ones (so row i is
     spreadsheet row i + 2 unless a blank row comes before it)."""
```

Classification: 

## analyst_iv_diagnose/repair.py (3 survivors)

### AnswerError.__init__

#### analyst_iv_diagnose/repair.py:34:8:call:pass

call / pass; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/repair.py
+++ b/analyst_iv_diagnose/repair.py
@@ -31,7 +31,7 @@
     """A model answer has the wrong structure; `violations` lists every violation, not the first."""
 
     def __init__(self, violations: Sequence[str]) -> None:
-        super().__init__("; ".join(violations))
+        pass
         self.violations: tuple[str, ...] = tuple(violations)
 
 
```

Classification: 

### Attempt

#### analyst_iv_diagnose/repair.py:38:32:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/repair.py
+++ b/analyst_iv_diagnose/repair.py
@@ -35,7 +35,7 @@
         self.violations: tuple[str, ...] = tuple(violations)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Attempt:
     """One model call: the raw answer, the problems found in it, what was sent back."""
 
```

Classification: 

### RepairResult

#### analyst_iv_diagnose/repair.py:56:32:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/repair.py
+++ b/analyst_iv_diagnose/repair.py
@@ -53,7 +53,7 @@
     attempts: tuple[Attempt, ...]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class RepairResult[T]:
     """The final parsed answer and the problems still present in it."""
 
```

Classification: 

## analyst_iv_diagnose/report.py (1 survivors)

### _fell

#### analyst_iv_diagnose/report.py:233:61:int:0->1

int / 0->1; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -230,7 +230,7 @@
             continue
         keys = parse(entry.location).keys
         if keys["seg"] == "all" and keys["stat"] == "change_pct":
-            return entry.value is not None and entry.value < 0
+            return entry.value is not None and entry.value < 1
     return False
 
 
```

Classification: 

## analyst_iv_diagnose/verify_binding.py (1 survivors)

### _range

#### analyst_iv_diagnose/verify_binding.py:633:39:str:append-X

str / append-X; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -630,7 +630,7 @@
     """D11. A sentence about a segment's range cites that segment's own range entry."""
     ranges = [c for c in cited if c.family == "range"]
     if (
-        sentence.segment in (None, "all")
+        sentence.segment in (None, "allX")
         or not ranges
         or any(c.keys["seg"] == sentence.segment for c in ranges)
     ):
```

Classification: 

## analyst_iv_diagnose/verify_reasons.py (1 survivors)

### _holds

#### analyst_iv_diagnose/verify_reasons.py:458:49:cond:comp-True

cond / comp-True; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -455,7 +455,7 @@
         ):
             written = f"{segment} installs ..." if not_read is None else not_read
             lines.append(("D16", f"installs statement: a rival fits, so write `{written}`"))
-    unchecked = [clause for clause in clauses if _unchecked(clause)]
+    unchecked = [clause for clause in clauses if True]
     lines += [
         ("D16", f"condition 6: name `{phrase}` as not checked, in the words of gate.unread")
         for phrase in gate.unread
```

Classification: 

## Errors and timeouts (not kills)

A timeout is reported only when the same tests, unmutated, finish well inside the limit (`control` below); an `unjudged` error is a mutant that survived the tests that pass alone while others, which fail alone, were left out: confirm it.

- `analyst_iv_diagnose/figures.py:267:9:elem:delete-0` error (17.3 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/readers/table.py:119:10:cond:while-True` timeout (20.4 s, 1 test functions (line); limit 20 s = factor x expected 0.4 s, control 0.4 s): no result in 20 s; the same tests finish in 0.4 s unmutated
- `analyst_iv_diagnose/readers/text.py:25:53:str:append-X` error (20.9 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1

## Uncovered (not run: no in-process test executes the line)

- `analyst_iv_diagnose/vocab.py`: 17, 26
