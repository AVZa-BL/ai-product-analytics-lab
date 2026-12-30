# Survivors

8 survivors, 0 confirmed against the whole suite, 8 judged by the selected tests only.

The selected tests are the test functions that executed the changed line (for a line that also ran at import time or in a fixture: every test function that executes any line of the file, plus the tests of the test files named like the module). A test that only CONSUMES a value built elsewhere (in a fixture, a module constant, a cached helper, a file the code wrote) executes no line of the module in its own right and is not selected, so a survivor below may still be killed by the whole suite. Do not classify it before it is confirmed: `mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.

Classify each confirmed survivor as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## analyst_iv_diagnose/readers/docx.py (8 survivors)

### <module>

#### analyst_iv_diagnose/readers/docx.py:29:11:int:20000000->20000001

int / 20000000->20000001; 10 test functions selected (file), 61 test items ran. NOT CONFIRMED: judged by the 10 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/docx.py
+++ b/analyst_iv_diagnose/readers/docx.py
@@ -26,7 +26,7 @@
 from analyst_iv_diagnose.ledger import Fact
 from analyst_iv_diagnose.readers.text import clean_text
 
-MAX_PART = 20_000_000  # bytes of the unzipped text part: the door caps the zipped file, not this
+MAX_PART = 20000001  # bytes of the unzipped text part: the door caps the zipped file, not this
 _W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
 _BLIP = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
 _TRACKED = ("ins", "del", "moveFrom", "moveTo")
```

Classification: 

#### analyst_iv_diagnose/readers/docx.py:32:26:elem:delete-2

elem / delete-2; 10 test functions selected (file), 61 test items ran. NOT CONFIRMED: judged by the 10 selected test functions only (see the note at the top).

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

#### analyst_iv_diagnose/readers/docx.py:32:36:elem:delete-3

elem / delete-3; 10 test functions selected (file), 61 test items ran. NOT CONFIRMED: judged by the 10 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/docx.py
+++ b/analyst_iv_diagnose/readers/docx.py
@@ -29,7 +29,7 @@
 MAX_PART = 20_000_000  # bytes of the unzipped text part: the door caps the zipped file, not this
 _W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
 _BLIP = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
-_TRACKED = ("ins", "del", "moveFrom", "moveTo")
+_TRACKED = ("ins", "del", "moveFrom")
 _HIDDEN = ("vanish", "specVanish", "webHidden")  # on-off marks of a run or of a paragraph mark
 # What a run writes as an element and not as text: the space of a tab or a break, a hyphen.
 _CHARS = {f"{_W}{tag}": " " for tag in ("tab", "ptab", "br", "cr")} | {f"{_W}noBreakHyphen": "-"}
```

Classification: 

### DocxRead

#### analyst_iv_diagnose/readers/docx.py:38:18:bool:True->False

bool / True->False; 10 test functions selected (file), 61 test items ran. NOT CONFIRMED: judged by the 10 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/docx.py
+++ b/analyst_iv_diagnose/readers/docx.py
@@ -35,7 +35,7 @@
 _CHARS = {f"{_W}{tag}": " " for tag in ("tab", "ptab", "br", "cr")} | {f"{_W}noBreakHyphen": "-"}
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class DocxRead:
     facts: tuple[Fact, ...]
     pictures: int  # pictures in the body: reported, not read
```

Classification: 

#### analyst_iv_diagnose/readers/docx.py:38:32:bool:True->False

bool / True->False; 10 test functions selected (file), 61 test items ran. NOT CONFIRMED: judged by the 10 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/docx.py
+++ b/analyst_iv_diagnose/readers/docx.py
@@ -35,7 +35,7 @@
 _CHARS = {f"{_W}{tag}": " " for tag in ("tab", "ptab", "br", "cr")} | {f"{_W}noBreakHyphen": "-"}
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class DocxRead:
     facts: tuple[Fact, ...]
     pictures: int  # pictures in the body: reported, not read
```

Classification: 

### read_docx

#### analyst_iv_diagnose/readers/docx.py:55:20:cmp:Gt->GtE

cmp / Gt->GtE; 9 test functions selected (line), 42 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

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

#### analyst_iv_diagnose/readers/docx.py:62:8:elem:delete-3

elem / delete-3; 2 test functions selected (line), 16 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/docx.py
+++ b/analyst_iv_diagnose/readers/docx.py
@@ -59,7 +59,6 @@
         zipfile.BadZipFile,
         zlib.error,  # a damaged deflate stream: the archive is whole, the text part is not
         KeyError,
-        NotImplementedError,
         RuntimeError,
         SafeElementTree.ParseError,
         DefusedXmlException,
```

Classification: 

#### analyst_iv_diagnose/readers/docx.py:63:8:elem:delete-4

elem / delete-4; 2 test functions selected (line), 16 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/docx.py
+++ b/analyst_iv_diagnose/readers/docx.py
@@ -60,7 +60,6 @@
         zlib.error,  # a damaged deflate stream: the archive is whole, the text part is not
         KeyError,
         NotImplementedError,
-        RuntimeError,
         SafeElementTree.ParseError,
         DefusedXmlException,
     ) as error:
```

Classification: 
