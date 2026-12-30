# Survivors

Each survivor is a change that no selected test noticed. Classify it as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## analyst_iv_diagnose/periods.py (4 survivors)

### DateRange

#### analyst_iv_diagnose/periods.py:25:18:bool:True->False

bool / True->False; 333 test functions selected (file), 1723 test items ran.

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

bool / True->False; 333 test functions selected (file), 1723 test items ran.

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

bool / True->False; 333 test functions selected (file), 1723 test items ran.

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

bool / True->False; 333 test functions selected (file), 1723 test items ran.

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
