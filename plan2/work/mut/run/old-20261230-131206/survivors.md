# Survivors

Each survivor is a change that no selected test noticed. Classify it as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## analyst_iv_diagnose/periods.py (2 survivors)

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

## Errors and timeouts (not kills)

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
