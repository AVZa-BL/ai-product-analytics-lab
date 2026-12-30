# Survivors

13 survivors, 13 confirmed against the whole suite, 0 judged by the selected tests only.

The selected tests are the test functions that executed the changed line (for a line that also ran at import time or in a fixture: every test function that executes any line of the file, plus the tests of the test files named like the module). A test that only CONSUMES a value built elsewhere (in a fixture, a module constant, a cached helper, a file the code wrote) executes no line of the module in its own right and is not selected, so a survivor below may still be killed by the whole suite. Do not classify it before it is confirmed: `mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.

Classify each confirmed survivor as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## analyst_iv_diagnose/diagnose.py (1 survivors)

### DiagnoseResult

#### analyst_iv_diagnose/diagnose.py:115:32:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -112,7 +112,7 @@
     max_repairs: int
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class DiagnoseResult:
     """The run's outcome; an input error, a bug or a model failure is raised, not returned."""
 
```

Classification: 

## analyst_iv_diagnose/events.py (1 survivors)

### Candidates

#### analyst_iv_diagnose/events.py:52:32:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/events.py
+++ b/analyst_iv_diagnose/events.py
@@ -49,7 +49,7 @@
     installs_lag: int | None  # days; None unless the onset and the installs' onset are dates
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Candidates:
     """One entry set of the `candidates` family, per series whose onset is a date."""
 
```

Classification: 

## analyst_iv_diagnose/figures.py (1 survivors)

### _within_the_limit

#### analyst_iv_diagnose/figures.py:304:37:int:7->8

int / 7->8; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -301,7 +301,7 @@
     has at least 8 digits: `html.unescape` writes that character for it too, but it stops with
     ValueError at a reference of more than 4,300 digits."""
     digits = found[1].lstrip("0")
-    return "\ufffd" if len(digits) > 7 else f"&#{digits or '0'};"
+    return "\ufffd" if len(digits) > 8 else f"&#{digits or '0'};"
 
 
 def unescaped(text: str) -> str:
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

## analyst_iv_diagnose/premise.py (1 survivors)

### <module>

#### analyst_iv_diagnose/premise.py:46:8:elem:delete-0

elem / delete-0; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/premise.py
+++ b/analyst_iv_diagnose/premise.py
@@ -43,9 +43,6 @@
 
 _SYSTEM: Final[str] = "\n\n".join(
     [
-        "You read one brief that a person wrote about a metric that moved. You return quotations "
-        "from it and never judgements: you do not say whether the brief is right, how large the "
-        "change was or why it happened.",
         "The brief is given in one data block, one line for each paragraph: its id, the word "
         "parsed, the text of the paragraph and, in brackets, its file and its place. A quotation "
         "is copied from the text of one paragraph without a change: no paraphrase, no joining of "
```

Classification: 

## analyst_iv_diagnose/problems.py (4 survivors)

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

#### analyst_iv_diagnose/problems.py:42:18:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/problems.py
+++ b/analyst_iv_diagnose/problems.py
@@ -39,7 +39,7 @@
 ]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Question:
     """Something the analyst must answer before a readout can be written. Nothing is guessed."""
 
```

Classification: 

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

## analyst_iv_diagnose/readers/docx.py (2 survivors)

### <module>

#### analyst_iv_diagnose/readers/docx.py:32:26:elem:delete-2

elem / delete-2; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/readers/docx.py
+++ b/analyst_iv_diagnose/readers/docx.py
@@ -29,7 +29,7 @@
 MAX_PART = 20_000_000  # bytes of the unzipped text part: the door caps the zipped file, not this
 _W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
 _BLIP = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
-_TRACKED = ("ins", "del", "moveFrom", "moveTo")
+_TRACKED = ("ins", "del", "moveTo")
 _HIDDEN = ("vanish", "specVanish", "webHidden")  # on-off marks of a run or of a paragraph mark
 # What a run writes as an element and not as text: the space of a tab or a break, a hyphen.
 _CHARS = {f"{_W}{tag}": " " for tag in ("tab", "ptab", "br", "cr")} | {f"{_W}noBreakHyphen": "-"}
```

Classification: 

### read_docx

#### analyst_iv_diagnose/readers/docx.py:55:20:cmp:Gt->GtE

cmp / Gt->GtE; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/readers/docx.py
+++ b/analyst_iv_diagnose/readers/docx.py
@@ -52,7 +52,7 @@
         with zipfile.ZipFile(io.BytesIO(data)) as archive:
             with archive.open("word/document.xml") as part:
                 xml = part.read(MAX_PART + 1)  # a part past the cap is not read whole
-        if len(xml) > MAX_PART:
+        if len(xml) >= MAX_PART:
             raise InputError(f"{name}: its text part is larger than {MAX_PART:,} bytes")
         root = SafeElementTree.fromstring(xml)
     except (
```

Classification: 

## analyst_iv_diagnose/readers/retention.py (1 survivors)

### Cell

#### analyst_iv_diagnose/readers/retention.py:33:18:bool:True->False

bool / True->False; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/readers/retention.py
+++ b/analyst_iv_diagnose/readers/retention.py
@@ -30,7 +30,7 @@
 _KINDS: Final = {"day": "a day cohort", "week": "a 7-day cohort"}
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Cell:
     """One row of the file: a cohort, an age and one segment."""
 
```

Classification: 

## analyst_iv_diagnose/verify_claims.py (1 survivors)

### <module>

#### analyst_iv_diagnose/verify_claims.py:235:26:str:append-X

str / append-X; 726 test functions selected (whole-suite), 4481 test items ran. CONFIRMED: the whole suite (726 test functions, 4481 items) does not notice it either.

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -232,7 +232,7 @@
         "bug": ("bug", "bugs"),
         "bots": ("bot", "bots"),
         "telemetry": ("telemetry",),
-        "definition change": ("definition change", "definition changes"),
+        "definition changeX": ("definition change", "definition changes"),
     },
     "other_external": {
         "outage": ("outage", "outages"),
```

Classification: 

## Errors and timeouts (not kills)

A timeout is reported only when the same tests, unmutated, finish well inside the limit (`control` below); an `unjudged` error is a mutant that survived the tests that pass alone while others, which fail alone, were left out: confirm it.

- `analyst_iv_diagnose/errors.py:20:8:call:pass` error (87.4 s, 726 test functions (whole-suite)): ........................................................................ [  1%]

## Uncovered (not run: no in-process test executes the line)

- `analyst_iv_diagnose/vocab.py`: 17, 26
