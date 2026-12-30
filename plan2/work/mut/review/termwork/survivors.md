# Survivors

Each survivor is a change that no selected test noticed. Classify it as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## analyst_iv_diagnose/readers/docx.py (3 survivors)

### DocxRead

#### analyst_iv_diagnose/readers/docx.py:38:32:bool:True->False

bool / True->False; 10 test functions selected (file), 61 test items ran.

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

#### analyst_iv_diagnose/readers/docx.py:62:8:elem:delete-3

elem / delete-3; 2 test functions selected (line), 16 test items ran.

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

elem / delete-4; 2 test functions selected (line), 16 test items ran.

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

## Errors and timeouts (not kills)

- `analyst_iv_diagnose/readers/docx.py:29:11:int:20000000->20000001` timeout: 
- `analyst_iv_diagnose/readers/docx.py:32:26:elem:delete-2` timeout: 
- `analyst_iv_diagnose/readers/docx.py:32:36:elem:delete-3` timeout: 
- `analyst_iv_diagnose/readers/docx.py:38:18:bool:True->False` timeout: 
- `analyst_iv_diagnose/readers/docx.py:55:20:cmp:Gt->GtE` timeout: 
