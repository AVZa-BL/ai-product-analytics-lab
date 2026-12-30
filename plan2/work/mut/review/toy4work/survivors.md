# Survivors

Each survivor is a change that no selected test noticed. Classify it as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## tp/state.py (2 survivors)

### <module>

#### tp/state.py:1:7:int:5->6

int / 5->6; 1 test functions selected (file), 1 test items ran.

```diff
--- a/tp/state.py
+++ b/tp/state.py
@@ -1,4 +1,4 @@
-INIT = 5
+INIT = 6
 STATE = []
 
 
```

Classification: 

### push

#### tp/state.py:6:4:call:pass

call / pass; 1 test functions selected (line), 1 test items ran.

```diff
--- a/tp/state.py
+++ b/tp/state.py
@@ -3,7 +3,7 @@
 
 
 def push():
-    STATE.append(INIT)
+    pass
 
 
 def top():
```

Classification: 

## Errors and timeouts (not kills)

- `tp/state.py:10:11:return:return-None` error: no selected test function can be judged: 1 fail when run alone on the unmutated code (tests/test_state.py::test_b_top_needs_test_a_first)
- `tp/state.py:10:18:int:1->0` error: no selected test function can be judged: 1 fail when run alone on the unmutated code (tests/test_state.py::test_b_top_needs_test_a_first)
