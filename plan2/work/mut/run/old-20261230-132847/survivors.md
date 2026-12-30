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

## Errors and timeouts (not kills)

- `analyst_iv_diagnose/periods.py:118:51:cmp:NotEq->Eq` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:118:7:cond:if-True` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:120:11:return:return-None` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:17:13:int:7->8` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:18:38:str:append-X` error: E   KeyError: 'week_over_week' (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:18:41:int:7->8` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:18:64:str:append-X` error: E   KeyError: 'day_vs_week_earlier' (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:18:67:int:1->0` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:35:15:return:return-None` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:35:26:arith:Sub->Add` error: E   TypeError: unsupported operand type(s) for +: 'datetime.date' and 'datetime.date' (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:35:45:arith:Add->Sub` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:35:47:int:1->0` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:41:19:return:return-None` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:41:46:arith:Add->Sub` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:41:70:arith:Add->Sub` error: E   assert None is not None (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:75:7:cond:if-False` error: E   analyst_iv_diagnose.periods.PeriodError: '2026-W48' is not an ISO date (YYYY-MM-DD) (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:75:7:cond:if-True` error: E   NameError: name 'week' is not defined (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:76:23:elem:delete-0` error: E   ValueError: not enough values to unpack (expected 2, got 1) (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:76:32:int:1->0` error: E   ValueError: invalid literal for int() with base 10: '2026-W48' (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:76:35:elem:delete-1` error: E   ValueError: not enough values to unpack (expected 2, got 1) (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:76:46:int:2->3` error: E   IndexError: no such group (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:78:55:int:1->0` error: E   ValueError: Invalid day: 0 (range is [1, 7]) (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:79:54:int:7->8` error: E   ValueError: Invalid day: 8 (range is [1, 7]) (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:82:15:return:return-None` error: E   AttributeError: 'NoneType' object has no attribute 'shifted' (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:85:29:cond:ifexp-True` error: E   analyst_iv_diagnose.periods.PeriodError: '' is not an ISO date (YYYY-MM-DD) (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:86:12:cmp:Lt->LtE` error: E   analyst_iv_diagnose.periods.PeriodError: '2026-11-29' ends before it starts (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:86:7:cond:if-True` error: E   analyst_iv_diagnose.periods.PeriodError: '2026-11-23..2026-11-29' ends before it starts (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:88:11:return:return-None` error: E   AttributeError: 'NoneType' object has no attribute 'shifted' (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:93:7:cond:if-False` error: E   analyst_iv_diagnose.periods.PeriodError: '2026-11-23' is not an ISO date (YYYY-MM-DD) (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:93:7:cond:if-True` error: E   NameError: name 'found' is not defined (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:95:19:return:return-None` error: E   TypeError: '<' not supported between instances of 'NoneType' and 'NoneType' (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:95:34:int:1->0` error: E   analyst_iv_diagnose.periods.PeriodError: '2026-11-23' is not an ISO date (YYYY-MM-DD) (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:95:49:int:2->3` error: E   analyst_iv_diagnose.periods.PeriodError: '2026-11-23' is not an ISO date (YYYY-MM-DD) (first output line: ==================================== ERRORS ====================================)
- `analyst_iv_diagnose/periods.py:95:64:int:3->4` error: E   IndexError: no such group (first output line: ==================================== ERRORS ====================================)
