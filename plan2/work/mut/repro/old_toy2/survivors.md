# Survivors

Each survivor is a change that no selected test noticed. Classify it as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## tp/calc.py (8 survivors)

### <module>

#### tp/calc.py:3:8:int:10->11

int / 10->11; 5 test functions selected (file), 6 test items ran.

```diff
--- a/tp/calc.py
+++ b/tp/calc.py
@@ -1,6 +1,6 @@
 """toy module for the reviewer"""
 RATES = {"a": 1, "b": 2}
-LIMIT = 10
+LIMIT = 11
 ENABLED = True
 
 
```

Classification: 

### compute

#### tp/calc.py:12:11:return:return-None

return / return-None; 5 test functions selected (file), 6 test items ran.

```diff
--- a/tp/calc.py
+++ b/tp/calc.py
@@ -9,7 +9,7 @@
 
 
 def compute():
-    return LIMIT * 3 + 1
+    return None
 
 
 def spin(n):
```

Classification: 

#### tp/calc.py:12:17:arith:Mult->Div

arith / Mult->Div; 5 test functions selected (file), 6 test items ran.

```diff
--- a/tp/calc.py
+++ b/tp/calc.py
@@ -9,7 +9,7 @@
 
 
 def compute():
-    return LIMIT * 3 + 1
+    return LIMIT / 3 + 1
 
 
 def spin(n):
```

Classification: 

#### tp/calc.py:12:21:arith:Add->Sub

arith / Add->Sub; 5 test functions selected (file), 6 test items ran.

```diff
--- a/tp/calc.py
+++ b/tp/calc.py
@@ -9,7 +9,7 @@
 
 
 def compute():
-    return LIMIT * 3 + 1
+    return LIMIT * 3 - 1
 
 
 def spin(n):
```

Classification: 

#### tp/calc.py:12:23:int:1->0

int / 1->0; 5 test functions selected (file), 6 test items ran.

```diff
--- a/tp/calc.py
+++ b/tp/calc.py
@@ -9,7 +9,7 @@
 
 
 def compute():
-    return LIMIT * 3 + 1
+    return LIMIT * 3 + 0
 
 
 def spin(n):
```

Classification: 

### check

#### tp/calc.py:22:7:cond:if-True

cond / if-True; 1 test functions selected (line), 1 test items ran.

```diff
--- a/tp/calc.py
+++ b/tp/calc.py
@@ -19,7 +19,7 @@
 
 
 def check(x):
-    if x > 3:
+    if True:
         return "big"
     return "small"
 
```

Classification: 

#### tp/calc.py:22:9:cmp:Gt->GtE

cmp / Gt->GtE; 1 test functions selected (line), 1 test items ran.

```diff
--- a/tp/calc.py
+++ b/tp/calc.py
@@ -19,7 +19,7 @@
 
 
 def check(x):
-    if x > 3:
+    if x >= 3:
         return "big"
     return "small"
 
```

Classification: 

#### tp/calc.py:22:11:int:3->4

int / 3->4; 1 test functions selected (line), 1 test items ran.

```diff
--- a/tp/calc.py
+++ b/tp/calc.py
@@ -19,7 +19,7 @@
 
 
 def check(x):
-    if x > 3:
+    if x > 4:
         return "big"
     return "small"
 
```

Classification: 

## Errors and timeouts (not kills)

- `tp/calc.py:16:10:cond:while-True` timeout: 
- `tp/calc.py:17:10:arith:Sub->Add` timeout: 
- `tp/calc.py:17:13:int:1->0` timeout: 
- `tp/calc.py:4:10:bool:True->False` error: no tests ran in 0.01s

## Uncovered (not run: no in-process test executes the line)

- `tp/calc.py`: 24, 28
