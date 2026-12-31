# Survivors

711 survivors, 0 confirmed against the whole suite, 711 judged by the selected tests only.

The selected tests are the test functions that executed the changed line (for a line that also ran at import time or in a fixture: every test function that executes any line of the file, plus the tests of the test files named like the module). A test that only CONSUMES a value built elsewhere (in a fixture, a module constant, a cached helper, a file the code wrote) executes no line of the module in its own right and is not selected, so a survivor below may still be killed by the whole suite. Do not classify it before it is confirmed: `mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.

Classify each confirmed survivor as equivalent (the changed program behaves the same: say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are the original, `+` the mutant.

## analyst_iv_diagnose/cli.py (2 survivors)

### build_parser

#### analyst_iv_diagnose/cli.py:144:17:bool:True->False

bool / True->False; 20 test functions selected (line), 41 test items ran. NOT CONFIRMED: judged by the 20 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cli.py
+++ b/analyst_iv_diagnose/cli.py
@@ -141,7 +141,7 @@
     )
     command.add_argument(
         "--out",
-        required=True,
+        required=False,
         metavar="DIR",
         help="where diagnosis.md and diagnosis.json are written",
     )
```

Classification: 

### _diagnose

#### analyst_iv_diagnose/cli.py:223:7:cond:if-True

cond / if-True; 14 test functions selected (line), 29 test items ran. NOT CONFIRMED: judged by the 14 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cli.py
+++ b/analyst_iv_diagnose/cli.py
@@ -220,7 +220,7 @@
         _say(f"analyst-iv-diagnose: error: {error}")
         return EXIT_MODEL
     diagnosis = result.diagnosis
-    if args.replay is not None:  # the command says so: the file holds no record of its origin
+    if True:  # the command says so: the file holds no record of its origin
         diagnosis = replace(diagnosis, replay_origin="hand-written")
     try:
         written = write_outputs(diagnosis, out, force=args.force)
```

Classification: 

## analyst_iv_diagnose/cohorts.py (32 survivors)

### <module>

#### analyst_iv_diagnose/cohorts.py:32:15:int:0->1

int / 0->1; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -29,7 +29,7 @@
 
 # the weakest first: a window is as weak as its weakest cell
 _STRENGTH: Final[dict[str, int]] = {
-    "missing": 0,
+    "missing": 1,
     "not_yet_observable": 1,
     "provisional": 2,
     "observable": 3,
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:33:26:int:1->0

int / 1->0; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -30,7 +30,7 @@
 # the weakest first: a window is as weak as its weakest cell
 _STRENGTH: Final[dict[str, int]] = {
     "missing": 0,
-    "not_yet_observable": 1,
+    "not_yet_observable": 0,
     "provisional": 2,
     "observable": 3,
 }
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:35:18:int:3->4

int / 3->4; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -32,7 +32,7 @@
     "missing": 0,
     "not_yet_observable": 1,
     "provisional": 2,
-    "observable": 3,
+    "observable": 4,
 }
 _TOTAL_LEVEL: Final = 0.95
 _BONFERRONI: Final = 0.05
```

Classification: 

### Interval

#### analyst_iv_diagnose/cohorts.py:42:18:bool:True->False

bool / True->False; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -39,7 +39,7 @@
 _CONTRAST_LEVEL: Final = 95.0
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Interval:
     """A confidence interval; a float because Wilson and Newcombe need a square root."""
 
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:42:32:bool:True->False

bool / True->False; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -39,7 +39,7 @@
 _CONTRAST_LEVEL: Final = 95.0
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Interval:
     """A confidence interval; a float because Wilson and Newcombe need a square root."""
 
```

Classification: 

### RetentionCell

#### analyst_iv_diagnose/cohorts.py:51:18:bool:True->False

bool / True->False; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -48,7 +48,7 @@
     level: float  # 0.95, or 1 - 0.05 / m_seg for a segment
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class RetentionCell:
     """One entry set of the `retention` family: an age and a segment over the two windows."""
 
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:51:32:bool:True->False

bool / True->False; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -48,7 +48,7 @@
     level: float  # 0.95, or 1 - 0.05 / m_seg for a segment
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class RetentionCell:
     """One entry set of the `retention` family: an age and a segment over the two windows."""
 
```

Classification: 

### ContrastResult

#### analyst_iv_diagnose/cohorts.py:77:18:bool:True->False

bool / True->False; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -74,7 +74,7 @@
     absent_row: str | None
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class ContrastResult:
     """One entry set of the `contrast` family: the retention rate before and from an event."""
 
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:77:32:bool:True->False

bool / True->False; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -74,7 +74,7 @@
     absent_row: str | None
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class ContrastResult:
     """One entry set of the `contrast` family: the retention rate before and from an event."""
 
```

Classification: 

### InstallsResult

#### analyst_iv_diagnose/cohorts.py:93:18:bool:True->False

bool / True->False; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -90,7 +90,7 @@
     days_each_side: int  # a multiple of 7; below 7 there is no contrast at all
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class InstallsResult:
     """One entry set of the `installs` family: cohort sizes of the two windows and their timing."""
 
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:93:32:bool:True->False

bool / True->False; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -90,7 +90,7 @@
     days_each_side: int  # a multiple of 7; below 7 there is no contrast at all
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class InstallsResult:
     """One entry set of the `installs` family: cohort sizes of the two windows and their timing."""
 
```

Classification: 

### wilson

#### analyst_iv_diagnose/cohorts.py:127:12:int:0->1

int / 0->1; 55 test functions selected (line), 409 test items ran. NOT CONFIRMED: judged by the 55 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -124,7 +124,7 @@
 
 def wilson(x: int, n: int, level: float = 0.95) -> Interval:
     """The Wilson score interval of x of n; n = 0 raises ValueError."""
-    if n <= 0:
+    if n <= 1:
         raise ValueError("a cohort of no one has no interval")
     z = NormalDist().inv_cdf(1 - (1 - level) / 2)
     p = x / n
```

Classification: 

### older_cells

#### analyst_iv_diagnose/cohorts.py:170:33:cmp:LtE->Lt

cmp / LtE->Lt; 40 test functions selected (line), 365 test items ran. NOT CONFIRMED: judged by the 40 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -167,7 +167,7 @@
     table holds no cohort of that window or of an earlier day. A cohort of the window before that
     the file lacks is a blank cell, so the cell is `missing`: its size and its sum are not said, as
     nothing checked that window's rows, and an absent row is no fault of the sum."""
-    if not any(cell.cohort_start <= windows.before.last for cell in table.cells):
+    if not any(cell.cohort_start < windows.before.last for cell in table.cells):
         return ()
     return _cells(table, header, replace(windows, current=windows.base, base=windows.before), "W0")
 
```

Classification: 

### _cells

#### analyst_iv_diagnose/cohorts.py:182:58:cond:comp-True

cond / comp-True; 52 test functions selected (line), 391 test items ran. NOT CONFIRMED: judged by the 52 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -179,7 +179,7 @@
     older = win == "W0"
     ages = _definition(header)[2]
     segments = _segments(table)
-    segment_values = {dim: [seg for d, seg in segments if d == dim] for dim, _ in segments}
+    segment_values = {dim: [seg for d, seg in segments if True] for dim, _ in segments}
     level = segment_level(len(segments) * len(ages)) if segments else _TOTAL_LEVEL
     cells: list[RetentionCell] = []
     for age in ages:
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:196:32:int:0->1

int / 0->1; 47 test functions selected (line), 385 test items ran. NOT CONFIRMED: judged by the 47 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -193,7 +193,7 @@
                 state in ("observable", "provisional")
                 and base.whole
                 and current.whole
-                and base.size > 0
+                and base.size > 1
                 and current.size > 0
             ):
                 wilson_base = wilson(base.kept, base.size, row_level)
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:197:35:int:0->1

int / 0->1; 47 test functions selected (line), 385 test items ran. NOT CONFIRMED: judged by the 47 selected test functions only (see the note at the top).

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

#### analyst_iv_diagnose/cohorts.py:212:24:boolop:Or->And

boolop / Or->And; 52 test functions selected (line), 391 test items ran. NOT CONFIRMED: judged by the 52 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -209,7 +209,7 @@
                     cohort_size_base=(
                         None
                         if not view.sized(windows.base, dim, seg)
-                        or (older and not view.holds(windows.base, age, dim, seg))
+                        and (older and not view.holds(windows.base, age, dim, seg))
                         else base.size
                     ),
                     cohort_size_current=(
```

Classification: 

### event_contrast

#### analyst_iv_diagnose/cohorts.py:276:42:int:7->8

int / 7->8; 33 test functions selected (line), 350 test items ran. NOT CONFIRMED: judged by the 33 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -273,7 +273,7 @@
     last = max(cell.cohort_end for cell in table.cells)
     view = _View(table, header)
     most = min((event.start - first).days // 7, ((last - event.start).days + 1) // 7)
-    least = math.ceil(CONTRAST_MIN_DAYS / 7)
+    least = math.ceil(CONTRAST_MIN_DAYS / 8)
     for weeks in range(most, least - 1, -1):  # a hole that fewer weeks leave out is no bar
         days = 7 * weeks
         earlier = DateRange(
```

Classification: 

### installs

#### analyst_iv_diagnose/cohorts.py:330:11:cond:if-False

cond / if-False; 37 test functions selected (line), 352 test items ran. NOT CONFIRMED: judged by the 37 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -327,7 +327,7 @@
             name: sum(sizes[cohort] for cohort in view.cohorts(window))
             for name, window in (("base", windows.base), ("current", windows.current))
         }
-        if total["base"] == 0:  # a change from nothing is not a change
+        if False:  # a change from nothing is not a change
             continue
         first_day: date | Literal["none"] | None = None
         days_beyond: int | None = None
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:330:28:int:0->1

int / 0->1; 37 test functions selected (line), 352 test items ran. NOT CONFIRMED: judged by the 37 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -327,7 +327,7 @@
             name: sum(sizes[cohort] for cohort in view.cohorts(window))
             for name, window in (("base", windows.base), ("current", windows.current))
         }
-        if total["base"] == 0:  # a change from nothing is not a change
+        if total["base"] == 1:  # a change from nothing is not a change
             continue
         first_day: date | Literal["none"] | None = None
         days_beyond: int | None = None
```

Classification: 

### _beyond

#### analyst_iv_diagnose/cohorts.py:362:7:cond:if-False

cond / if-False; 36 test functions selected (line), 351 test items ran. NOT CONFIRMED: judged by the 36 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -359,7 +359,7 @@
 def _beyond(daily: dict[date, Fraction], day: date, direction: Direction) -> bool:
     """Whether the cohort of `day` is below (a fall) or above (a rise) that of a week earlier."""
     now, week_earlier = daily.get(day), daily.get(day - timedelta(days=7))
-    if now is None or week_earlier is None:
+    if False:
         return False
     return now < week_earlier if direction == "fall" else now > week_earlier
 
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:362:19:boolop:Or->And

boolop / Or->And; 36 test functions selected (line), 351 test items ran. NOT CONFIRMED: judged by the 36 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -359,7 +359,7 @@
 def _beyond(daily: dict[date, Fraction], day: date, direction: Direction) -> bool:
     """Whether the cohort of `day` is below (a fall) or above (a rise) that of a week earlier."""
     now, week_earlier = daily.get(day), daily.get(day - timedelta(days=7))
-    if now is None or week_earlier is None:
+    if now is None and week_earlier is None:
         return False
     return now < week_earlier if direction == "fall" else now > week_earlier
 
```

Classification: 

### _segments

#### analyst_iv_diagnose/cohorts.py:378:49:elem:delete-0

elem / delete-0; 59 test functions selected (line), 403 test items ran. NOT CONFIRMED: judged by the 59 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -375,7 +375,7 @@
 def _segments(table: RetentionTable) -> tuple[tuple[str, str], ...]:
     """Each (column, value) of a segment row, by the order of the columns and then the value."""
     found = {(cell.dim, cell.seg) for cell in table.cells if cell.dim is not None}
-    return tuple(sorted(found, key=lambda pair: (table.segment_columns.index(pair[0]), pair[1])))
+    return tuple(sorted(found, key=lambda pair: (pair[1],)))
 
 
 @dataclass(frozen=True)
```

Classification: 

### _Window

#### analyst_iv_diagnose/cohorts.py:381:18:bool:True->False

bool / True->False; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -378,7 +378,7 @@
     return tuple(sorted(found, key=lambda pair: (table.segment_columns.index(pair[0]), pair[1])))
 
 
-@dataclass(frozen=True)
+@dataclass(frozen=False)
 class _Window:
     """The cells of one row of the table over a window: the weakest state, the sums of what is
     there, and whether every cell of the window is there with its count."""
```

Classification: 

### _View.cohorts

#### analyst_iv_diagnose/cohorts.py:415:15:cond:if-True

cond / if-True; 4 test functions selected (line), 6 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -412,7 +412,7 @@
         window itself when it is not whole weeks)."""
         if self.table.cohort_grain == "week":
             weeks, rest = divmod(window.days, 7)
-            if weeks and not rest:
+            if True:
                 starts = (window.first + timedelta(days=7 * n) for n in range(weeks))
                 return tuple((start, start + timedelta(days=6)) for start in starts)
             return ((window.first, window.last),)
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:415:21:boolop:And->Or

boolop / And->Or; 4 test functions selected (line), 6 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -412,7 +412,7 @@
         window itself when it is not whole weeks)."""
         if self.table.cohort_grain == "week":
             weeks, rest = divmod(window.days, 7)
-            if weeks and not rest:
+            if weeks or not rest:
                 starts = (window.first + timedelta(days=7 * n) for n in range(weeks))
                 return tuple((start, start + timedelta(days=6)) for start in starts)
             return ((window.first, window.last),)
```

Classification: 

### _View._blank

#### analyst_iv_diagnose/cohorts.py:452:63:int:0->1

int / 0->1; 43 test functions selected (line), 367 test items ran. NOT CONFIRMED: judged by the 43 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -449,7 +449,7 @@
             cohort_end=end,
             age=age,
             age_unit=self.units.get(age, "day"),
-            cohort_size=self.sizes.get((start, end, dim, seg), 0),  # a row of another age
+            cohort_size=self.sizes.get((start, end, dim, seg), 1),  # a row of another age
             retained=None,
             dim=dim,
             seg=seg,
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:456:17:int:0->1

int / 0->1; 43 test functions selected (line), 367 test items ran. NOT CONFIRMED: judged by the 43 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -453,7 +453,7 @@
             retained=None,
             dim=dim,
             seg=seg,
-            line=0,
+            line=1,
         )
 
     def first_absent(
```

Classification: 

### _View.first_absent

#### analyst_iv_diagnose/cohorts.py:460:88:bool:False->True

bool / False->True; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -457,7 +457,7 @@
         )
 
     def first_absent(
-        self, windows: Windows, age: int, dim: str, values: list[str], *, older: bool = False
+        self, windows: Windows, age: int, dim: str, values: list[str], *, older: bool = True
     ) -> str | None:
         """The first row, of the `all` row and the rows of `dim`, that a cohort of the two windows
         lacks, as `2026-11-25 D1 platform=Android`; None when none is lacking. A row of a cohort
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:466:23:elem:delete-0

elem / delete-0; 49 test functions selected (line), 388 test items ran. NOT CONFIRMED: judged by the 49 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -463,7 +463,7 @@
         lacks, as `2026-11-25 D1 platform=Android`; None when none is lacking. A row of a cohort
         that is not yet due is not lacking: its cell is not yet observable, as for any blank cell.
         For the older pair (`older`) the window before is not read."""
-        for window in (windows.base, windows.current):
+        for window in (windows.current,):
             if older and window is windows.base:
                 continue
             for start, end in self.cohorts(window):
```

Classification: 

### _View.segment_sum

#### analyst_iv_diagnose/cohorts.py:479:88:bool:False->True

bool / False->True; 76 test functions selected (file), 454 test items ran. NOT CONFIRMED: judged by the 76 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -476,7 +476,7 @@
         return None
 
     def segment_sum(
-        self, windows: Windows, age: int, dim: str, values: list[str], *, older: bool = False
+        self, windows: Windows, age: int, dim: str, values: list[str], *, older: bool = True
     ) -> bool | None:
         """Whether, for every cohort of both windows, the rows of `dim` add to the `all` row. A row
         that a cohort lacks fails the sum (`first_absent`), unless the cohort is not yet due; a
```

Classification: 

#### analyst_iv_diagnose/cohorts.py:496:50:cond:comp-True

cond / comp-True; 48 test functions selected (line), 387 test items ran. NOT CONFIRMED: judged by the 48 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/cohorts.py
+++ b/analyst_iv_diagnose/cohorts.py
@@ -493,7 +493,7 @@
                 if total is None or any(part is None for part in parts):
                     unread = True  # a cohort not yet due, or the window before of the older pair
                     continue
-                rows = [part for part in parts if part is not None]
+                rows = [part for part in parts if True]
                 if sum(part.cohort_size for part in rows) != total.cohort_size:
                     return False
                 kept = [total.retained, *(part.retained for part in rows)]
```

Classification: 

## analyst_iv_diagnose/computed_table.py (22 survivors)

### Computed

#### analyst_iv_diagnose/computed_table.py:50:18:bool:True->False

bool / True->False; 197 test functions selected (file), 1355 test items ran. NOT CONFIRMED: judged by the 197 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -47,7 +47,7 @@
 FILE: Final[str] = "analyst-iv-diagnose"  # the `file` of every computed entry
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Computed:
     """Every typed result of one run. The fields of the later families default to empty."""
 
```

Classification: 

#### analyst_iv_diagnose/computed_table.py:50:32:bool:True->False

bool / True->False; 197 test functions selected (file), 1355 test items ran. NOT CONFIRMED: judged by the 197 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -47,7 +47,7 @@
 FILE: Final[str] = "analyst-iv-diagnose"  # the `file` of every computed entry
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Computed:
     """Every typed result of one run. The fields of the later families default to empty."""
 
```

Classification: 

### _written

#### analyst_iv_diagnose/computed_table.py:121:37:int:1->0

int / 1->0; 197 test functions selected (file), 1355 test items ran. NOT CONFIRMED: judged by the 197 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -118,7 +118,7 @@
     sign."""
     decimals, scale, _, _ = _CLASSES[klass]
     exact = Decimal(repr(float(value))) * scale
-    rounded = exact.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
+    rounded = exact.quantize(Decimal(0).scaleb(-decimals), rounding=ROUND_HALF_UP)
     return abs(rounded) if rounded == 0 else rounded
 
 
```

Classification: 

### label_of

#### analyst_iv_diagnose/computed_table.py:163:32:boolop:And->Or

boolop / And->Or; 11 test functions selected (line), 392 test items ran. NOT CONFIRMED: judged by the 11 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -160,7 +160,7 @@
 def label_of(location: str) -> str:
     """The label: metric, segment, window in words, age, event and stat with its unit."""
     loc = parse(location)
-    if loc.kind == "parameters" and loc.keys["stat"] == "value":
+    if loc.kind == "parameters" or loc.keys["stat"] == "value":
         return _label(location, _PARAMETER_CLASS[loc.keys["name"]])
     return _label(location, stat_class(loc.kind, loc.keys["stat"]))
 
```

Classification: 

### segment_names

#### analyst_iv_diagnose/computed_table.py:232:40:cond:ifexp-False

cond / ifexp-False; 197 test functions selected (file), 1355 test items ran. NOT CONFIRMED: judged by the 197 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -229,7 +229,7 @@
     """The segments that the ledger holds entries of, as a split writes them (`platform=iOS`): the
     largest rows of each dimension's split, with no crossed cell and no `(other)`. The splits of
     the retention at an age that is not the headline's are not named: they hold the same names."""
-    head = computed.movements[0].age if computed.movements else None
+    head = computed.movements[0].age if False else None
     return tuple(
         row.seg
         for splits in (
```

Classification: 

#### analyst_iv_diagnose/computed_table.py:232:40:cond:ifexp-True

cond / ifexp-True; 197 test functions selected (file), 1355 test items ran. NOT CONFIRMED: judged by the 197 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -229,7 +229,7 @@
     """The segments that the ledger holds entries of, as a split writes them (`platform=iOS`): the
     largest rows of each dimension's split, with no crossed cell and no `(other)`. The splits of
     the retention at an age that is not the headline's are not named: they hold the same names."""
-    head = computed.movements[0].age if computed.movements else None
+    head = computed.movements[0].age if True else None
     return tuple(
         row.seg
         for splits in (
```

Classification: 

### _entries

#### analyst_iv_diagnose/computed_table.py:283:17:bool:False->True

bool / False->True; 197 test functions selected (file), 1355 test items ran. NOT CONFIRMED: judged by the 197 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -280,7 +280,7 @@
     keys: Mapping[str, str],
     values: Mapping[str, object],
     *,
-    rate: bool = False,
+    rate: bool = True,
     whole: bool = True,
 ) -> list[Fact]:
     """The entries of one location: the statistics of the family that `values` holds, in the order
```

Classification: 

#### analyst_iv_diagnose/computed_table.py:284:18:bool:True->False

bool / True->False; 197 test functions selected (file), 1355 test items ran. NOT CONFIRMED: judged by the 197 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -281,7 +281,7 @@
     values: Mapping[str, object],
     *,
     rate: bool = False,
-    whole: bool = True,
+    whole: bool = False,
 ) -> list[Fact]:
     """The entries of one location: the statistics of the family that `values` holds, in the order
     of the family's list. A value of None is undefined and has no entry; `_BLANK` is an entry with
```

Classification: 

### _ratio_keys

#### analyst_iv_diagnose/computed_table.py:388:19:boolop:Or->And

boolop / Or->And; 48 test functions selected (line), 369 test items ran. NOT CONFIRMED: judged by the 48 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -385,7 +385,7 @@
 
 def _ratio_keys(computed: Computed, age: int | None) -> dict[str, str]:
     """The keys of a ratio split: the headline's metric, or the retention's at its age."""
-    if age is None or computed.header.retention is None:
+    if age is None and computed.header.retention is None:
         return {"metric": computed.header.metric, "win": "W1"}
     return {"metric": computed.header.retention.metric, "win": "W1", "age": str(age)}
 
```

Classification: 

### _other

#### analyst_iv_diagnose/computed_table.py:470:13:int:0->1

int / 0->1; 8 test functions selected (line), 15 test items ran. NOT CONFIRMED: judged by the 8 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -467,7 +467,7 @@
         share_of_change=change / net if shared else None,
         share_base=base / base_total,
         share_current=current / current_total,
-        rank=0,  # the rest has no rank entry
+        rank=1,  # the rest has no rank entry
     )
 
 
```

Classification: 

### _whole

#### analyst_iv_diagnose/computed_table.py:482:12:elem:delete-0

elem / delete-0; 48 test functions selected (line), 369 test items ran. NOT CONFIRMED: judged by the 48 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -479,7 +479,6 @@
         for split in splits
         for row in split.rows
         for count in (
-            row.numerator_base,
             row.numerator_current,
             row.denominator_base,
             row.denominator_current,
```

Classification: 

#### analyst_iv_diagnose/computed_table.py:484:12:elem:delete-2

elem / delete-2; 48 test functions selected (line), 369 test items ran. NOT CONFIRMED: judged by the 48 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -481,7 +481,6 @@
         for count in (
             row.numerator_base,
             row.numerator_current,
-            row.denominator_base,
             row.denominator_current,
         )
     )
```

Classification: 

#### analyst_iv_diagnose/computed_table.py:484:32:elem:delete-3

elem / delete-3; 48 test functions selected (line), 369 test items ran. NOT CONFIRMED: judged by the 48 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -482,7 +482,6 @@
             row.numerator_base,
             row.numerator_current,
             row.denominator_base,
-            row.denominator_current,
         )
     )
 
```

Classification: 

### _ratio_other

#### analyst_iv_diagnose/computed_table.py:539:13:int:0->1

int / 0->1; 5 test functions selected (line), 11 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -536,7 +536,7 @@
         rate_term_pp=total("rate_term_pp"),
         share_base=total("share_base"),
         share_current=total("share_current"),
-        rank=0,
+        rank=1,
     )
 
 
```

Classification: 

### ratio_cells

#### analyst_iv_diagnose/computed_table.py:559:11:cond:comp-True

cond / comp-True; 16 test functions selected (line), 28 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -556,7 +556,7 @@
         for split in computed.ratio
         if split.dim == dim and split.age == age
         for row in split.rows
-        if row.seg not in shown
+        if True
     }
 
 
```

Classification: 

### _events

#### analyst_iv_diagnose/computed_table.py:658:48:cond:ifexp-True

cond / ifexp-True; 197 test functions selected (file), 1355 test items ran. NOT CONFIRMED: judged by the 197 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -655,7 +655,7 @@
     file gives them (the end only when the file gives it)."""
     written = []
     for event in computed.events:
-        days = f"{event.start}..{event.end}" if event.end_given else f"{event.start}"
+        days = f"{event.start}..{event.end}" if True else f"{event.start}"
         line = f"{event.id} | {days} | {event.kind} | {event.scope.text()} | {event.text}"
         values = {
             "description": line,
```

Classification: 

### _relations

#### analyst_iv_diagnose/computed_table.py:692:25:str:append-X

str / append-X; 45 test functions selected (line), 866 test items ran. NOT CONFIRMED: judged by the 45 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -689,7 +689,7 @@
             "scope_moved": found.scope_moved,
             "overlaps": found.overlaps,
             "overlaps_in_scope": found.overlaps_in_scope,
-            "installs_lag": found.installs_lag,
+            "installs_lagX": found.installs_lag,
         }
         written += _entries("relation", keys, values)
     return written
```

Classification: 

### _retention

#### analyst_iv_diagnose/computed_table.py:809:28:boolop:And->Or

boolop / And->Or; 33 test functions selected (line), 347 test items ran. NOT CONFIRMED: judged by the 33 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -806,7 +806,7 @@
             if cell.segment_sum
             else "no",
         }
-        if cell.wilson_base and cell.wilson_current and cell.newcombe:
+        if cell.wilson_base or cell.wilson_current or cell.newcombe:
             values |= {
                 "retained_base": cell.retained_base,
                 "retained_current": cell.retained_current,
```

Classification: 

### _installs

#### analyst_iv_diagnose/computed_table.py:840:27:str:append-X

str / append-X; 32 test functions selected (line), 346 test items ran. NOT CONFIRMED: judged by the 32 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -837,7 +837,7 @@
             "change_pct": found.change_pct,
             f"first_day_{side}_base": found.first_day_below_base,
             f"days_{side}_base": found.days_below_base,
-            "installs_onset": None if found.installs_onset is None else found.installs_onset.onset,
+            "installs_onsetX": None if found.installs_onset is None else found.installs_onset.onset,
         }
         written += _entries("installs", keys, values)
     return written
```

Classification: 

#### analyst_iv_diagnose/computed_table.py:840:38:cond:ifexp-True

cond / ifexp-True; 32 test functions selected (line), 346 test items ran. NOT CONFIRMED: judged by the 32 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -837,7 +837,7 @@
             "change_pct": found.change_pct,
             f"first_day_{side}_base": found.first_day_below_base,
             f"days_{side}_base": found.days_below_base,
-            "installs_onset": None if found.installs_onset is None else found.installs_onset.onset,
+            "installs_onset": None if True else found.installs_onset.onset,
         }
         written += _entries("installs", keys, values)
     return written
```

Classification: 

### _contrasts

#### analyst_iv_diagnose/computed_table.py:857:42:arith:Div->Mult

arith / Div->Mult; 8 test functions selected (line), 276 test items ran. NOT CONFIRMED: judged by the 8 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -854,7 +854,7 @@
             "change_pp": found.change_pp,
             "low": found.low,
             "high": found.high,
-            "interval_level": found.level / 100,
+            "interval_level": found.level * 100,
             "days_each_side": found.days_each_side,
         }
         written += _entries("contrast", keys, values)
```

Classification: 

#### analyst_iv_diagnose/computed_table.py:857:44:int:100->101

int / 100->101; 8 test functions selected (line), 276 test items ran. NOT CONFIRMED: judged by the 8 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/computed_table.py
+++ b/analyst_iv_diagnose/computed_table.py
@@ -854,7 +854,7 @@
             "change_pp": found.change_pp,
             "low": found.low,
             "high": found.high,
-            "interval_level": found.level / 100,
+            "interval_level": found.level / 101,
             "days_each_side": found.days_each_side,
         }
         written += _entries("contrast", keys, values)
```

Classification: 

## analyst_iv_diagnose/decompose.py (24 survivors)

### AdditiveRow

#### analyst_iv_diagnose/decompose.py:35:18:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -32,7 +32,7 @@
 Measure = Callable[[Row], Fraction | None]  # what a row counts; None when it counts nothing
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class AdditiveRow:
     """One segment of an additive split."""
 
```

Classification: 

#### analyst_iv_diagnose/decompose.py:35:32:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -32,7 +32,7 @@
 Measure = Callable[[Row], Fraction | None]  # what a row counts; None when it counts nothing
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class AdditiveRow:
     """One segment of an additive split."""
 
```

Classification: 

### AdditiveSplit

#### analyst_iv_diagnose/decompose.py:51:18:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -48,7 +48,7 @@
     rank: int  # by absolute change, ties by name
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class AdditiveSplit:
     """The split of an additive headline by one dimension, or by the crossed cells."""
 
```

Classification: 

#### analyst_iv_diagnose/decompose.py:51:32:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -48,7 +48,7 @@
     rank: int  # by absolute change, ties by name
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class AdditiveSplit:
     """The split of an additive headline by one dimension, or by the crossed cells."""
 
```

Classification: 

### RatioRow

#### analyst_iv_diagnose/decompose.py:62:18:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -59,7 +59,7 @@
     shares_withheld: bool  # gross_floor withholds the shares of the whole dimension
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class RatioRow:
     """One segment of a ratio split."""
 
```

Classification: 

#### analyst_iv_diagnose/decompose.py:62:32:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -59,7 +59,7 @@
     shares_withheld: bool  # gross_floor withholds the shares of the whole dimension
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class RatioRow:
     """One segment of a ratio split."""
 
```

Classification: 

### RatioSplit

#### analyst_iv_diagnose/decompose.py:80:18:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -77,7 +77,7 @@
     rank: int  # by absolute rate term
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class RatioSplit:
     """The split of a ratio headline by one dimension, or by the crossed cells."""
 
```

Classification: 

#### analyst_iv_diagnose/decompose.py:80:32:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -77,7 +77,7 @@
     rank: int  # by absolute rate term
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class RatioSplit:
     """The split of a ratio headline by one dimension, or by the crossed cells."""
 
```

Classification: 

### TotalEffects

#### analyst_iv_diagnose/decompose.py:93:18:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -90,7 +90,7 @@
     age: int | None = None  # the retention age, set by the caller of a retention split
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class TotalEffects:
     """What the numerator and what the denominator contributed to a ratio's change."""
 
```

Classification: 

#### analyst_iv_diagnose/decompose.py:93:32:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -90,7 +90,7 @@
     age: int | None = None  # the retention age, set by the caller of a retention split
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class TotalEffects:
     """What the numerator and what the denominator contributed to a ratio's change."""
 
```

Classification: 

### FunnelStep

#### analyst_iv_diagnose/decompose.py:101:18:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -98,7 +98,7 @@
     denominator_effect_pp: Fraction
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class FunnelStep:
     """One conversion step of a funnel headline."""
 
```

Classification: 

#### analyst_iv_diagnose/decompose.py:101:32:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -98,7 +98,7 @@
     denominator_effect_pp: Fraction
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class FunnelStep:
     """One conversion step of a funnel headline."""
 
```

Classification: 

### Movement

#### analyst_iv_diagnose/decompose.py:111:18:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -108,7 +108,7 @@
     contribution_pp: Fraction  # exact Shapley value over the subsets of the other steps
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Movement:
     """One entry set of the `movement` family."""
 
```

Classification: 

#### analyst_iv_diagnose/decompose.py:111:32:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -108,7 +108,7 @@
     contribution_pp: Fraction  # exact Shapley value over the subsets of the other steps
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Movement:
     """One entry set of the `movement` family."""
 
```

Classification: 

### Analysis

#### analyst_iv_diagnose/decompose.py:125:18:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -122,7 +122,7 @@
     change_pp: Fraction | None  # ratio, funnel and retention
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Analysis:
     """The typed results of one run on the breakdown."""
 
```

Classification: 

#### analyst_iv_diagnose/decompose.py:125:32:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -122,7 +122,7 @@
     change_pp: Fraction | None  # ratio, funnel and retention
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Analysis:
     """The typed results of one run on the breakdown."""
 
```

Classification: 

### shapley

#### analyst_iv_diagnose/decompose.py:215:44:cmp:In->NotIn

cmp / In->NotIn; 9 test functions selected (line), 14 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -212,7 +212,7 @@
         for size in range(count):
             weight = Fraction(factorial(size) * factorial(count - size - 1), factorial(count))
             for moved in combinations(others, size):
-                rest = prod(current[i] if i in moved else base[i] for i in others)
+                rest = prod(current[i] if i not in moved else base[i] for i in others)
                 total += weight * rest * (current[k] - base[k])
         values.append(total)
     return tuple(values)
```

Classification: 

### funnel

#### analyst_iv_diagnose/decompose.py:234:78:bool:True->False

bool / True->False; 7 test functions selected (line), 10 test items ran. NOT CONFIRMED: judged by the 7 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -231,7 +231,7 @@
     shares = shapley(base, current)
     return tuple(
         FunnelStep(step=step, rate_base=b, rate_current=c, contribution_pp=share)
-        for step, b, c, share in zip(steps[1:], base, current, shares, strict=True)
+        for step, b, c, share in zip(steps[1:], base, current, shares, strict=False)
     )
 
 
```

Classification: 

### _analyse_funnel

#### analyst_iv_diagnose/decompose.py:350:66:cond:comp-True

cond / comp-True; 5 test functions selected (line), 7 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -347,7 +347,7 @@
         effects=None,
         funnel=steps,
         daily={key: days for key, days in rates.items() if key == "all"},  # the others are summed
-        denominators={key: days for key, days in users.items() if key == "all"},
+        denominators={key: days for key, days in users.items() if True},
     )
 
 
```

Classification: 

### _cell_name

#### analyst_iv_diagnose/decompose.py:474:84:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -471,7 +471,7 @@
 def _cell_name(dimensions: tuple[str, ...], cell: Cell) -> str:
     """A crossed cell as the ledger names it: `platform=iOS;country=US`."""
     return ";".join(
-        f"{dimension}={value}" for dimension, value in zip(dimensions, cell, strict=True)
+        f"{dimension}={value}" for dimension, value in zip(dimensions, cell, strict=False)
     )
 
 
```

Classification: 

### _ratio_split

#### analyst_iv_diagnose/decompose.py:546:63:int:1->0

int / 1->0; 53 test functions selected (line), 373 test items ran. NOT CONFIRMED: judged by the 53 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -543,7 +543,7 @@
     denominator in one window only takes its rate from the other, so that it has a mix term
     and no rate term."""
     held = {seg: (_add(base, group), _add(current, group)) for seg, group in parts.items()}
-    held = {seg: pair for seg, pair in held.items() if pair[0][1] or pair[1][1]}
+    held = {seg: pair for seg, pair in held.items() if pair[0][0] or pair[1][1]}
     base_total = sum((b0 for (_, b0), _ in held.values()), start=Fraction(0))
     current_total = sum((b1 for _, (_, b1) in held.values()), start=Fraction(0))
     rows = []
```

Classification: 

#### analyst_iv_diagnose/decompose.py:571:21:int:0->1

int / 0->1; 53 test functions selected (line), 373 test items ran. NOT CONFIRMED: judged by the 53 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -568,7 +568,7 @@
                 rate_term_pp=rate,
                 share_base=w0,
                 share_current=w1,
-                rank=0,
+                rank=1,
             )
         )
     ranked = sorted(rows, key=lambda row: (-abs(row.rate_term_pp), row.seg))
```

Classification: 

### _daily_sums

#### analyst_iv_diagnose/decompose.py:616:81:bool:True->False

bool / True->False; 156 test functions selected (file), 1069 test items ran. NOT CONFIRMED: judged by the 156 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -613,7 +613,7 @@
         if has_total and row.dims == total_row:
             keys = ["all"]
         else:
-            keys = [f"{d}={v}" for d, v in zip(data.dimensions, row.dims, strict=True)]
+            keys = [f"{d}={v}" for d, v in zip(data.dimensions, row.dims, strict=False)]
             if not has_total:
                 keys.append("all")
         for key in keys:
```

Classification: 

### _daily_rates

#### analyst_iv_diagnose/decompose.py:632:55:int:0->1

int / 0->1; 7 test functions selected (line), 9 test items ran. NOT CONFIRMED: judged by the 7 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/decompose.py
+++ b/analyst_iv_diagnose/decompose.py
@@ -629,7 +629,7 @@
     neither."""
     over = {key: {day: held for day, held in days.items() if held} for key, days in bottoms.items()}
     rates = {
-        key: {day: tops.get(key, {}).get(day, Fraction(0)) / held for day, held in days.items()}
+        key: {day: tops.get(key, {}).get(day, Fraction(1)) / held for day, held in days.items()}
         for key, days in over.items()
     }
     return rates, over
```

Classification: 

## analyst_iv_diagnose/diagnose.py (43 survivors)

### DiagnoseRequest

#### analyst_iv_diagnose/diagnose.py:104:18:bool:True->False

bool / True->False; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -101,7 +101,7 @@
 )
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class DiagnoseRequest:
     """What the command line asked for."""
 
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:104:32:bool:True->False

bool / True->False; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -101,7 +101,7 @@
 )
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class DiagnoseRequest:
     """What the command line asked for."""
 
```

Classification: 

### DiagnoseResult

#### analyst_iv_diagnose/diagnose.py:115:18:bool:True->False

bool / True->False; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -112,7 +112,7 @@
     max_repairs: int
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class DiagnoseResult:
     """The run's outcome; an input error, a bug or a model failure is raised, not returned."""
 
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:115:32:bool:True->False

bool / True->False; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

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

### Prepared

#### analyst_iv_diagnose/diagnose.py:124:18:bool:True->False

bool / True->False; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -121,7 +121,7 @@
     questions: tuple[Question, ...]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Prepared:
     """The first half of the pipeline: everything up to and including the gates, no model."""
 
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:124:32:bool:True->False

bool / True->False; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -121,7 +121,7 @@
     questions: tuple[Question, ...]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Prepared:
     """The first half of the pipeline: everything up to and including the gates, no model."""
 
```

Classification: 

### prepare

#### analyst_iv_diagnose/diagnose.py:233:23:elem:delete-0

elem / delete-0; 26 test functions selected (line), 331 test items ran. NOT CONFIRMED: judged by the 26 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -230,7 +230,7 @@
             computed = replace(
                 computed,
                 movements=(*computed.movements, *movements),
-                ratio=(*computed.ratio, *splits),
+                ratio=(*splits,),
             )
         computed = _with_retention(computed, table, events or ())
     if events:
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:238:7:cond:if-True

cond / if-True; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -235,7 +235,7 @@
         computed = _with_retention(computed, table, events or ())
     if events:
         computed = _with_log(computed, events)
-    if table is not None:
+    if True:
         computed = _with_retention_ranges(computed, table)
     assert computed is not None  # a header either has a breakdown or reads the retention table
     if premise is not None:
```

Classification: 

### run_diagnosis

#### analyst_iv_diagnose/diagnose.py:269:38:boolop:Or->And

boolop / Or->And; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -266,7 +266,7 @@
     model = None if request.no_model else proposer
     prepared = prepare(request)
     logs: tuple[AttemptLog, ...] = ()
-    stopped = prepared.header is None or prepared.gates is None  # a question stops the run
+    stopped = prepared.header is None and prepared.gates is None  # a question stops the run
     if model is not None and "brief" in request.paths and not stopped:
         quotes, log = run_premise(
             prepared.inputs.ledger,
```

Classification: 

### _with_log

#### analyst_iv_diagnose/diagnose.py:364:50:cond:ifexp-True

cond / ifexp-True; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -361,7 +361,7 @@
         # the total has its range already, and a scope of two dimensions names no series
         if seg == "all" or seg not in computed.daily:
             continue
-        rates = computed.denominators.get(seg) if kind == "rate" else None
+        rates = computed.denominators.get(seg) if True else None
         try:
             ranges.append(
                 series_range(
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:364:50:cond:ifexp-False

cond / ifexp-False; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -361,7 +361,7 @@
         # the total has its range already, and a scope of two dimensions names no series
         if seg == "all" or seg not in computed.daily:
             continue
-        rates = computed.denominators.get(seg) if kind == "rate" else None
+        rates = computed.denominators.get(seg) if False else None
         try:
             ranges.append(
                 series_range(
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:364:55:cmp:Eq->NotEq

cmp / Eq->NotEq; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -361,7 +361,7 @@
         # the total has its range already, and a scope of two dimensions names no series
         if seg == "all" or seg not in computed.daily:
             continue
-        rates = computed.denominators.get(seg) if kind == "rate" else None
+        rates = computed.denominators.get(seg) if kind != "rate" else None
         try:
             ranges.append(
                 series_range(
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:364:63:str:append-X

str / append-X; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -361,7 +361,7 @@
         # the total has its range already, and a scope of two dimensions names no series
         if seg == "all" or seg not in computed.daily:
             continue
-        rates = computed.denominators.get(seg) if kind == "rate" else None
+        rates = computed.denominators.get(seg) if kind == "rateX" else None
         try:
             ranges.append(
                 series_range(
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:381:68:elem:delete-0

elem / delete-0; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -378,7 +378,7 @@
         except ValueError:  # a day missing, an older window of 0
             continue
     computed = replace(
-        computed, events=events, coverage=coverage(events), ranges=(*computed.ranges, *ranges)
+        computed, events=events, coverage=coverage(events), ranges=(*ranges,)
     )
     head = next((r for r in total_ranges(computed) if r.win == "W1"), None)
     if kind != "additive" or not day_grain or head is None or head.rank.position != "beyond_all":
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:383:54:cond:comp-True

cond / comp-True; 104 test functions selected (file), 963 test items ran. NOT CONFIRMED: judged by the 104 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -380,7 +380,7 @@
     computed = replace(
         computed, events=events, coverage=coverage(events), ranges=(*computed.ranges, *ranges)
     )
-    head = next((r for r in total_ranges(computed) if r.win == "W1"), None)
+    head = next((r for r in total_ranges(computed) if True), None)
     if kind != "additive" or not day_grain or head is None or head.rank.position != "beyond_all":
         return computed
     way: Direction = "fall" if head.rank.current < 0 else "rise"
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:386:31:cond:ifexp-True

cond / ifexp-True; 43 test functions selected (line), 860 test items ran. NOT CONFIRMED: judged by the 43 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -383,7 +383,7 @@
     head = next((r for r in total_ranges(computed) if r.win == "W1"), None)
     if kind != "additive" or not day_grain or head is None or head.rank.position != "beyond_all":
         return computed
-    way: Direction = "fall" if head.rank.current < 0 else "rise"
+    way: Direction = "fall" if True else "rise"
     onsets: dict[str, OnsetResult] = {"all": head.onset} if head.onset is not None else {}
     for found in ranges:
         onsets[found.seg] = find_onset(computed.daily[found.seg], computed.windows, direction=way)
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:386:49:cmp:Lt->LtE

cmp / Lt->LtE; 43 test functions selected (line), 860 test items ran. NOT CONFIRMED: judged by the 43 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -383,7 +383,7 @@
     head = next((r for r in total_ranges(computed) if r.win == "W1"), None)
     if kind != "additive" or not day_grain or head is None or head.rank.position != "beyond_all":
         return computed
-    way: Direction = "fall" if head.rank.current < 0 else "rise"
+    way: Direction = "fall" if head.rank.current <= 0 else "rise"
     onsets: dict[str, OnsetResult] = {"all": head.onset} if head.onset is not None else {}
     for found in ranges:
         onsets[found.seg] = find_onset(computed.daily[found.seg], computed.windows, direction=way)
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:386:51:int:0->1

int / 0->1; 43 test functions selected (line), 860 test items ran. NOT CONFIRMED: judged by the 43 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -383,7 +383,7 @@
     head = next((r for r in total_ranges(computed) if r.win == "W1"), None)
     if kind != "additive" or not day_grain or head is None or head.rank.position != "beyond_all":
         return computed
-    way: Direction = "fall" if head.rank.current < 0 else "rise"
+    way: Direction = "fall" if head.rank.current < 1 else "rise"
     onsets: dict[str, OnsetResult] = {"all": head.onset} if head.onset is not None else {}
     for found in ranges:
         onsets[found.seg] = find_onset(computed.daily[found.seg], computed.windows, direction=way)
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:387:60:cond:ifexp-True

cond / ifexp-True; 43 test functions selected (line), 860 test items ran. NOT CONFIRMED: judged by the 43 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -384,7 +384,7 @@
     if kind != "additive" or not day_grain or head is None or head.rank.position != "beyond_all":
         return computed
     way: Direction = "fall" if head.rank.current < 0 else "rise"
-    onsets: dict[str, OnsetResult] = {"all": head.onset} if head.onset is not None else {}
+    onsets: dict[str, OnsetResult] = {"all": head.onset} if True else {}
     for found in ranges:
         onsets[found.seg] = find_onset(computed.daily[found.seg], computed.windows, direction=way)
     timing = {
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:391:17:cond:ifexp-False

cond / ifexp-False; 24 test functions selected (line), 329 test items ran. NOT CONFIRMED: judged by the 24 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -388,7 +388,7 @@
     for found in ranges:
         onsets[found.seg] = find_onset(computed.daily[found.seg], computed.windows, direction=way)
     timing = {
-        "all" if found.dim is None else f"{found.dim}={found.seg}": found.installs_onset
+        "all" if False else f"{found.dim}={found.seg}": found.installs_onset
         for found in computed.installs
         if found.installs_onset is not None
     }
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:391:17:cond:ifexp-True

cond / ifexp-True; 24 test functions selected (line), 329 test items ran. NOT CONFIRMED: judged by the 24 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -388,7 +388,7 @@
     for found in ranges:
         onsets[found.seg] = find_onset(computed.daily[found.seg], computed.windows, direction=way)
     timing = {
-        "all" if found.dim is None else f"{found.dim}={found.seg}": found.installs_onset
+        "all" if True else f"{found.dim}={found.seg}": found.installs_onset
         for found in computed.installs
         if found.installs_onset is not None
     }
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:391:27:cmp:Is->IsNot

cmp / Is->IsNot; 24 test functions selected (line), 329 test items ran. NOT CONFIRMED: judged by the 24 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -388,7 +388,7 @@
     for found in ranges:
         onsets[found.seg] = find_onset(computed.daily[found.seg], computed.windows, direction=way)
     timing = {
-        "all" if found.dim is None else f"{found.dim}={found.seg}": found.installs_onset
+        "all" if found.dim is not None else f"{found.dim}={found.seg}": found.installs_onset
         for found in computed.installs
         if found.installs_onset is not None
     }
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:393:11:cond:comp-False

cond / comp-False; 24 test functions selected (line), 329 test items ran. NOT CONFIRMED: judged by the 24 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -390,7 +390,7 @@
     timing = {
         "all" if found.dim is None else f"{found.dim}={found.seg}": found.installs_onset
         for found in computed.installs
-        if found.installs_onset is not None
+        if False
     }
     related = relations(events, computed.windows, computed.additive, onsets, installs=timing)
     return replace(
```

Classification: 

### _retention_breakdown

#### analyst_iv_diagnose/diagnose.py:410:14:elem:delete-0

elem / delete-0; 30 test functions selected (line), 340 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -407,7 +407,7 @@
     size of each cohort day, for the total and, given a segment column, for its values. A cell
     that is blank or not yet observable is left out, as is the second of two equal rows; for
     7-day cohorts only those that are one of the three windows count."""
-    spans = {(w.first, w.last) for w in (windows.before, windows.base, windows.current)}
+    spans = {(w.last,) for w in (windows.before, windows.base, windows.current)}
     rows: list[Row] = []
     seen: set[tuple[object, ...]] = set()
     for cell in table.cells:
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:410:21:elem:delete-1

elem / delete-1; 30 test functions selected (line), 340 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -407,7 +407,7 @@
     size of each cohort day, for the total and, given a segment column, for its values. A cell
     that is blank or not yet observable is left out, as is the second of two equal rows; for
     7-day cohorts only those that are one of the three windows count."""
-    spans = {(w.first, w.last) for w in (windows.before, windows.base, windows.current)}
+    spans = {(w.first,) for w in (windows.before, windows.base, windows.current)}
     rows: list[Row] = []
     seen: set[tuple[object, ...]] = set()
     for cell in table.cells:
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:410:41:elem:delete-0

elem / delete-0; 30 test functions selected (line), 340 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -407,7 +407,7 @@
     size of each cohort day, for the total and, given a segment column, for its values. A cell
     that is blank or not yet observable is left out, as is the second of two equal rows; for
     7-day cohorts only those that are one of the three windows count."""
-    spans = {(w.first, w.last) for w in (windows.before, windows.base, windows.current)}
+    spans = {(w.first, w.last) for w in (windows.base, windows.current)}
     rows: list[Row] = []
     seen: set[tuple[object, ...]] = set()
     for cell in table.cells:
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:410:69:elem:delete-2

elem / delete-2; 30 test functions selected (line), 340 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -407,7 +407,7 @@
     size of each cohort day, for the total and, given a segment column, for its values. A cell
     that is blank or not yet observable is left out, as is the second of two equal rows; for
     7-day cohorts only those that are one of the three windows count."""
-    spans = {(w.first, w.last) for w in (windows.before, windows.base, windows.current)}
+    spans = {(w.first, w.last) for w in (windows.before, windows.base)}
     rows: list[Row] = []
     seen: set[tuple[object, ...]] = set()
     for cell in table.cells:
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:418:38:str:append-X

str / append-X; 30 test functions selected (line), 340 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -415,7 +415,7 @@
             continue
         if cell.dim is not None and cell.dim != column:
             continue
-        if table.cohort_grain == "week" and (cell.cohort_start, cell.cohort_end) not in spans:
+        if table.cohort_grain == "weekX" and (cell.cohort_start, cell.cohort_end) not in spans:
             continue
         if cell_state(cell, header, header.as_of) not in ("observable", "provisional"):
             continue
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:418:62:elem:delete-1

elem / delete-1; 30 test functions selected (line), 340 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -415,7 +415,7 @@
             continue
         if cell.dim is not None and cell.dim != column:
             continue
-        if table.cohort_grain == "week" and (cell.cohort_start, cell.cohort_end) not in spans:
+        if table.cohort_grain == "week" and (cell.cohort_start,) not in spans:
             continue
         if cell_state(cell, header, header.as_of) not in ("observable", "provisional"):
             continue
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:428:27:cond:ifexp-False

cond / ifexp-False; 30 test functions selected (line), 340 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -425,7 +425,7 @@
         rows.append(
             Row(
                 period=cell.cohort_start,
-                dims=() if column is None else (TOTAL if cell.dim is None else cell.seg,),
+                dims=() if False else (TOTAL if cell.dim is None else cell.seg,),
                 value=Fraction(cell.retained, cell.cohort_size) if cell.cohort_size else None,
                 numerator=Fraction(cell.retained),
                 denominator=Fraction(cell.cohort_size),
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:429:67:cond:ifexp-False

cond / ifexp-False; 30 test functions selected (line), 340 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -426,7 +426,7 @@
             Row(
                 period=cell.cohort_start,
                 dims=() if column is None else (TOTAL if cell.dim is None else cell.seg,),
-                value=Fraction(cell.retained, cell.cohort_size) if cell.cohort_size else None,
+                value=Fraction(cell.retained, cell.cohort_size) if False else None,
                 numerator=Fraction(cell.retained),
                 denominator=Fraction(cell.cohort_size),
                 step=None,
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:429:67:cond:ifexp-True

cond / ifexp-True; 30 test functions selected (line), 340 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -426,7 +426,7 @@
             Row(
                 period=cell.cohort_start,
                 dims=() if column is None else (TOTAL if cell.dim is None else cell.seg,),
-                value=Fraction(cell.retained, cell.cohort_size) if cell.cohort_size else None,
+                value=Fraction(cell.retained, cell.cohort_size) if True else None,
                 numerator=Fraction(cell.retained),
                 denominator=Fraction(cell.cohort_size),
                 step=None,
```

Classification: 

### _unreached

#### analyst_iv_diagnose/diagnose.py:481:19:elem:delete-0

elem / delete-0; 1 test functions selected (line), 4 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -478,7 +478,7 @@
     """Why the total of a window at one age has no rate to take, when no cohort of the base or the
     current window has reached the age by as_of (all of the window's cells that the table holds are
     not yet observable); else None."""
-    for window in (windows.base, windows.current):
+    for window in (windows.current,):
         states = {
             cell_state(cell, header, header.as_of)
             for cell in table.cells
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:485:24:cmp:Is->IsNot

cmp / Is->IsNot; 1 test functions selected (line), 4 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -482,7 +482,7 @@
         states = {
             cell_state(cell, header, header.as_of)
             for cell in table.cells
-            if cell.dim is None
+            if cell.dim is not None
             and cell.age == age
             and window.first <= cell.cohort_start
             and cell.cohort_end <= window.last
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:488:32:cmp:LtE->Lt

cmp / LtE->Lt; 1 test functions selected (line), 4 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -485,7 +485,7 @@
             if cell.dim is None
             and cell.age == age
             and window.first <= cell.cohort_start
-            and cell.cohort_end <= window.last
+            and cell.cohort_end < window.last
         }
         if states == {"not_yet_observable"}:
             return (
```

Classification: 

### _with_retention

#### analyst_iv_diagnose/diagnose.py:511:31:cond:ifexp-True

cond / ifexp-True; 31 test functions selected (line), 341 test items ran. NOT CONFIRMED: judged by the 31 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -508,7 +508,7 @@
     cells = retention_cells(table, header, windows) + older_cells(table, header, windows)
     head = computed.movements[0]
     change = head.change if head.change is not None else head.change_pp
-    way: Direction = "fall" if change is not None and change < 0 else "rise"
+    way: Direction = "fall" if True else "rise"
     contrasts = ()
     if head.kind == "additive":
         found = (event_contrast(table, header, event, spec.ages[0]) for event in events)
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:511:50:boolop:And->Or

boolop / And->Or; 31 test functions selected (line), 341 test items ran. NOT CONFIRMED: judged by the 31 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -508,7 +508,7 @@
     cells = retention_cells(table, header, windows) + older_cells(table, header, windows)
     head = computed.movements[0]
     change = head.change if head.change is not None else head.change_pp
-    way: Direction = "fall" if change is not None and change < 0 else "rise"
+    way: Direction = "fall" if change is not None or change < 0 else "rise"
     contrasts = ()
     if head.kind == "additive":
         found = (event_contrast(table, header, event, spec.ages[0]) for event in events)
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:511:61:cmp:Lt->LtE

cmp / Lt->LtE; 31 test functions selected (line), 341 test items ran. NOT CONFIRMED: judged by the 31 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -508,7 +508,7 @@
     cells = retention_cells(table, header, windows) + older_cells(table, header, windows)
     head = computed.movements[0]
     change = head.change if head.change is not None else head.change_pp
-    way: Direction = "fall" if change is not None and change < 0 else "rise"
+    way: Direction = "fall" if change is not None and change <= 0 else "rise"
     contrasts = ()
     if head.kind == "additive":
         found = (event_contrast(table, header, event, spec.ages[0]) for event in events)
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:511:63:int:0->1

int / 0->1; 31 test functions selected (line), 341 test items ran. NOT CONFIRMED: judged by the 31 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -508,7 +508,7 @@
     cells = retention_cells(table, header, windows) + older_cells(table, header, windows)
     head = computed.movements[0]
     change = head.change if head.change is not None else head.change_pp
-    way: Direction = "fall" if change is not None and change < 0 else "rise"
+    way: Direction = "fall" if change is not None and change < 1 else "rise"
     contrasts = ()
     if head.kind == "additive":
         found = (event_contrast(table, header, event, spec.ages[0]) for event in events)
```

Classification: 

### _with_retention_ranges

#### analyst_iv_diagnose/diagnose.py:537:12:call:pass

call / pass; 5 test functions selected (line), 26 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -534,11 +534,7 @@
         except ValueError:
             assert moved.change_pp is not None
             rank = rank_changes(moved.change_pp, ())
-            found.append(
-                SeriesRange(
-                    metric=moved.metric, win="W1", seg="all", age=moved.age, rank=rank, onset=None
-                )
-            )
+            pass
     return replace(computed, ranges=(*computed.ranges, *found))
 
 
```

Classification: 

### _what_it_holds

#### analyst_iv_diagnose/diagnose.py:589:19:elem:delete-0

elem / delete-0; 1 test functions selected (line), 3 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -586,7 +586,7 @@
 def _what_it_holds(table: RetentionTable, header: Header) -> str:
     """The segment values and the ages that the ledger writes a row for, from a retention table."""
     assert header.retention is not None  # a retention table is read only with the header's keys
-    values = len({(cell.dim, cell.seg) for cell in table.cells if cell.dim is not None})
+    values = len({(cell.seg,) for cell in table.cells if cell.dim is not None})
     ages = len(header.retention.ages)
     return f"{values} segment values and {ages} age{'' if ages == 1 else 's'}"
 
```

Classification: 

### _too_large

#### analyst_iv_diagnose/diagnose.py:600:71:bool:True->False

bool / True->False; 2 test functions selected (line), 5 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -597,7 +597,7 @@
     retention table, that table (`retention` says what it holds)."""
     files: dict[str, int] = {}
     families: dict[str | None, int] = {}
-    for entry, line in zip(ledger, ledger.render().split("\n"), strict=True):
+    for entry, line in zip(ledger, ledger.render().split("\n"), strict=False):
         files[entry.file] = files.get(entry.file, 0) + len(line)
         family = family_of(entry.location)
         families[family] = families.get(family, 0) + len(line)
```

Classification: 

#### analyst_iv_diagnose/diagnose.py:603:48:int:0->1

int / 0->1; 2 test functions selected (line), 5 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/diagnose.py
+++ b/analyst_iv_diagnose/diagnose.py
@@ -600,7 +600,7 @@
     for entry, line in zip(ledger, ledger.render().split("\n"), strict=True):
         files[entry.file] = files.get(entry.file, 0) + len(line)
         family = family_of(entry.location)
-        families[family] = families.get(family, 0) + len(line)
+        families[family] = families.get(family, 1) + len(line)
     parts = ", ".join(
         f"{file} ({characters:,} characters)"
         for file, characters in sorted(files.items(), key=lambda part: -part[1])
```

Classification: 

## analyst_iv_diagnose/draft.py (15 survivors)

### SectionRule

#### analyst_iv_diagnose/draft.py:123:18:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -120,7 +120,7 @@
     return {"type": "string", "enum": list(members)}
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class SectionRule:
     """What a section holds: the kinds it allows and the families its sentences may cite."""
 
```

Classification: 

#### analyst_iv_diagnose/draft.py:123:32:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -120,7 +120,7 @@
     return {"type": "string", "enum": list(members)}
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class SectionRule:
     """What a section holds: the kinds it allows and the families its sentences may cite."""
 
```

Classification: 

### Expect

#### analyst_iv_diagnose/draft.py:179:18:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -176,7 +176,7 @@
 }
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Expect:
     """What a run_check expects to see; `none` marks an unused field."""
 
```

Classification: 

#### analyst_iv_diagnose/draft.py:179:32:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -176,7 +176,7 @@
 }
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Expect:
     """What a run_check expects to see; `none` marks an unused field."""
 
```

Classification: 

### Sentence

#### analyst_iv_diagnose/draft.py:191:18:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -188,7 +188,7 @@
     duration_weeks: Literal["1", "2", "4", "none"]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Sentence:
     """One typed sentence; the parser maps a field's `none` to None."""
 
```

Classification: 

#### analyst_iv_diagnose/draft.py:191:32:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -188,7 +188,7 @@
     duration_weeks: Literal["1", "2", "4", "none"]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Sentence:
     """One typed sentence; the parser maps a field's `none` to None."""
 
```

Classification: 

### DraftReport

#### analyst_iv_diagnose/draft.py:220:18:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -217,7 +217,7 @@
         return tuple(dict.fromkeys(self.cites))[:MAX_CITES]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class DraftReport:
     sentences: tuple[Sentence, ...]
 
```

Classification: 

#### analyst_iv_diagnose/draft.py:220:32:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -217,7 +217,7 @@
         return tuple(dict.fromkeys(self.cites))[:MAX_CITES]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class DraftReport:
     sentences: tuple[Sentence, ...]
 
```

Classification: 

### Dropped

#### analyst_iv_diagnose/draft.py:235:18:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -232,7 +232,7 @@
         )
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Dropped:
     """A sentence that still failed after the repairs, with why."""
 
```

Classification: 

#### analyst_iv_diagnose/draft.py:235:32:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -232,7 +232,7 @@
         )
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Dropped:
     """A sentence that still failed after the repairs, with why."""
 
```

Classification: 

### ClosedSets

#### analyst_iv_diagnose/draft.py:243:18:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -240,7 +240,7 @@
     problems: tuple[Problem, ...]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class ClosedSets:
     """The values a draft may use, built per run and printed in the Mapping block."""
 
```

Classification: 

#### analyst_iv_diagnose/draft.py:243:32:bool:True->False

bool / True->False; 199 test functions selected (file), 2161 test items ran. NOT CONFIRMED: judged by the 199 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -240,7 +240,7 @@
     problems: tuple[Problem, ...]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class ClosedSets:
     """The values a draft may use, built per run and printed in the Mapping block."""
 
```

Classification: 

### _sentence

#### analyst_iv_diagnose/draft.py:415:7:cond:if-True

cond / if-True; 58 test functions selected (line), 982 test items ran. NOT CONFIRMED: judged by the 58 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -412,7 +412,7 @@
     found += [f"{sid}: missing key {key!r}" for key in _FIELDS if key not in item]
     said = (_says(key, item[key], options) for key in _FIELDS if key in item and key != "expect")
     found += [f"{sid}: {fault}" for fault in said if fault]
-    if "expect" in item:
+    if True:
         found += [f"{sid}: {fault}" for fault in _expect_faults(item["expect"], options)]
     # Where `action` may be used. A value outside its enum was listed above and is not judged again.
     section, action = item.get("section"), item.get("action")
```

Classification: 

### build_request

#### analyst_iv_diagnose/draft.py:614:27:elem:delete-0

elem / delete-0; 18 test functions selected (line), 20 test items ran. NOT CONFIRMED: judged by the 18 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -611,7 +611,7 @@
 
 def build_request(ledger: Ledger, gates: Gates, closed: ClosedSets) -> Request:
     """Build the draft request: the fenced ledger, what the gates say and the schema of the run."""
-    gate_text = "\n".join(["What this diagnosis may say", *statement(gates), "", _ASK])
+    gate_text = "\n".join([*statement(gates), "", _ASK])
     return Request(
         stage="draft",
         system=f"{_SYSTEM}\n\n{DATA_HANDLING}",
```

Classification: 

#### analyst_iv_diagnose/draft.py:614:77:elem:delete-2

elem / delete-2; 18 test functions selected (line), 20 test items ran. NOT CONFIRMED: judged by the 18 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/draft.py
+++ b/analyst_iv_diagnose/draft.py
@@ -611,7 +611,7 @@
 
 def build_request(ledger: Ledger, gates: Gates, closed: ClosedSets) -> Request:
     """Build the draft request: the fenced ledger, what the gates say and the schema of the run."""
-    gate_text = "\n".join(["What this diagnosis may say", *statement(gates), "", _ASK])
+    gate_text = "\n".join(["What this diagnosis may say", *statement(gates), _ASK])
     return Request(
         stage="draft",
         system=f"{_SYSTEM}\n\n{DATA_HANDLING}",
```

Classification: 

## analyst_iv_diagnose/errors.py (1 survivors)

### InputError.__init__

#### analyst_iv_diagnose/errors.py:20:8:call:pass

call / pass; 29 test functions selected (line), 231 test items ran. NOT CONFIRMED: judged by the 29 selected test functions only (see the note at the top).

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

## analyst_iv_diagnose/events.py (8 survivors)

### <module>

#### analyst_iv_diagnose/events.py:29:75:int:0->1

int / 0->1; 86 test functions selected (file), 993 test items ran. NOT CONFIRMED: judged by the 86 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/events.py
+++ b/analyst_iv_diagnose/events.py
@@ -26,7 +26,7 @@
     "result, not a finding."
 )
 _FLAGGED: Final = "all (the scope names more than one dimension, so the total is read)"
-_NO_ONSET: Final = OnsetResult(onset="none", onset_days=None, days_checked=0)
+_NO_ONSET: Final = OnsetResult(onset="none", onset_days=None, days_checked=1)
 _L: Final = timedelta(days=L_DAYS)
 
 
```

Classification: 

### Relation

#### analyst_iv_diagnose/events.py:33:18:bool:True->False

bool / True->False; 86 test functions selected (file), 993 test items ran. NOT CONFIRMED: judged by the 86 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/events.py
+++ b/analyst_iv_diagnose/events.py
@@ -30,7 +30,7 @@
 _L: Final = timedelta(days=L_DAYS)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Relation:
     """One entry set of the `relation` family: an event against the movement."""
 
```

Classification: 

#### analyst_iv_diagnose/events.py:33:32:bool:True->False

bool / True->False; 86 test functions selected (file), 993 test items ran. NOT CONFIRMED: judged by the 86 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/events.py
+++ b/analyst_iv_diagnose/events.py
@@ -30,7 +30,7 @@
 _L: Final = timedelta(days=L_DAYS)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Relation:
     """One entry set of the `relation` family: an event against the movement."""
 
```

Classification: 

### Candidates

#### analyst_iv_diagnose/events.py:52:18:bool:True->False

bool / True->False; 86 test functions selected (file), 993 test items ran. NOT CONFIRMED: judged by the 86 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/events.py
+++ b/analyst_iv_diagnose/events.py
@@ -49,7 +49,7 @@
     installs_lag: int | None  # days; None unless the onset and the installs' onset are dates
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Candidates:
     """One entry set of the `candidates` family, per series whose onset is a date."""
 
```

Classification: 

#### analyst_iv_diagnose/events.py:52:32:bool:True->False

bool / True->False; 86 test functions selected (file), 993 test items ran. NOT CONFIRMED: judged by the 86 selected test functions only (see the note at the top).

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

### Coverage

#### analyst_iv_diagnose/events.py:64:18:bool:True->False

bool / True->False; 86 test functions selected (file), 993 test items ran. NOT CONFIRMED: judged by the 86 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/events.py
+++ b/analyst_iv_diagnose/events.py
@@ -61,7 +61,7 @@
     n_days_checked: int
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Coverage:
     """What the log lists, and the fixed caveat printed beside it."""
 
```

Classification: 

#### analyst_iv_diagnose/events.py:64:32:bool:True->False

bool / True->False; 86 test functions selected (file), 993 test items ran. NOT CONFIRMED: judged by the 86 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/events.py
+++ b/analyst_iv_diagnose/events.py
@@ -61,7 +61,7 @@
     n_days_checked: int
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Coverage:
     """What the log lists, and the fixed caveat printed beside it."""
 
```

Classification: 

### candidates

#### analyst_iv_diagnose/events.py:149:71:cmp:Eq->NotEq

cmp / Eq->NotEq; 47 test functions selected (line), 869 test items ran. NOT CONFIRMED: judged by the 47 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/events.py
+++ b/analyst_iv_diagnose/events.py
@@ -146,7 +146,7 @@
     One entry for each series of `onsets` whose onset is a date, in the order given; `found` are
     the relations, which say whose scope moved with the net change.
     """
-    moved = {relation.ev for relation in found if relation.scope_moved == "yes"}
+    moved = {relation.ev for relation in found if relation.scope_moved != "yes"}
     days = DateRange(first=windows.base.first, last=windows.current.last).dates()
     entries = []
     for seg, onset in onsets.items():
```

Classification: 

## analyst_iv_diagnose/figures.py (33 survivors)

### <module>

#### analyst_iv_diagnose/figures.py:67:8:int:40->41

int / 40->41; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -64,7 +64,7 @@
 from analyst_iv_diagnose.vocab import Unit
 
 _MINUS = "\N{MINUS SIGN}"  # the minus sign that spreadsheets and models write
-_NEAR = 40  # how far from a figure a hedge is looked for (the longest hedge has 12 characters)
+_NEAR = 41  # how far from a figure a hedge is looked for (the longest hedge has 12 characters)
 _LONGEST_NUMBER = 80  # a longer cell is text: no number is written in so many characters
 
 
```

Classification: 

#### analyst_iv_diagnose/figures.py:68:18:int:80->81

int / 80->81; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -65,7 +65,7 @@
 
 _MINUS = "\N{MINUS SIGN}"  # the minus sign that spreadsheets and models write
 _NEAR = 40  # how far from a figure a hedge is looked for (the longest hedge has 12 characters)
-_LONGEST_NUMBER = 80  # a longer cell is text: no number is written in so many characters
+_LONGEST_NUMBER = 81  # a longer cell is text: no number is written in so many characters
 
 
 class NumberFormatError(ValueError):
```

Classification: 

#### analyst_iv_diagnose/figures.py:265:9:int:173->174

int / 173->174; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -262,7 +262,7 @@
 _IGNORABLE = frozenset(
     code
     for low, high in (
-        (0x00AD, 0x00AD),  # soft hyphen
+        (174, 0x00AD),  # soft hyphen
         (0x034F, 0x034F),  # combining grapheme joiner
         (0x061C, 0x061C),  # Arabic letter mark
         (0x115F, 0x1160),  # Hangul choseong and jungseong fillers
```

Classification: 

#### analyst_iv_diagnose/figures.py:267:9:int:1564->1565

int / 1564->1565; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -264,7 +264,7 @@
     for low, high in (
         (0x00AD, 0x00AD),  # soft hyphen
         (0x034F, 0x034F),  # combining grapheme joiner
-        (0x061C, 0x061C),  # Arabic letter mark
+        (1565, 0x061C),  # Arabic letter mark
         (0x115F, 0x1160),  # Hangul choseong and jungseong fillers
         (0x17B4, 0x17B5),  # Khmer inherent vowels
         (0x180B, 0x180F),  # Mongolian free variation selectors and vowel separator
```

Classification: 

#### analyst_iv_diagnose/figures.py:271:8:elem:delete-6

elem / delete-6; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -268,7 +268,6 @@
         (0x115F, 0x1160),  # Hangul choseong and jungseong fillers
         (0x17B4, 0x17B5),  # Khmer inherent vowels
         (0x180B, 0x180F),  # Mongolian free variation selectors and vowel separator
-        (0x200B, 0x200F),  # zero-width space and joiners, left-to-right and right-to-left marks
         (0x202A, 0x202E),  # embeddings and overrides of the text direction
         (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
         (0x3164, 0x3164),  # Hangul filler
```

Classification: 

#### analyst_iv_diagnose/figures.py:271:9:int:8203->8204

int / 8203->8204; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -268,7 +268,7 @@
         (0x115F, 0x1160),  # Hangul choseong and jungseong fillers
         (0x17B4, 0x17B5),  # Khmer inherent vowels
         (0x180B, 0x180F),  # Mongolian free variation selectors and vowel separator
-        (0x200B, 0x200F),  # zero-width space and joiners, left-to-right and right-to-left marks
+        (8204, 0x200F),  # zero-width space and joiners, left-to-right and right-to-left marks
         (0x202A, 0x202E),  # embeddings and overrides of the text direction
         (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
         (0x3164, 0x3164),  # Hangul filler
```

Classification: 

#### analyst_iv_diagnose/figures.py:272:8:elem:delete-7

elem / delete-7; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -269,7 +269,6 @@
         (0x17B4, 0x17B5),  # Khmer inherent vowels
         (0x180B, 0x180F),  # Mongolian free variation selectors and vowel separator
         (0x200B, 0x200F),  # zero-width space and joiners, left-to-right and right-to-left marks
-        (0x202A, 0x202E),  # embeddings and overrides of the text direction
         (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
         (0x3164, 0x3164),  # Hangul filler
         (0xFE00, 0xFE0F),  # variation selectors
```

Classification: 

#### analyst_iv_diagnose/figures.py:272:9:int:8234->8235

int / 8234->8235; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -269,7 +269,7 @@
         (0x17B4, 0x17B5),  # Khmer inherent vowels
         (0x180B, 0x180F),  # Mongolian free variation selectors and vowel separator
         (0x200B, 0x200F),  # zero-width space and joiners, left-to-right and right-to-left marks
-        (0x202A, 0x202E),  # embeddings and overrides of the text direction
+        (8235, 0x202E),  # embeddings and overrides of the text direction
         (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
         (0x3164, 0x3164),  # Hangul filler
         (0xFE00, 0xFE0F),  # variation selectors
```

Classification: 

#### analyst_iv_diagnose/figures.py:273:9:int:8288->8289

int / 8288->8289; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -270,7 +270,7 @@
         (0x180B, 0x180F),  # Mongolian free variation selectors and vowel separator
         (0x200B, 0x200F),  # zero-width space and joiners, left-to-right and right-to-left marks
         (0x202A, 0x202E),  # embeddings and overrides of the text direction
-        (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
+        (8289, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
         (0x3164, 0x3164),  # Hangul filler
         (0xFE00, 0xFE0F),  # variation selectors
         (0xFEFF, 0xFEFF),  # zero-width no-break space
```

Classification: 

#### analyst_iv_diagnose/figures.py:276:8:elem:delete-11

elem / delete-11; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -273,7 +273,6 @@
         (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
         (0x3164, 0x3164),  # Hangul filler
         (0xFE00, 0xFE0F),  # variation selectors
-        (0xFEFF, 0xFEFF),  # zero-width no-break space
         (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
         (0xFFF0, 0xFFF8),  # unassigned
         (0x1BCA0, 0x1BCA3),  # shorthand format controls
```

Classification: 

#### analyst_iv_diagnose/figures.py:276:9:int:65279->65280

int / 65279->65280; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -273,7 +273,7 @@
         (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
         (0x3164, 0x3164),  # Hangul filler
         (0xFE00, 0xFE0F),  # variation selectors
-        (0xFEFF, 0xFEFF),  # zero-width no-break space
+        (65280, 0xFEFF),  # zero-width no-break space
         (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
         (0xFFF0, 0xFFF8),  # unassigned
         (0x1BCA0, 0x1BCA3),  # shorthand format controls
```

Classification: 

#### analyst_iv_diagnose/figures.py:276:17:int:65279->65280

int / 65279->65280; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -273,7 +273,7 @@
         (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
         (0x3164, 0x3164),  # Hangul filler
         (0xFE00, 0xFE0F),  # variation selectors
-        (0xFEFF, 0xFEFF),  # zero-width no-break space
+        (0xFEFF, 65280),  # zero-width no-break space
         (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
         (0xFFF0, 0xFFF8),  # unassigned
         (0x1BCA0, 0x1BCA3),  # shorthand format controls
```

Classification: 

#### analyst_iv_diagnose/figures.py:278:17:int:65528->65529

int / 65528->65529; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -275,7 +275,7 @@
         (0xFE00, 0xFE0F),  # variation selectors
         (0xFEFF, 0xFEFF),  # zero-width no-break space
         (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
-        (0xFFF0, 0xFFF8),  # unassigned
+        (0xFFF0, 65529),  # unassigned
         (0x1BCA0, 0x1BCA3),  # shorthand format controls
         (0x1D173, 0x1D17A),  # musical symbol beam and slur controls
         (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
```

Classification: 

#### analyst_iv_diagnose/figures.py:279:8:elem:delete-14

elem / delete-14; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -276,7 +276,6 @@
         (0xFEFF, 0xFEFF),  # zero-width no-break space
         (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
         (0xFFF0, 0xFFF8),  # unassigned
-        (0x1BCA0, 0x1BCA3),  # shorthand format controls
         (0x1D173, 0x1D17A),  # musical symbol beam and slur controls
         (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
     )
```

Classification: 

#### analyst_iv_diagnose/figures.py:279:9:int:113824->113825

int / 113824->113825; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -276,7 +276,7 @@
         (0xFEFF, 0xFEFF),  # zero-width no-break space
         (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
         (0xFFF0, 0xFFF8),  # unassigned
-        (0x1BCA0, 0x1BCA3),  # shorthand format controls
+        (113825, 0x1BCA3),  # shorthand format controls
         (0x1D173, 0x1D17A),  # musical symbol beam and slur controls
         (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
     )
```

Classification: 

#### analyst_iv_diagnose/figures.py:279:18:int:113827->113828

int / 113827->113828; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -276,7 +276,7 @@
         (0xFEFF, 0xFEFF),  # zero-width no-break space
         (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
         (0xFFF0, 0xFFF8),  # unassigned
-        (0x1BCA0, 0x1BCA3),  # shorthand format controls
+        (0x1BCA0, 113828),  # shorthand format controls
         (0x1D173, 0x1D17A),  # musical symbol beam and slur controls
         (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
     )
```

Classification: 

#### analyst_iv_diagnose/figures.py:280:8:elem:delete-15

elem / delete-15; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -277,7 +277,6 @@
         (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
         (0xFFF0, 0xFFF8),  # unassigned
         (0x1BCA0, 0x1BCA3),  # shorthand format controls
-        (0x1D173, 0x1D17A),  # musical symbol beam and slur controls
         (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
     )
     for code in range(low, high + 1)
```

Classification: 

#### analyst_iv_diagnose/figures.py:280:9:int:119155->119156

int / 119155->119156; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -277,7 +277,7 @@
         (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
         (0xFFF0, 0xFFF8),  # unassigned
         (0x1BCA0, 0x1BCA3),  # shorthand format controls
-        (0x1D173, 0x1D17A),  # musical symbol beam and slur controls
+        (119156, 0x1D17A),  # musical symbol beam and slur controls
         (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
     )
     for code in range(low, high + 1)
```

Classification: 

#### analyst_iv_diagnose/figures.py:281:18:int:921599->921600

int / 921599->921600; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -278,7 +278,7 @@
         (0xFFF0, 0xFFF8),  # unassigned
         (0x1BCA0, 0x1BCA3),  # shorthand format controls
         (0x1D173, 0x1D17A),  # musical symbol beam and slur controls
-        (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
+        (0xE0000, 921600),  # tags and variation selectors supplement
     )
     for code in range(low, high + 1)
 )
```

Classification: 

### Figure

#### analyst_iv_diagnose/figures.py:75:18:bool:True->False

bool / True->False; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -72,7 +72,7 @@
     """A cell looks like a number but is in a format this tool does not read (1,5 or 1 021)."""
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Figure:
     """One number exactly as written in a text, with what was written around it."""
 
```

Classification: 

#### analyst_iv_diagnose/figures.py:75:32:bool:True->False

bool / True->False; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -72,7 +72,7 @@
     """A cell looks like a number but is in a format this tool does not read (1,5 or 1 021)."""
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Figure:
     """One number exactly as written in a text, with what was written around it."""
 
```

Classification: 

### _within_the_limit

#### analyst_iv_diagnose/figures.py:304:37:int:7->8

int / 7->8; 5 test functions selected (line), 138 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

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

### _decimals_of

#### analyst_iv_diagnose/figures.py:381:32:cond:ifexp-True

cond / ifexp-True; 2 test functions selected (line), 124 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -378,7 +378,7 @@
 def _decimals_of(value: float) -> int:
     """The decimals of the digits Python prints for a float (0 for infinity and nan)."""
     exponent = Decimal(repr(value)).as_tuple().exponent
-    return max(-exponent, 0) if isinstance(exponent, int) else 0
+    return max(-exponent, 0) if True else 0
 
 
 def _figure(match: re.Match[str], plain: str) -> Figure:
```

Classification: 

### _figure

#### analyst_iv_diagnose/figures.py:394:36:int:0->1

int / 0->1; 4 test functions selected (line), 136 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -391,7 +391,7 @@
     start, end = match.span()
     before = plain[max(0, start - _NEAR) : start]
     if match["chain"] is not None:
-        value, decimals = math.nan, 0
+        value, decimals = math.nan, 1
     elif match["numerator"] is not None:
         value = float(match["numerator"]) / float(match["denominator"])
         decimals = _decimals_of(value)
```

Classification: 

#### analyst_iv_diagnose/figures.py:419:58:int:1->0

int / 1->0; 77 test functions selected (line), 1560 test items ran. NOT CONFIRMED: judged by the 77 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -416,7 +416,7 @@
             value = math.nan  # unsigned points in brackets: how a spreadsheet writes a negative
     else:
         unit = "money" if match["currency"] or match["code"] else None
-    hedge_before = _CURRENCY_BEFORE.sub("", before, count=1)
+    hedge_before = _CURRENCY_BEFORE.sub("", before, count=0)
     near = (
         _HEDGE_BEFORE.search(hedge_before)
         or _HEDGE_BEFORE_THE.search(hedge_before)
```

Classification: 

### scan

#### analyst_iv_diagnose/figures.py:454:19:int:1->0

int / 1->0; 91 test functions selected (line), 1708 test items ran. NOT CONFIRMED: judged by the 91 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -451,7 +451,7 @@
     """
     plain = _plain(text, blank)
     found = [_figure(m, plain) for m in _TOKEN.finditer(plain) if m["exempt"] is None]
-    for i in range(1, len(found)):
+    for i in range(0, len(found)):
         before, here = found[i - 1], found[i]
         between = plain[before.end : here.start]
         if before.hedge == "between" and _BETWEEN_AND.fullmatch(between):
```

Classification: 

### Stamp

#### analyst_iv_diagnose/figures.py:465:18:bool:True->False

bool / True->False; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -462,7 +462,7 @@
     return tuple(found)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Stamp:
     """An ISO date or instant as written in a text."""
 
```

Classification: 

#### analyst_iv_diagnose/figures.py:465:32:bool:True->False

bool / True->False; 262 test functions selected (file), 2681 test items ran. NOT CONFIRMED: judged by the 262 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -462,7 +462,7 @@
     return tuple(found)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Stamp:
     """An ISO date or instant as written in a text."""
 
```

Classification: 

### read_figure

#### analyst_iv_diagnose/figures.py:572:29:int:40->41

int / 40->41; 1 test functions selected (line), 19 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -569,7 +569,7 @@
         if _NUMBERISH.fullmatch(body):
             if _DATE_OR_VERSION.fullmatch(body):
                 raise NumberFormatError(
-                    f"{text[:40]!r} looks like a date or a version number: write a date as "
+                    f"{text[:41]!r} looks like a date or a version number: write a date as "
                     "2026-11-30 and a version with a word (v2.3.1), or put the text in a sentence; "
                     "a number is written like 1234.5 or 1,234.5"
                 )
```

Classification: 

#### analyst_iv_diagnose/figures.py:577:25:int:40->41

int / 40->41; 1 test functions selected (line), 19 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -574,7 +574,7 @@
                     "a number is written like 1234.5 or 1,234.5"
                 )
             raise NumberFormatError(
-                f"{text[:40]!r} is a number in a format this tool does not read (a decimal comma, "
+                f"{text[:41]!r} is a number in a format this tool does not read (a decimal comma, "
                 "a space or an apostrophe between digits, brackets, a trailing minus); "
                 "write it like 1234.5 or 1,234.5"
             )
```

Classification: 

### _as_fraction

#### analyst_iv_diagnose/figures.py:603:7:cond:if-False

cond / if-False; 6 test functions selected (line), 142 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -600,7 +600,7 @@
 def _as_fraction(points: Figure) -> Figure:
     """The points of a text as the fraction a computed entry holds: 0.4 pp is 0.004, at two more
     decimals."""
-    if not math.isfinite(points.value):
+    if False:
         return points
     moved = float(Decimal(repr(points.value)).scaleb(-2))
     return replace(points, value=moved, decimals=points.decimals + 2)
```

Classification: 

### agrees

#### analyst_iv_diagnose/figures.py:654:41:int:1->0

int / 1->0; 59 test functions selected (line), 1221 test items ran. NOT CONFIRMED: judged by the 59 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -651,7 +651,7 @@
         if places > max(_places(source) - shift, 0):
             return False
         target = Decimal(repr(source.value)).scaleb(shift)
-        wanted = target.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
+        wanted = target.quantize(Decimal(0).scaleb(-places), rounding=ROUND_HALF_UP)
         return wanted == Decimal(repr(sentence.value))
     except (ArithmeticError, ValueError):
         return False
```

Classification: 

### spelled_quantities

#### analyst_iv_diagnose/figures.py:718:86:cond:comp-True

cond / comp-True; 62 test functions selected (line), 732 test items ran. NOT CONFIRMED: judged by the 62 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/figures.py
+++ b/analyst_iv_diagnose/figures.py
@@ -715,7 +715,7 @@
     (4 hundred and fifty) is listed. `blank` is as for `scan`."""
     plain = _plain(text, blank)
     sizes = {
-        match.start("word"): match.end("word") for match in _TOKEN.finditer(plain) if match["word"]
+        match.start("word"): match.end("word") for match in _TOKEN.finditer(plain) if True
     }
     found = []
     for match in _SPELLED.finditer(plain):
```

Classification: 

## analyst_iv_diagnose/gates.py (52 survivors)

### <module>

#### analyst_iv_diagnose/gates.py:63:17:str:append-X

str / append-X; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -60,7 +60,7 @@
 )
 # When each action is allowed.
 ACTION_RULES: Final[Mapping[Action, str]] = {
-    "provide_data": (
+    "provide_dataX": (
         "`n` below `n_min`, `p_min` above `p_reference`, or a not_checkable check that an input "
         "would clear"
     ),
```

Classification: 

### Blocker

#### analyst_iv_diagnose/gates.py:268:18:bool:True->False

bool / True->False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -265,7 +265,7 @@
 _RIVAL_NOT_READ: Final = "acquisition: not read"
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Blocker:
     """Something code cannot read, with the input that would clear it."""
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:268:32:bool:True->False

bool / True->False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -265,7 +265,7 @@
 _RIVAL_NOT_READ: Final = "acquisition: not read"
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Blocker:
     """Something code cannot read, with the input that would clear it."""
 
```

Classification: 

### RangeView

#### analyst_iv_diagnose/gates.py:278:18:bool:True->False

bool / True->False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -275,7 +275,7 @@
     where: str = ""  # the check, event, series or dimension it is about; "" for a standing one
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class RangeView:
     """What the gates read of the headline's `range` entries."""
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:278:32:bool:True->False

bool / True->False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -275,7 +275,7 @@
     where: str = ""  # the check, event, series or dimension it is about; "" for a standing one
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class RangeView:
     """What the gates read of the headline's `range` entries."""
 
```

Classification: 

### Condition

#### analyst_iv_diagnose/gates.py:289:18:bool:True->False

bool / True->False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -286,7 +286,7 @@
     base_window_unusual: bool
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Condition:
     """One of the seven conditions for one event."""
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:289:32:bool:True->False

bool / True->False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -286,7 +286,7 @@
     base_window_unusual: bool
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Condition:
     """One of the seven conditions for one event."""
 
```

Classification: 

### EventGate

#### analyst_iv_diagnose/gates.py:298:18:bool:True->False

bool / True->False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -295,7 +295,7 @@
     text: str  # the reading printed after the state
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class EventGate:
     """The gate of one logged event."""
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:298:32:bool:True->False

bool / True->False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -295,7 +295,7 @@
     text: str  # the reading printed after the state
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class EventGate:
     """The gate of one logged event."""
 
```

Classification: 

### Gates

#### analyst_iv_diagnose/gates.py:318:18:bool:True->False

bool / True->False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -315,7 +315,7 @@
     rival: str = ""
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Gates:
     """Everything the model may and may not say, decided by code."""
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:318:32:bool:True->False

bool / True->False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -315,7 +315,7 @@
     rival: str = ""
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Gates:
     """Everything the model may and may not say, decided by code."""
 
```

Classification: 

### gate_facts

#### analyst_iv_diagnose/gates.py:374:12:elem:delete-1

elem / delete-1; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -371,7 +371,6 @@
         for gate in gates.events
         for stat, text in (
             ("state", gate.state),
-            ("rival", gate.rival),
             ("unread", ", ".join(gate.unread) or "nothing"),
         )
     )
```

Classification: 

### allowed_actions

#### analyst_iv_diagnose/gates.py:382:70:cond:comp-True

cond / comp-True; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -379,7 +379,7 @@
 
 def allowed_actions(gates: Gates) -> tuple[Action, ...]:
     """The actions the ranges, the checks and the event gates allow, in ACTIONS order."""
-    allowed: set[Action] = {check.action for check in gates.checks if check.action}
+    allowed: set[Action] = {check.action for check in gates.checks if True}
     if any(check.state == "not_checkable" for check in gates.checks):
         allowed.add("provide_data")
     view = gates.range
```

Classification: 

### _range

#### analyst_iv_diagnose/gates.py:590:31:int:0->1

int / 0->1; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -587,7 +587,7 @@
     if ("W1", "position") not in texts:
         unread: Position = "cannot_be_judged"
         return RangeView(
-            position=unread, n=0, p_min=None, base_position=unread, base_window_unusual=False
+            position=unread, n=1, p_min=None, base_position=unread, base_window_unusual=False
         ), []
     base = cast(Position, texts.get(("W0", "position"), "cannot_be_judged"))
     view = RangeView(
```

Classification: 

#### analyst_iv_diagnose/gates.py:590:88:bool:False->True

bool / False->True; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -587,7 +587,7 @@
     if ("W1", "position") not in texts:
         unread: Position = "cannot_be_judged"
         return RangeView(
-            position=unread, n=0, p_min=None, base_position=unread, base_window_unusual=False
+            position=unread, n=0, p_min=None, base_position=unread, base_window_unusual=True
         ), []
     base = cast(Position, texts.get(("W0", "position"), "cannot_be_judged"))
     view = RangeView(
```

Classification: 

### product_test_state

#### analyst_iv_diagnose/gates.py:621:34:cond:comp-True

cond / comp-True; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -618,7 +618,7 @@
     cause = cause_kind_of(event)
     if not CAUSE_TABLE[cause].product_checks:
         return _STATE_NO_TEST.format(cause)
-    own = [fit for fit in fits if fit.predicts == "new_players_move_with_movement"]
+    own = [fit for fit in fits if True]
     if cause == "campaign" and (
         hypotheses.pauses(event) or any(fit.state == "fits" for fit in own)
     ):
```

Classification: 

### _headline_kind

#### analyst_iv_diagnose/gates.py:633:15:return:return-None

return / return-None; 12 test functions selected (line), 23 test items ran. NOT CONFIRMED: judged by the 12 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -630,7 +630,7 @@
     """What the headline is: a retention by its header, a rate by the change in points of its
     movement, else an additive count. Only an additive one has relations."""
     if header.headline == "retention":
-        return "retention"
+        return None
     for entry in ledger:
         if family_of(entry.location) != "movement":
             continue
```

Classification: 

#### analyst_iv_diagnose/gates.py:639:19:return:return-None

return / return-None; 18 test functions selected (line), 26 test items ran. NOT CONFIRMED: judged by the 18 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -636,7 +636,7 @@
             continue
         keys = parse(entry.location).keys
         if keys["metric"] == header.metric and keys["seg"] == "all" and keys["stat"] == "change_pp":
-            return "ratio"
+            return None
     return "additive"
 
 
```

Classification: 

### _checks_read

#### analyst_iv_diagnose/gates.py:742:43:cond:comp-False

cond / comp-False; 64 test functions selected (line), 930 test items ran. NOT CONFIRMED: judged by the 64 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -739,7 +739,7 @@
 def _checks_read(checks: tuple[Check, ...], failed: list[Check]) -> tuple[bool, str, str | None]:
     if failed:
         return False, _REASONS[1], f"{_names(failed)} failed"
-    unseen = [check for check in checks if check.state == "not_checkable"]
+    unseen = [check for check in checks if False]
     return True, "", f"not checkable, to be named: {_names(unseen)}" if unseen else ""
 
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:742:43:cond:comp-True

cond / comp-True; 64 test functions selected (line), 930 test items ran. NOT CONFIRMED: judged by the 64 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -739,7 +739,7 @@
 def _checks_read(checks: tuple[Check, ...], failed: list[Check]) -> tuple[bool, str, str | None]:
     if failed:
         return False, _REASONS[1], f"{_names(failed)} failed"
-    unseen = [check for check in checks if check.state == "not_checkable"]
+    unseen = [check for check in checks if True]
     return True, "", f"not checkable, to be named: {_names(unseen)}" if unseen else ""
 
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:742:55:cmp:Eq->NotEq

cmp / Eq->NotEq; 64 test functions selected (line), 930 test items ran. NOT CONFIRMED: judged by the 64 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -739,7 +739,7 @@
 def _checks_read(checks: tuple[Check, ...], failed: list[Check]) -> tuple[bool, str, str | None]:
     if failed:
         return False, _REASONS[1], f"{_names(failed)} failed"
-    unseen = [check for check in checks if check.state == "not_checkable"]
+    unseen = [check for check in checks if check.state != "not_checkable"]
     return True, "", f"not checkable, to be named: {_names(unseen)}" if unseen else ""
 
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:742:72:str:append-X

str / append-X; 64 test functions selected (line), 930 test items ran. NOT CONFIRMED: judged by the 64 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -739,7 +739,7 @@
 def _checks_read(checks: tuple[Check, ...], failed: list[Check]) -> tuple[bool, str, str | None]:
     if failed:
         return False, _REASONS[1], f"{_names(failed)} failed"
-    unseen = [check for check in checks if check.state == "not_checkable"]
+    unseen = [check for check in checks if check.state == "not_checkableX"]
     return True, "", f"not checkable, to be named: {_names(unseen)}" if unseen else ""
 
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:743:72:cond:ifexp-True

cond / ifexp-True; 64 test functions selected (line), 930 test items ran. NOT CONFIRMED: judged by the 64 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -740,7 +740,7 @@
     if failed:
         return False, _REASONS[1], f"{_names(failed)} failed"
     unseen = [check for check in checks if check.state == "not_checkable"]
-    return True, "", f"not checkable, to be named: {_names(unseen)}" if unseen else ""
+    return True, "", f"not checkable, to be named: {_names(unseen)}" if True else ""
 
 
 def _names(checks: Iterable[Check]) -> str:
```

Classification: 

### _range_read

#### analyst_iv_diagnose/gates.py:761:40:cond:ifexp-False

cond / ifexp-False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -758,7 +758,7 @@
         and view.p_min is not None
         and view.p_min <= P_MIN_ACT
     ):
-        base = "base_window_unusual" if view.base_window_unusual else "no base_window_unusual"
+        base = "base_window_unusual" if False else "no base_window_unusual"
         return True, "", f"{seen} (at most {asked}); base window {view.base_position} ({base})"
     return False, _REASONS[2], f"{seen} ({needs})"
 
```

Classification: 

### _scope_read

#### analyst_iv_diagnose/gates.py:772:7:cond:if-False

cond / if-False; 52 test functions selected (line), 907 test items ran. NOT CONFIRMED: judged by the 52 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -769,7 +769,7 @@
         return False, hypotheses.SHARE_NOT_READ, None
     reading = f"scope_moved {moved.text}"
     share, base = related.get("scope_share"), related.get("scope_share_base")
-    if share is not None and share.text and base is not None and base.text:
+    if False:
         reading += f": {share.text}% of the net change against {base.text}% of the base"
     return moved.text == "yes", _REASONS[3], reading
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:772:13:cmp:IsNot->Is

cmp / IsNot->Is; 52 test functions selected (line), 907 test items ran. NOT CONFIRMED: judged by the 52 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -769,7 +769,7 @@
         return False, hypotheses.SHARE_NOT_READ, None
     reading = f"scope_moved {moved.text}"
     share, base = related.get("scope_share"), related.get("scope_share_base")
-    if share is not None and share.text and base is not None and base.text:
+    if share is None and share.text and base is not None and base.text:
         reading += f": {share.text}% of the net change against {base.text}% of the base"
     return moved.text == "yes", _REASONS[3], reading
 
```

Classification: 

#### analyst_iv_diagnose/gates.py:772:49:cmp:IsNot->Is

cmp / IsNot->Is; 52 test functions selected (line), 907 test items ran. NOT CONFIRMED: judged by the 52 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -769,7 +769,7 @@
         return False, hypotheses.SHARE_NOT_READ, None
     reading = f"scope_moved {moved.text}"
     share, base = related.get("scope_share"), related.get("scope_share_base")
-    if share is not None and share.text and base is not None and base.text:
+    if share is not None and share.text and base is None and base.text:
         reading += f": {share.text}% of the net change against {base.text}% of the base"
     return moved.text == "yes", _REASONS[3], reading
 
```

Classification: 

### _overlaps_read

#### analyst_iv_diagnose/gates.py:801:8:call:pass

call / pass; 52 test functions selected (line), 907 test items ran. NOT CONFIRMED: judged by the 52 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -798,10 +798,7 @@
     near, in_scope = related.get("overlaps"), related.get("overlaps_in_scope")
     said = []
     if near is not None and near.text and in_scope is not None:
-        said.append(
-            f"{near.text} other events within {L_DAYS} days of the onset, "
-            f"{in_scope.text} in its scope"
-        )
+        pass
     said.append("the log may be incomplete")
     if any(rival.fit.state == "fits" for rival in rivals):
         said.append("the installs statement")
```

Classification: 

#### analyst_iv_diagnose/gates.py:807:8:call:pass

call / pass; 28 test functions selected (line), 837 test items ran. NOT CONFIRMED: judged by the 28 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -804,7 +804,7 @@
         )
     said.append("the log may be incomplete")
     if any(rival.fit.state == "fits" for rival in rivals):
-        said.append("the installs statement")
+        pass
     return ", ".join(said) + "; coverage caveat printed"
 
 
```

Classification: 

### rival_name

#### analyst_iv_diagnose/gates.py:813:23:cond:ifexp-True

cond / ifexp-True; 56 test functions selected (line), 918 test items ran. NOT CONFIRMED: judged by the 56 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -810,7 +810,7 @@
 
 def rival_name(rival: Rival) -> str:
     """`acquisition`, or the id of an event of the log with its cause kind."""
-    return rival.ev if rival.ev == "acquisition" else f"{rival.ev} ({rival.cause_kind})"
+    return rival.ev if True else f"{rival.ev} ({rival.cause_kind})"
 
 
 def _order_read(event: Event, rivals: tuple[Rival, ...], words: str) -> str:
```

Classification: 

### _order_read

#### analyst_iv_diagnose/gates.py:817:7:cond:if-False

cond / if-False; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -814,7 +814,7 @@
 
 
 def _order_read(event: Event, rivals: tuple[Rival, ...], words: str) -> str:
-    if not rivals:
+    if False:
         return f"rival {words}"
     clauses = []
     for rival in rivals:
```

Classification: 

#### analyst_iv_diagnose/gates.py:822:11:cond:if-False

cond / if-False; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -819,7 +819,7 @@
     clauses = []
     for rival in rivals:
         clause = f"rival {rival_name(rival)}: {hypotheses.fit_words(rival.fit)}"
-        if rival.fit.state == "cannot_say":
+        if False:
             clause += ", which does not discharge it"
         if rival.fit.state != "does_not_fit":
             sources = _alternatives(rival.sources)
```

Classification: 

#### analyst_iv_diagnose/gates.py:822:11:cond:if-True

cond / if-True; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -819,7 +819,7 @@
     clauses = []
     for rival in rivals:
         clause = f"rival {rival_name(rival)}: {hypotheses.fit_words(rival.fit)}"
-        if rival.fit.state == "cannot_say":
+        if True:
             clause += ", which does not discharge it"
         if rival.fit.state != "does_not_fit":
             sources = _alternatives(rival.sources)
```

Classification: 

#### analyst_iv_diagnose/gates.py:822:27:cmp:Eq->NotEq

cmp / Eq->NotEq; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -819,7 +819,7 @@
     clauses = []
     for rival in rivals:
         clause = f"rival {rival_name(rival)}: {hypotheses.fit_words(rival.fit)}"
-        if rival.fit.state == "cannot_say":
+        if rival.fit.state != "cannot_say":
             clause += ", which does not discharge it"
         if rival.fit.state != "does_not_fit":
             sources = _alternatives(rival.sources)
```

Classification: 

#### analyst_iv_diagnose/gates.py:822:41:str:append-X

str / append-X; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -819,7 +819,7 @@
     clauses = []
     for rival in rivals:
         clause = f"rival {rival_name(rival)}: {hypotheses.fit_words(rival.fit)}"
-        if rival.fit.state == "cannot_say":
+        if rival.fit.state == "cannot_sayX":
             clause += ", which does not discharge it"
         if rival.fit.state != "does_not_fit":
             sources = _alternatives(rival.sources)
```

Classification: 

#### analyst_iv_diagnose/gates.py:824:11:cond:if-True

cond / if-True; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -821,7 +821,7 @@
         clause = f"rival {rival_name(rival)}: {hypotheses.fit_words(rival.fit)}"
         if rival.fit.state == "cannot_say":
             clause += ", which does not discharge it"
-        if rival.fit.state != "does_not_fit":
+        if True:
             sources = _alternatives(rival.sources)
             clause += (
                 f";\nneeds an investigate sentence for {event.scope.text()} with read_source "
```

Classification: 

#### analyst_iv_diagnose/gates.py:824:11:cond:if-False

cond / if-False; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -821,7 +821,7 @@
         clause = f"rival {rival_name(rival)}: {hypotheses.fit_words(rival.fit)}"
         if rival.fit.state == "cannot_say":
             clause += ", which does not discharge it"
-        if rival.fit.state != "does_not_fit":
+        if False:
             sources = _alternatives(rival.sources)
             clause += (
                 f";\nneeds an investigate sentence for {event.scope.text()} with read_source "
```

Classification: 

#### analyst_iv_diagnose/gates.py:824:27:cmp:NotEq->Eq

cmp / NotEq->Eq; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -821,7 +821,7 @@
         clause = f"rival {rival_name(rival)}: {hypotheses.fit_words(rival.fit)}"
         if rival.fit.state == "cannot_say":
             clause += ", which does not discharge it"
-        if rival.fit.state != "does_not_fit":
+        if rival.fit.state == "does_not_fit":
             sources = _alternatives(rival.sources)
             clause += (
                 f";\nneeds an investigate sentence for {event.scope.text()} with read_source "
```

Classification: 

#### analyst_iv_diagnose/gates.py:824:43:str:append-X

str / append-X; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -821,7 +821,7 @@
         clause = f"rival {rival_name(rival)}: {hypotheses.fit_words(rival.fit)}"
         if rival.fit.state == "cannot_say":
             clause += ", which does not discharge it"
-        if rival.fit.state != "does_not_fit":
+        if rival.fit.state != "does_not_fitX":
             sources = _alternatives(rival.sources)
             clause += (
                 f";\nneeds an investigate sentence for {event.scope.text()} with read_source "
```

Classification: 

#### analyst_iv_diagnose/gates.py:830:8:call:pass

call / pass; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -827,7 +827,7 @@
                 f";\nneeds an investigate sentence for {event.scope.text()} with read_source "
                 f"{sources} earlier in the report"
             )
-        clauses.append(clause)
+        pass
     return ";\n".join(clauses)
 
 
```

Classification: 

### _state_words

#### analyst_iv_diagnose/gates.py:844:11:return:return-None

return / return-None; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -841,7 +841,7 @@
 
 
 def _state_words(read: Fit) -> str:
-    return f"{read.state} ({read.unread})" if read.state == "cannot_say" else read.state
+    return None
 
 
 def _alternatives(sources: tuple[str, ...]) -> str:
```

Classification: 

#### analyst_iv_diagnose/gates.py:844:46:cond:ifexp-False

cond / ifexp-False; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -841,7 +841,7 @@
 
 
 def _state_words(read: Fit) -> str:
-    return f"{read.state} ({read.unread})" if read.state == "cannot_say" else read.state
+    return f"{read.state} ({read.unread})" if False else read.state
 
 
 def _alternatives(sources: tuple[str, ...]) -> str:
```

Classification: 

#### analyst_iv_diagnose/gates.py:844:57:cmp:Eq->NotEq

cmp / Eq->NotEq; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -841,7 +841,7 @@
 
 
 def _state_words(read: Fit) -> str:
-    return f"{read.state} ({read.unread})" if read.state == "cannot_say" else read.state
+    return f"{read.state} ({read.unread})" if read.state != "cannot_say" else read.state
 
 
 def _alternatives(sources: tuple[str, ...]) -> str:
```

Classification: 

#### analyst_iv_diagnose/gates.py:844:71:str:append-X

str / append-X; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -841,7 +841,7 @@
 
 
 def _state_words(read: Fit) -> str:
-    return f"{read.state} ({read.unread})" if read.state == "cannot_say" else read.state
+    return f"{read.state} ({read.unread})" if read.state == "cannot_sayX" else read.state
 
 
 def _alternatives(sources: tuple[str, ...]) -> str:
```

Classification: 

### _alternatives

#### analyst_iv_diagnose/gates.py:849:11:return:return-None

return / return-None; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -846,7 +846,7 @@
 
 def _alternatives(sources: tuple[str, ...]) -> str:
     """`a, b or c`."""
-    return ", ".join(sources[:-1]) + " or " + sources[-1] if len(sources) > 1 else sources[0]
+    return None
 
 
 def _unread(checks: tuple[Check, ...], fits: tuple[Fit, ...]) -> tuple[str, ...]:
```

Classification: 

#### analyst_iv_diagnose/gates.py:849:55:int:1->0

int / 1->0; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -846,7 +846,7 @@
 
 def _alternatives(sources: tuple[str, ...]) -> str:
     """`a, b or c`."""
-    return ", ".join(sources[:-1]) + " or " + sources[-1] if len(sources) > 1 else sources[0]
+    return ", ".join(sources[:-1]) + " or " + sources[-0] if len(sources) > 1 else sources[0]
 
 
 def _unread(checks: tuple[Check, ...], fits: tuple[Fit, ...]) -> tuple[str, ...]:
```

Classification: 

#### analyst_iv_diagnose/gates.py:849:74:cmp:Gt->GtE

cmp / Gt->GtE; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -846,7 +846,7 @@
 
 def _alternatives(sources: tuple[str, ...]) -> str:
     """`a, b or c`."""
-    return ", ".join(sources[:-1]) + " or " + sources[-1] if len(sources) > 1 else sources[0]
+    return ", ".join(sources[:-1]) + " or " + sources[-1] if len(sources) >= 1 else sources[0]
 
 
 def _unread(checks: tuple[Check, ...], fits: tuple[Fit, ...]) -> tuple[str, ...]:
```

Classification: 

### _contrast_blockers

#### analyst_iv_diagnose/gates.py:905:30:str:append-X

str / append-X; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -902,7 +902,7 @@
         for entry in ledger
         if family_of(entry.location) == "contrast"
     }
-    fill = {"contrast_min_days": str(CONTRAST_MIN_DAYS)}
+    fill = {"contrast_min_daysX": str(CONTRAST_MIN_DAYS)}
     return [
         _blocker("contrast_not_comparable", event.id, {"ev": event.id, **fill})
         for event in events
```

Classification: 

#### analyst_iv_diagnose/gates.py:907:58:str:append-X

str / append-X; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -904,7 +904,7 @@
     }
     fill = {"contrast_min_days": str(CONTRAST_MIN_DAYS)}
     return [
-        _blocker("contrast_not_comparable", event.id, {"ev": event.id, **fill})
+        _blocker("contrast_not_comparable", event.id, {"evX": event.id, **fill})
         for event in events
         if event.id not in held
         and hypotheses.contrast_unread(ledger, event.scope.text()) == hypotheses.TOO_FEW_DAYS
```

Classification: 

### _log_blockers

#### analyst_iv_diagnose/gates.py:927:18:str:append-X

str / append-X; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -924,7 +924,7 @@
         _blocker(
             "log_coverage",
             fill={
-                "N": str(covered.events_listed),
+                "NX": str(covered.events_listed),
                 "D1": f"{covered.first_date}",
                 "D2": f"{covered.last_date}",
             },
```

Classification: 

#### analyst_iv_diagnose/gates.py:928:19:str:append-X

str / append-X; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -925,7 +925,7 @@
             "log_coverage",
             fill={
                 "N": str(covered.events_listed),
-                "D1": f"{covered.first_date}",
+                "D1X": f"{covered.first_date}",
                 "D2": f"{covered.last_date}",
             },
         )
```

Classification: 

#### analyst_iv_diagnose/gates.py:929:19:str:append-X

str / append-X; 198 test functions selected (file), 1284 test items ran. NOT CONFIRMED: judged by the 198 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/gates.py
+++ b/analyst_iv_diagnose/gates.py
@@ -926,7 +926,7 @@
             fill={
                 "N": str(covered.events_listed),
                 "D1": f"{covered.first_date}",
-                "D2": f"{covered.last_date}",
+                "D2X": f"{covered.last_date}",
             },
         )
     ]
```

Classification: 

## analyst_iv_diagnose/header.py (10 survivors)

### RetentionSpec

#### analyst_iv_diagnose/header.py:52:18:bool:True->False

bool / True->False; 138 test functions selected (file), 1090 test items ran. NOT CONFIRMED: judged by the 138 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/header.py
+++ b/analyst_iv_diagnose/header.py
@@ -49,7 +49,7 @@
 )
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class RetentionSpec:
     """The `retention.*` keys: what a retained player is."""
 
```

Classification: 

#### analyst_iv_diagnose/header.py:52:32:bool:True->False

bool / True->False; 138 test functions selected (file), 1090 test items ran. NOT CONFIRMED: judged by the 138 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/header.py
+++ b/analyst_iv_diagnose/header.py
@@ -49,7 +49,7 @@
 )
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class RetentionSpec:
     """The `retention.*` keys: what a retained player is."""
 
```

Classification: 

### PlayersSpec

#### analyst_iv_diagnose/header.py:66:18:bool:True->False

bool / True->False; 138 test functions selected (file), 1090 test items ran. NOT CONFIRMED: judged by the 138 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/header.py
+++ b/analyst_iv_diagnose/header.py
@@ -63,7 +63,7 @@
     ages: tuple[int, ...]  # (1, 7, 30) when the key is absent; the first is the headline age
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class PlayersSpec:
     """The `players.*` keys: what active and first_seen mean."""
 
```

Classification: 

#### analyst_iv_diagnose/header.py:66:32:bool:True->False

bool / True->False; 138 test functions selected (file), 1090 test items ran. NOT CONFIRMED: judged by the 138 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/header.py
+++ b/analyst_iv_diagnose/header.py
@@ -63,7 +63,7 @@
     ages: tuple[int, ...]  # (1, 7, 30) when the key is absent; the first is the headline age
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class PlayersSpec:
     """The `players.*` keys: what active and first_seen mean."""
 
```

Classification: 

### Header

#### analyst_iv_diagnose/header.py:74:18:bool:True->False

bool / True->False; 138 test functions selected (file), 1090 test items ran. NOT CONFIRMED: judged by the 138 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/header.py
+++ b/analyst_iv_diagnose/header.py
@@ -71,7 +71,7 @@
     first_seen: str
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Header:
     """Everything the run must know before it reads a table."""
 
```

Classification: 

#### analyst_iv_diagnose/header.py:74:32:bool:True->False

bool / True->False; 138 test functions selected (file), 1090 test items ran. NOT CONFIRMED: judged by the 138 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/header.py
+++ b/analyst_iv_diagnose/header.py
@@ -71,7 +71,7 @@
     first_seen: str
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Header:
     """Everything the run must know before it reads a table."""
 
```

Classification: 

### HeaderRead

#### analyst_iv_diagnose/header.py:94:18:bool:True->False

bool / True->False; 138 test functions selected (file), 1090 test items ran. NOT CONFIRMED: judged by the 138 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/header.py
+++ b/analyst_iv_diagnose/header.py
@@ -91,7 +91,7 @@
     source: str  # where it came from, printed in the Mapping block
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class HeaderRead:
     """What reading the header text gave: a header, or the questions that stop the run."""
 
```

Classification: 

#### analyst_iv_diagnose/header.py:94:32:bool:True->False

bool / True->False; 138 test functions selected (file), 1090 test items ran. NOT CONFIRMED: judged by the 138 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/header.py
+++ b/analyst_iv_diagnose/header.py
@@ -91,7 +91,7 @@
     source: str  # where it came from, printed in the Mapping block
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class HeaderRead:
     """What reading the header text gave: a header, or the questions that stop the run."""
 
```

Classification: 

### _Rule

#### analyst_iv_diagnose/header.py:103:18:bool:True->False

bool / True->False; 138 test functions selected (file), 1090 test items ran. NOT CONFIRMED: judged by the 138 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/header.py
+++ b/analyst_iv_diagnose/header.py
@@ -100,7 +100,7 @@
     facts: tuple[Fact, ...]  # one parsed fact per header line, located by the file's own line
 
 
-@dataclass(frozen=True)
+@dataclass(frozen=False)
 class _Rule:
     """What one key holds: the words that say so, how its text is read (a ValueError refuses it)
     and what to ask for when it is missing (empty for a key that is never asked for)."""
```

Classification: 

### _is_asked

#### analyst_iv_diagnose/header.py:331:15:return:return-None

return / return-None; 138 test functions selected (file), 1090 test items ran. NOT CONFIRMED: judged by the 138 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/header.py
+++ b/analyst_iv_diagnose/header.py
@@ -328,7 +328,7 @@
 def _is_asked(key: str, got: dict[str, Any]) -> bool:
     """A run cannot start without this key: it is always needed, or its set has begun."""
     if not _RULES[key].what:
-        return False
+        return None
     if key.startswith("retention."):
         return got.get("headline") == "retention" or _begun(got, "retention.")
     if key.startswith("players."):
```

Classification: 

## analyst_iv_diagnose/hypotheses.py (39 survivors)

### CauseRow

#### analyst_iv_diagnose/hypotheses.py:102:18:bool:True->False

bool / True->False; 128 test functions selected (file), 1206 test items ran. NOT CONFIRMED: judged by the 128 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -99,7 +99,7 @@
 )
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class CauseRow:
     """One row of the cause table: what a cause kind may declare and test.
 
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:102:32:bool:True->False

bool / True->False; 128 test functions selected (file), 1206 test items ran. NOT CONFIRMED: judged by the 128 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -99,7 +99,7 @@
 )
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class CauseRow:
     """One row of the cause table: what a cause kind may declare and test.
 
```

Classification: 

### Fit

#### analyst_iv_diagnose/hypotheses.py:198:18:bool:True->False

bool / True->False; 128 test functions selected (file), 1206 test items ran. NOT CONFIRMED: judged by the 128 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -195,7 +195,7 @@
 _PAUSE: Final = re.compile(r"\b(?:" + "|".join(PAUSE_WORDS) + r")\b", re.IGNORECASE)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Fit:
     """What code finds when it reads the entries a prediction names."""
 
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:198:32:bool:True->False

bool / True->False; 128 test functions selected (file), 1206 test items ran. NOT CONFIRMED: judged by the 128 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -195,7 +195,7 @@
 _PAUSE: Final = re.compile(r"\b(?:" + "|".join(PAUSE_WORDS) + r")\b", re.IGNORECASE)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Fit:
     """What code finds when it reads the entries a prediction names."""
 
```

Classification: 

### Rival

#### analyst_iv_diagnose/hypotheses.py:210:18:bool:True->False

bool / True->False; 128 test functions selected (file), 1206 test items ran. NOT CONFIRMED: judged by the 128 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -207,7 +207,7 @@
     detail: str  # the words printed in the fit line; every figure comes from the entries
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Rival:
     """Another cause that could account for the movement in the candidate window."""
 
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:210:32:bool:True->False

bool / True->False; 128 test functions selected (file), 1206 test items ran. NOT CONFIRMED: judged by the 128 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -207,7 +207,7 @@
     detail: str  # the words printed in the fit line; every figure comes from the entries
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Rival:
     """Another cause that could account for the movement in the candidate window."""
 
```

Classification: 

### fit_reading

#### analyst_iv_diagnose/hypotheses.py:270:42:cond:ifexp-True

cond / ifexp-True; 10 test functions selected (line), 26 test items ran. NOT CONFIRMED: judged by the 10 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -267,7 +267,7 @@
     was not read; the installs of the final text say when they first moved, not on how many days
     (the gate line says both)."""
     brief = _DAYS_OF_INSTALLS.sub(r", first \1 the base week on ", read.detail)
-    return read.state + (f" ({brief})" if brief else "")
+    return read.state + (f" ({brief})" if True else "")
 
 
 def fit_words(read: Fit) -> str:
```

Classification: 

### fit_words

#### analyst_iv_diagnose/hypotheses.py:276:69:cond:ifexp-True

cond / ifexp-True; 128 test functions selected (file), 1206 test items ran. NOT CONFIRMED: judged by the 128 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -273,7 +273,7 @@
 def fit_words(read: Fit) -> str:
     """A fit as the gate line and the named-cause row say it: the prediction, then its reading in
     full."""
-    return f"{read.predicts} {read.state}" + (f" ({read.detail})" if read.detail else "")
+    return f"{read.predicts} {read.state}" + (f" ({read.detail})" if True else "")
 
 
 def fit(
```

Classification: 

### rivals

#### analyst_iv_diagnose/hypotheses.py:338:67:bool:True->False

bool / True->False; 50 test functions selected (line), 912 test items ran. NOT CONFIRMED: judged by the 50 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -335,7 +335,7 @@
             ev="acquisition",
             cause_kind="acquisition",
             predicts=predicts,
-            fit=_fit_of(ledger, event, predicts, "additive", rival=True),
+            fit=_fit_of(ledger, event, predicts, "additive", rival=False),
             sources=CAUSE_TABLE["acquisition"].read_sources,
         )
         for predicts in distinguishing("acquisition")
```

Classification: 

### _fit_of

#### analyst_iv_diagnose/hypotheses.py:384:22:cond:ifexp-False

cond / ifexp-False; 54 test functions selected (line), 916 test items ran. NOT CONFIRMED: judged by the 54 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -381,7 +381,7 @@
         ledger,
         predicts,
         scope=scope,
-        event=None if rival else event.id,
+        event=None if False else event.id,
         headline_kind=headline_kind,
     )
 
```

Classification: 

### <module>

#### analyst_iv_diagnose/hypotheses.py:443:36:elem:delete-1

elem / delete-1; 128 test functions selected (file), 1206 test items ran. NOT CONFIRMED: judged by the 128 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -440,7 +440,7 @@
     ("movement", "change_pct"): "moved",
 }
 # The headline's change in the current window, in the order of what the movement says of it.
-_NET_CHANGE: Final = ("change_pct", "change", "change_pp")
+_NET_CHANGE: Final = ("change_pct", "change_pp")
 
 
 def _find(ledger: Ledger, family: str, **keys: str) -> Entry | None:
```

Classification: 

### _read_new_players

#### analyst_iv_diagnose/hypotheses.py:513:60:int:0->1

int / 0->1; 3 test functions selected (line), 10 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -510,7 +510,7 @@
         return _cannot_say(predicts, scope, UNDER_MOVE_FLOOR, reads)
     return Fit(
         predicts=predicts,
-        state="fits" if difference * Fraction(moved.text) > 0 else "does_not_fit",
+        state="fits" if difference * Fraction(moved.text) > 1 else "does_not_fit",
         unread=None,
         reads=reads,
         scope=scope,
```

Classification: 

### _read_installs

#### analyst_iv_diagnose/hypotheses.py:529:13:elem:delete-0

elem / delete-0; 30 test functions selected (line), 848 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -526,7 +526,7 @@
     above) the base week when the entries give them."""
     predicts: Predicts = "new_players_move_with_movement"
     percent = Fraction(change.text)
-    reads = (net.id, change.id)
+    reads = (change.id,)
     if abs(percent) < MOVE_FLOOR * 100:  # the entry is in percent, the floor is a fraction
         return _cannot_say(predicts, scope, UNDER_MOVE_FLOOR, reads)
     side = "below" if percent < 0 else "above"
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:529:19:elem:delete-1

elem / delete-1; 30 test functions selected (line), 848 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -526,7 +526,7 @@
     above) the base week when the entries give them."""
     predicts: Predicts = "new_players_move_with_movement"
     percent = Fraction(change.text)
-    reads = (net.id, change.id)
+    reads = (net.id,)
     if abs(percent) < MOVE_FLOOR * 100:  # the entry is in percent, the floor is a fraction
         return _cannot_say(predicts, scope, UNDER_MOVE_FLOOR, reads)
     side = "below" if percent < 0 else "above"
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:532:30:cmp:Lt->LtE

cmp / Lt->LtE; 30 test functions selected (line), 848 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -529,7 +529,7 @@
     reads = (net.id, change.id)
     if abs(percent) < MOVE_FLOOR * 100:  # the entry is in percent, the floor is a fraction
         return _cannot_say(predicts, scope, UNDER_MOVE_FLOOR, reads)
-    side = "below" if percent < 0 else "above"
+    side = "below" if percent <= 0 else "above"
     head = f"{_label(scope)} installs {_signed(change.text)}%"
     words = head
     first, days = installs.get(f"first_day_{side}_base"), installs.get(f"days_{side}_base")
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:532:32:int:0->1

int / 0->1; 30 test functions selected (line), 848 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -529,7 +529,7 @@
     reads = (net.id, change.id)
     if abs(percent) < MOVE_FLOOR * 100:  # the entry is in percent, the floor is a fraction
         return _cannot_say(predicts, scope, UNDER_MOVE_FLOOR, reads)
-    side = "below" if percent < 0 else "above"
+    side = "below" if percent < 1 else "above"
     head = f"{_label(scope)} installs {_signed(change.text)}%"
     words = head
     first, days = installs.get(f"first_day_{side}_base"), installs.get(f"days_{side}_base")
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:538:18:elem:delete-0

elem / delete-0; 28 test functions selected (line), 831 test items ran. NOT CONFIRMED: judged by the 28 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -535,7 +535,7 @@
     first, days = installs.get(f"first_day_{side}_base"), installs.get(f"days_{side}_base")
     length = _find(ledger, "window", win="W1", stat="length_days")
     if first is not None and first.text[:1].isdigit() and days is not None and length is not None:
-        reads += (first.id, days.id, length.id)
+        reads += (days.id, length.id)
         count = f"{days.text} of {length.text} days"
         words = f"{head}, {side} the base week on {count}, first on {first.text}"
     return Fit(
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:538:28:elem:delete-1

elem / delete-1; 28 test functions selected (line), 831 test items ran. NOT CONFIRMED: judged by the 28 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -535,7 +535,7 @@
     first, days = installs.get(f"first_day_{side}_base"), installs.get(f"days_{side}_base")
     length = _find(ledger, "window", win="W1", stat="length_days")
     if first is not None and first.text[:1].isdigit() and days is not None and length is not None:
-        reads += (first.id, days.id, length.id)
+        reads += (first.id, length.id)
         count = f"{days.text} of {length.text} days"
         words = f"{head}, {side} the base week on {count}, first on {first.text}"
     return Fit(
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:538:35:elem:delete-2

elem / delete-2; 28 test functions selected (line), 831 test items ran. NOT CONFIRMED: judged by the 28 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -535,7 +535,7 @@
     first, days = installs.get(f"first_day_{side}_base"), installs.get(f"days_{side}_base")
     length = _find(ledger, "window", win="W1", stat="length_days")
     if first is not None and first.text[:1].isdigit() and days is not None and length is not None:
-        reads += (first.id, days.id, length.id)
+        reads += (first.id, days.id)
         count = f"{days.text} of {length.text} days"
         words = f"{head}, {side} the base week on {count}, first on {first.text}"
     return Fit(
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:543:32:arith:Mult->Div

arith / Mult->Div; 30 test functions selected (line), 848 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -540,7 +540,7 @@
         words = f"{head}, {side} the base week on {count}, first on {first.text}"
     return Fit(
         predicts=predicts,
-        state="fits" if percent * Fraction(net.text) > 0 else "does_not_fit",
+        state="fits" if percent / Fraction(net.text) > 0 else "does_not_fit",
         unread=None,
         reads=reads,
         scope=scope,
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:543:53:cmp:Gt->GtE

cmp / Gt->GtE; 30 test functions selected (line), 848 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -540,7 +540,7 @@
         words = f"{head}, {side} the base week on {count}, first on {first.text}"
     return Fit(
         predicts=predicts,
-        state="fits" if percent * Fraction(net.text) > 0 else "does_not_fit",
+        state="fits" if percent * Fraction(net.text) >= 0 else "does_not_fit",
         unread=None,
         reads=reads,
         scope=scope,
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:543:55:int:0->1

int / 0->1; 30 test functions selected (line), 848 test items ran. NOT CONFIRMED: judged by the 30 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -540,7 +540,7 @@
         words = f"{head}, {side} the base week on {count}, first on {first.text}"
     return Fit(
         predicts=predicts,
-        state="fits" if percent * Fraction(net.text) > 0 else "does_not_fit",
+        state="fits" if percent * Fraction(net.text) > 1 else "does_not_fit",
         unread=None,
         reads=reads,
         scope=scope,
```

Classification: 

### _read_rate

#### analyst_iv_diagnose/hypotheses.py:595:7:cond:if-False

cond / if-False; 60 test functions selected (line), 944 test items ran. NOT CONFIRMED: judged by the 60 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -592,7 +592,7 @@
     that is a rate (its movement is in points), from its rate term."""
     predicts: Predicts = "rate_moves_with_movement"
     net = _net_change(ledger)
-    if net is None:
+    if False:
         return _cannot_say(predicts, scope, contrast_unread(ledger, scope))
     if event is not None:
         return _read_contrast(ledger, scope, event, net)
```

Classification: 

### _decide

#### analyst_iv_diagnose/hypotheses.py:613:33:arith:Mult->Div

arith / Mult->Div; 14 test functions selected (line), 33 test items ran. NOT CONFIRMED: judged by the 14 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -610,7 +610,7 @@
     sign and its size is not read; the rest cannot say."""
     predicts: Predicts = "rate_moves_with_movement"
     reads = tuple(entry.id for entry in (net, change, low, high))
-    sign = Fraction(change.text) * Fraction(net.text)
+    sign = Fraction(change.text) / Fraction(net.text)
     excludes = Fraction(low.text) > 0 or Fraction(high.text) < 0
     if sign > 0 and excludes and settled:
         state: FitState = "same sign, size not read"
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:615:12:cmp:Gt->GtE

cmp / Gt->GtE; 14 test functions selected (line), 33 test items ran. NOT CONFIRMED: judged by the 14 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -612,7 +612,7 @@
     reads = tuple(entry.id for entry in (net, change, low, high))
     sign = Fraction(change.text) * Fraction(net.text)
     excludes = Fraction(low.text) > 0 or Fraction(high.text) < 0
-    if sign > 0 and excludes and settled:
+    if sign >= 0 and excludes and settled:
         state: FitState = "same sign, size not read"
     elif sign < 0:
         state = "does_not_fit"
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:617:14:cmp:Lt->LtE

cmp / Lt->LtE; 11 test functions selected (line), 30 test items ran. NOT CONFIRMED: judged by the 11 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -614,7 +614,7 @@
     excludes = Fraction(low.text) > 0 or Fraction(high.text) < 0
     if sign > 0 and excludes and settled:
         state: FitState = "same sign, size not read"
-    elif sign < 0:
+    elif sign <= 0:
         state = "does_not_fit"
     else:
         return _cannot_say(predicts, scope, NOT_EXCLUDED, reads)
```

Classification: 

### _read_contrast

#### analyst_iv_diagnose/hypotheses.py:636:8:elem:delete-0

elem / delete-0; 54 test functions selected (line), 925 test items ran. NOT CONFIRMED: judged by the 54 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -633,7 +633,6 @@
     }
     start = _find(ledger, "event", ev=event, stat="start")
     needed = {
-        "rate_before",
         "rate_from",
         "change_pp",
         "low",
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:637:8:elem:delete-1

elem / delete-1; 54 test functions selected (line), 925 test items ran. NOT CONFIRMED: judged by the 54 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -634,7 +634,6 @@
     start = _find(ledger, "event", ev=event, stat="start")
     needed = {
         "rate_before",
-        "rate_from",
         "change_pp",
         "low",
         "high",
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:638:8:elem:delete-2

elem / delete-2; 54 test functions selected (line), 925 test items ran. NOT CONFIRMED: judged by the 54 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -635,7 +635,6 @@
     needed = {
         "rate_before",
         "rate_from",
-        "change_pp",
         "low",
         "high",
         "interval_level",
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:639:8:elem:delete-3

elem / delete-3; 54 test functions selected (line), 925 test items ran. NOT CONFIRMED: judged by the 54 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -636,7 +636,6 @@
         "rate_before",
         "rate_from",
         "change_pp",
-        "low",
         "high",
         "interval_level",
         "days_each_side",
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:640:8:elem:delete-4

elem / delete-4; 54 test functions selected (line), 925 test items ran. NOT CONFIRMED: judged by the 54 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -637,7 +637,6 @@
         "rate_from",
         "change_pp",
         "low",
-        "high",
         "interval_level",
         "days_each_side",
     }
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:641:8:elem:delete-5

elem / delete-5; 54 test functions selected (line), 925 test items ran. NOT CONFIRMED: judged by the 54 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -638,7 +638,6 @@
         "change_pp",
         "low",
         "high",
-        "interval_level",
         "days_each_side",
     }
     if start is None or not needed <= found.keys():
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:641:24:elem:delete-6

elem / delete-6; 54 test functions selected (line), 925 test items ran. NOT CONFIRMED: judged by the 54 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -639,7 +639,6 @@
         "low",
         "high",
         "interval_level",
-        "days_each_side",
     }
     if start is None or not needed <= found.keys():
         return _cannot_say("rate_moves_with_movement", scope, contrast_unread(ledger, scope))
```

Classification: 

### _read_segment_rate

#### analyst_iv_diagnose/hypotheses.py:664:7:cond:if-False

cond / if-False; 5 test functions selected (line), 9 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -661,7 +661,7 @@
     of the age), and the Newcombe interval of its retention cell in the current window."""
     predicts: Predicts = "rate_moves_with_movement"
     age = _first_age(ledger)
-    if age is None:
+    if False:
         return _cannot_say(predicts, scope, contrast_unread(ledger, scope))
     cell = {"win": "W1", "seg": scope, "age": age}
     if scope == "all":
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:675:22:boolop:Or->And

boolop / Or->And; 5 test functions selected (line), 9 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -672,7 +672,7 @@
         _find(ledger, "retention", **cell, stat=stat)
         for stat in ("cell_state", "newcombe_low", "newcombe_high", "interval_level")
     )
-    if change is None or state is None or low is None or high is None or level is None:
+    if change is None and state is None and low is None and high is None and level is None:
         return _cannot_say(predicts, scope, contrast_unread(ledger, scope))
     detail = (
         f"{_label(scope)} D{age} retention {_pp(change.text)} pp, {_level(level.text)}% interval "
```

Classification: 

### _read_rate_term

#### analyst_iv_diagnose/hypotheses.py:691:13:elem:delete-0

elem / delete-0; 2 test functions selected (line), 6 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -688,7 +688,7 @@
     term = _split_of(ledger, scope, parse(net.location).keys.get("age")).get("rate_term_pp")
     if term is None:
         return _cannot_say(predicts, scope, SHARE_NOT_READ)
-    reads = (net.id, term.id)
+    reads = (term.id,)
     size = Fraction(term.text)
     if abs(size) < SHARE_FLOOR * abs(Fraction(net.text)):
         return _cannot_say(predicts, scope, SHARE_NOT_READ, reads)
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:691:19:elem:delete-1

elem / delete-1; 2 test functions selected (line), 6 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -688,7 +688,7 @@
     term = _split_of(ledger, scope, parse(net.location).keys.get("age")).get("rate_term_pp")
     if term is None:
         return _cannot_say(predicts, scope, SHARE_NOT_READ)
-    reads = (net.id, term.id)
+    reads = (net.id,)
     size = Fraction(term.text)
     if abs(size) < SHARE_FLOOR * abs(Fraction(net.text)):
         return _cannot_say(predicts, scope, SHARE_NOT_READ, reads)
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:698:49:arith:Mult->Div

arith / Mult->Div; 2 test functions selected (line), 6 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -695,7 +695,7 @@
     detail = f"{_label(scope)} rate term {_pp(term.text)} pp of the net change {_pp(net.text)} pp"
     return Fit(
         predicts=predicts,
-        state="same sign, size not read" if size * Fraction(net.text) > 0 else "does_not_fit",
+        state="same sign, size not read" if size / Fraction(net.text) > 0 else "does_not_fit",
         unread=None,
         reads=reads,
         scope=scope,
```

Classification: 

#### analyst_iv_diagnose/hypotheses.py:698:70:cmp:Gt->GtE

cmp / Gt->GtE; 2 test functions selected (line), 6 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/hypotheses.py
+++ b/analyst_iv_diagnose/hypotheses.py
@@ -695,7 +695,7 @@
     detail = f"{_label(scope)} rate term {_pp(term.text)} pp of the net change {_pp(net.text)} pp"
     return Fit(
         predicts=predicts,
-        state="same sign, size not read" if size * Fraction(net.text) > 0 else "does_not_fit",
+        state="same sign, size not read" if size * Fraction(net.text) >= 0 else "does_not_fit",
         unread=None,
         reads=reads,
         scope=scope,
```

Classification: 

## analyst_iv_diagnose/inputs.py (4 survivors)

### Inputs

#### analyst_iv_diagnose/inputs.py:86:18:bool:True->False

bool / True->False; 110 test functions selected (file), 988 test items ran. NOT CONFIRMED: judged by the 110 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/inputs.py
+++ b/analyst_iv_diagnose/inputs.py
@@ -83,7 +83,7 @@
 _NOT_TEXT = ("Cc", "Cf", "Cs")  # Unicode categories: control, format, surrogate
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Inputs:
     """Everything the door read."""
 
```

Classification: 

#### analyst_iv_diagnose/inputs.py:86:32:bool:True->False

bool / True->False; 110 test functions selected (file), 988 test items ran. NOT CONFIRMED: judged by the 110 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/inputs.py
+++ b/analyst_iv_diagnose/inputs.py
@@ -83,7 +83,7 @@
 _NOT_TEXT = ("Cc", "Cf", "Cs")  # Unicode categories: control, format, surrogate
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Inputs:
     """Everything the door read."""
 
```

Classification: 

### _File

#### analyst_iv_diagnose/inputs.py:100:18:bool:True->False

bool / True->False; 110 test functions selected (file), 988 test items ran. NOT CONFIRMED: judged by the 110 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/inputs.py
+++ b/analyst_iv_diagnose/inputs.py
@@ -97,7 +97,7 @@
     notes: tuple[str, ...]  # what was not read, in words (a picture of a Word brief)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class _File:
     name: str
     kind: Kind
```

Classification: 

#### analyst_iv_diagnose/inputs.py:100:32:bool:True->False

bool / True->False; 110 test functions selected (file), 988 test items ran. NOT CONFIRMED: judged by the 110 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/inputs.py
+++ b/analyst_iv_diagnose/inputs.py
@@ -97,7 +97,7 @@
     notes: tuple[str, ...]  # what was not read, in words (a picture of a Word brief)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class _File:
     name: str
     kind: Kind
```

Classification: 

## analyst_iv_diagnose/ledger.py (5 survivors)

### Fact

#### analyst_iv_diagnose/ledger.py:33:32:bool:True->False

bool / True->False; 449 test functions selected (file), 2794 test items ran. NOT CONFIRMED: judged by the 449 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/ledger.py
+++ b/analyst_iv_diagnose/ledger.py
@@ -30,7 +30,7 @@
     return ENTRY_ID.fullmatch(text) is not None
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Fact:
     """What a reader or the bridge hands to the ledger; the ledger adds the id."""
 
```

Classification: 

### Entry

#### analyst_iv_diagnose/ledger.py:63:18:bool:True->False

bool / True->False; 449 test functions selected (file), 2794 test items ran. NOT CONFIRMED: judged by the 449 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/ledger.py
+++ b/analyst_iv_diagnose/ledger.py
@@ -60,7 +60,7 @@
             raise ValueError(f"{where}: value {self.value!r} is not a finite number")
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Entry:
     """A ledger entry: a Fact with an id (E1, E2, ...)."""
 
```

Classification: 

#### analyst_iv_diagnose/ledger.py:63:32:bool:True->False

bool / True->False; 449 test functions selected (file), 2794 test items ran. NOT CONFIRMED: judged by the 449 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/ledger.py
+++ b/analyst_iv_diagnose/ledger.py
@@ -60,7 +60,7 @@
             raise ValueError(f"{where}: value {self.value!r} is not a finite number")
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Entry:
     """A ledger entry: a Fact with an id (E1, E2, ...)."""
 
```

Classification: 

### InputRecord

#### analyst_iv_diagnose/ledger.py:80:18:bool:True->False

bool / True->False; 449 test functions selected (file), 2794 test items ran. NOT CONFIRMED: judged by the 449 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/ledger.py
+++ b/analyst_iv_diagnose/ledger.py
@@ -77,7 +77,7 @@
     withheld: bool = False
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class InputRecord:
     """Which bytes were read: one per input file, in --inputs order."""
 
```

Classification: 

#### analyst_iv_diagnose/ledger.py:80:32:bool:True->False

bool / True->False; 449 test functions selected (file), 2794 test items ran. NOT CONFIRMED: judged by the 449 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/ledger.py
+++ b/analyst_iv_diagnose/ledger.py
@@ -77,7 +77,7 @@
     withheld: bool = False
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class InputRecord:
     """Which bytes were read: one per input file, in --inputs order."""
 
```

Classification: 

## analyst_iv_diagnose/lifecycle.py (2 survivors)

### Transition

#### analyst_iv_diagnose/lifecycle.py:25:18:bool:True->False

bool / True->False; 140 test functions selected (file), 1117 test items ran. NOT CONFIRMED: judged by the 140 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/lifecycle.py
+++ b/analyst_iv_diagnose/lifecycle.py
@@ -22,7 +22,7 @@
 }
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Transition:
     """The flows between the players active before and the players active after."""
 
```

Classification: 

#### analyst_iv_diagnose/lifecycle.py:25:32:bool:True->False

bool / True->False; 140 test functions selected (file), 1117 test items ran. NOT CONFIRMED: judged by the 140 selected test functions only (see the note at the top).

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

## analyst_iv_diagnose/locations.py (8 survivors)

### Location

#### analyst_iv_diagnose/locations.py:57:18:bool:True->False

bool / True->False; 368 test functions selected (file), 2695 test items ran. NOT CONFIRMED: judged by the 368 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/locations.py
+++ b/analyst_iv_diagnose/locations.py
@@ -54,7 +54,7 @@
     """A location outside the grammar."""
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Location:
     """A parsed location: its kind and its keys, in KEY_ORDER."""
 
```

Classification: 

#### analyst_iv_diagnose/locations.py:57:32:bool:True->False

bool / True->False; 368 test functions selected (file), 2695 test items ran. NOT CONFIRMED: judged by the 368 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/locations.py
+++ b/analyst_iv_diagnose/locations.py
@@ -54,7 +54,7 @@
     """A location outside the grammar."""
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Location:
     """A parsed location: its kind and its keys, in KEY_ORDER."""
 
```

Classification: 

### FamilySpec

#### analyst_iv_diagnose/locations.py:65:18:bool:True->False

bool / True->False; 368 test functions selected (file), 2695 test items ran. NOT CONFIRMED: judged by the 368 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/locations.py
+++ b/analyst_iv_diagnose/locations.py
@@ -62,7 +62,7 @@
     keys: Mapping[str, str]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class FamilySpec:
     """The keys and the statistics of one family."""
 
```

Classification: 

#### analyst_iv_diagnose/locations.py:65:32:bool:True->False

bool / True->False; 368 test functions selected (file), 2695 test items ran. NOT CONFIRMED: judged by the 368 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/locations.py
+++ b/analyst_iv_diagnose/locations.py
@@ -62,7 +62,7 @@
     keys: Mapping[str, str]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class FamilySpec:
     """The keys and the statistics of one family."""
 
```

Classification: 

### parse

#### analyst_iv_diagnose/locations.py:368:12:int:1->0

int / 1->0; 368 test functions selected (file), 2695 test items ran. NOT CONFIRMED: judged by the 368 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/locations.py
+++ b/analyst_iv_diagnose/locations.py
@@ -365,7 +365,7 @@
     """Read a location back, decoding each JSON string in place; raises LocationError."""
     kind = text.partition("|")[0]
     keys: dict[str, str] = {}
-    last = -1
+    last = -0
     end = len(kind)
     while end < len(text):  # text[end] is a "|"
         start = end + 1
```

Classification: 

#### analyst_iv_diagnose/locations.py:373:18:cmp:Lt->LtE

cmp / Lt->LtE; 368 test functions selected (file), 2695 test items ran. NOT CONFIRMED: judged by the 368 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/locations.py
+++ b/analyst_iv_diagnose/locations.py
@@ -370,7 +370,7 @@
     while end < len(text):  # text[end] is a "|"
         start = end + 1
         equals = text.find("=", start)
-        if equals < 0:
+        if equals <= 0:
             raise LocationError(f"no = in {text[start:]!r}")
         key = text[start:equals]
         rank = _position(key)
```

Classification: 

#### analyst_iv_diagnose/locations.py:373:20:int:0->1

int / 0->1; 368 test functions selected (file), 2695 test items ran. NOT CONFIRMED: judged by the 368 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/locations.py
+++ b/analyst_iv_diagnose/locations.py
@@ -370,7 +370,7 @@
     while end < len(text):  # text[end] is a "|"
         start = end + 1
         equals = text.find("=", start)
-        if equals < 0:
+        if equals < 1:
             raise LocationError(f"no = in {text[start:]!r}")
         key = text[start:equals]
         rank = _position(key)
```

Classification: 

#### analyst_iv_diagnose/locations.py:379:16:cmp:Lt->LtE

cmp / Lt->LtE; 368 test functions selected (file), 2695 test items ran. NOT CONFIRMED: judged by the 368 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/locations.py
+++ b/analyst_iv_diagnose/locations.py
@@ -376,7 +376,7 @@
         rank = _position(key)
         if key in keys:
             raise LocationError(f"the key {key!r} is repeated")
-        if rank < last:
+        if rank <= last:
             raise LocationError(f"the key {key!r} is out of order")
         last = rank
         try:
```

Classification: 

## analyst_iv_diagnose/parameters.py (2 survivors)

### Parameter

#### analyst_iv_diagnose/parameters.py:35:18:bool:True->False

bool / True->False; 3 test functions selected (file), 22 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/parameters.py
+++ b/analyst_iv_diagnose/parameters.py
@@ -32,7 +32,7 @@
 ]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Parameter:
     """One parameter as its `parameters` entry writes it."""
 
```

Classification: 

#### analyst_iv_diagnose/parameters.py:35:32:bool:True->False

bool / True->False; 3 test functions selected (file), 22 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/parameters.py
+++ b/analyst_iv_diagnose/parameters.py
@@ -32,7 +32,7 @@
 ]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Parameter:
     """One parameter as its `parameters` entry writes it."""
 
```

Classification: 

## analyst_iv_diagnose/periods.py (4 survivors)

### DateRange

#### analyst_iv_diagnose/periods.py:25:18:bool:True->False

bool / True->False; 335 test functions selected (file), 1729 test items ran. NOT CONFIRMED: judged by the 335 selected test functions only (see the note at the top).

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

bool / True->False; 335 test functions selected (file), 1729 test items ran. NOT CONFIRMED: judged by the 335 selected test functions only (see the note at the top).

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

bool / True->False; 335 test functions selected (file), 1729 test items ran. NOT CONFIRMED: judged by the 335 selected test functions only (see the note at the top).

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

bool / True->False; 335 test functions selected (file), 1729 test items ran. NOT CONFIRMED: judged by the 335 selected test functions only (see the note at the top).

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

## analyst_iv_diagnose/premise.py (9 survivors)

### <module>

#### analyst_iv_diagnose/premise.py:46:8:elem:delete-0

elem / delete-0; 58 test functions selected (file), 902 test items ran. NOT CONFIRMED: judged by the 58 selected test functions only (see the note at the top).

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

#### analyst_iv_diagnose/premise.py:57:8:elem:delete-3

elem / delete-3; 58 test functions selected (file), 902 test items ran. NOT CONFIRMED: judged by the 58 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/premise.py
+++ b/analyst_iv_diagnose/premise.py
@@ -54,7 +54,6 @@
         "speak to is the empty string.",
         "The five fields, each a string:\n"
         + "\n".join(f"- {name}: {ask}" for name, ask in _ASKS.items()),
-        "Return one JSON object with exactly these five fields.",
         DATA_HANDLING,
     ]
 )
```

Classification: 

### PremiseQuotes

#### analyst_iv_diagnose/premise.py:84:18:bool:True->False

bool / True->False; 58 test functions selected (file), 902 test items ran. NOT CONFIRMED: judged by the 58 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/premise.py
+++ b/analyst_iv_diagnose/premise.py
@@ -81,7 +81,7 @@
 )
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class PremiseQuotes:
     """The accepted quotations; a quote that is not found in one brief paragraph is ''."""
 
```

Classification: 

#### analyst_iv_diagnose/premise.py:84:32:bool:True->False

bool / True->False; 58 test functions selected (file), 902 test items ran. NOT CONFIRMED: judged by the 58 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/premise.py
+++ b/analyst_iv_diagnose/premise.py
@@ -81,7 +81,7 @@
 )
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class PremiseQuotes:
     """The accepted quotations; a quote that is not found in one brief paragraph is ''."""
 
```

Classification: 

### Premise

#### analyst_iv_diagnose/premise.py:96:18:bool:True->False

bool / True->False; 58 test functions selected (file), 902 test items ran. NOT CONFIRMED: judged by the 58 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/premise.py
+++ b/analyst_iv_diagnose/premise.py
@@ -93,7 +93,7 @@
     paragraph_of: dict[str, int]  # field -> the number of the brief paragraph that holds it
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Premise:
     """The quotations read against the run: the seven statements that become entries, and the
     segment that the brief names (a segment is not an entry: its figures are the split's)."""
```

Classification: 

#### analyst_iv_diagnose/premise.py:96:32:bool:True->False

bool / True->False; 58 test functions selected (file), 902 test items ran. NOT CONFIRMED: judged by the 58 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/premise.py
+++ b/analyst_iv_diagnose/premise.py
@@ -93,7 +93,7 @@
     paragraph_of: dict[str, int]  # field -> the number of the brief paragraph that holds it
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Premise:
     """The quotations read against the run: the seven statements that become entries, and the
     segment that the brief names (a segment is not an entry: its figures are the split's)."""
```

Classification: 

### _paragraph

#### analyst_iv_diagnose/premise.py:172:15:return:return-None

return / return-None; 2 test functions selected (line), 6 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/premise.py
+++ b/analyst_iv_diagnose/premise.py
@@ -169,7 +169,7 @@
 def _paragraph(quote: str, brief: tuple[Entry, ...]) -> int:
     """The number of the first entry that holds the quote, or 0 when none does or it is short."""
     if len(quote) < MIN_QUOTE_CHARS:
-        return 0
+        return None
     return next((n for n, entry in enumerate(brief, start=1) if quote_in(entry.text, quote)), 0)
 
 
```

Classification: 

### _size

#### analyst_iv_diagnose/premise.py:251:21:int:1->0

int / 1->0; 58 test functions selected (file), 902 test items ran. NOT CONFIRMED: judged by the 58 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/premise.py
+++ b/analyst_iv_diagnose/premise.py
@@ -248,7 +248,7 @@
     computed = change_pct if unit else change
     if not change_pct or len(decimals) > len(computed.partition(".")[2]):
         return figure + unit, NOT_COMPUTABLE
-    places = Decimal(1).scaleb(-len(decimals))
+    places = Decimal(0).scaleb(-len(decimals))
     shown = abs(Decimal(computed)).quantize(places, rounding=ROUND_HALF_UP)
     agrees = shown == Decimal(figure.replace(",", ""))
     verdict, verb = ("yes", "agree") if agrees else ("no", "differ")
```

Classification: 

### _verdict

#### analyst_iv_diagnose/premise.py:274:22:str:append-X

str / append-X; 58 test functions selected (file), 902 test items ran. NOT CONFIRMED: judged by the 58 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/premise.py
+++ b/analyst_iv_diagnose/premise.py
@@ -271,7 +271,7 @@
 
 def _verdict(word: str, sign: str, what: str) -> str:
     """`yes` when the word points the way of the sign; both are written out."""
-    words = {"positive": UP_WORDS, "negative": DOWN_WORDS}.get(sign, frozenset())
+    words = {"positiveX": UP_WORDS, "negative": DOWN_WORDS}.get(sign, frozenset())
     return f"{'yes' if word in words else 'no'}: the brief says {word}; {what} is {sign}"
 
 
```

Classification: 

## analyst_iv_diagnose/problems.py (4 survivors)

### Problem

#### analyst_iv_diagnose/problems.py:23:18:bool:True->False

bool / True->False; 40 test functions selected (file), 233 test items ran. NOT CONFIRMED: judged by the 40 selected test functions only (see the note at the top).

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

bool / True->False; 40 test functions selected (file), 233 test items ran. NOT CONFIRMED: judged by the 40 selected test functions only (see the note at the top).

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

bool / True->False; 40 test functions selected (file), 233 test items ran. NOT CONFIRMED: judged by the 40 selected test functions only (see the note at the top).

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

bool / True->False; 40 test functions selected (file), 233 test items ran. NOT CONFIRMED: judged by the 40 selected test functions only (see the note at the top).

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

## analyst_iv_diagnose/quality.py (37 survivors)

### Check

#### analyst_iv_diagnose/quality.py:60:18:bool:True->False

bool / True->False; 135 test functions selected (file), 1085 test items ran. NOT CONFIRMED: judged by the 135 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -57,7 +57,7 @@
 CheckAction = Literal["rerun_when_complete", "fix_tracking", "provide_data", "investigate"]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Check:
     """One check and what it found."""
 
```

Classification: 

#### analyst_iv_diagnose/quality.py:60:32:bool:True->False

bool / True->False; 135 test functions selected (file), 1085 test items ran. NOT CONFIRMED: judged by the 135 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -57,7 +57,7 @@
 CheckAction = Literal["rerun_when_complete", "fix_tracking", "provide_data", "investigate"]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Check:
     """One check and what it found."""
 
```

Classification: 

### Withhold

#### analyst_iv_diagnose/quality.py:72:18:bool:True->False

bool / True->False; 135 test functions selected (file), 1085 test items ran. NOT CONFIRMED: judged by the 135 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -69,7 +69,7 @@
     action: CheckAction | None
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Withhold:
     """What a failed check withholds from the ledger and the action it allows."""
 
```

Classification: 

#### analyst_iv_diagnose/quality.py:72:32:bool:True->False

bool / True->False; 135 test functions selected (file), 1085 test items ran. NOT CONFIRMED: judged by the 135 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -69,7 +69,7 @@
     action: CheckAction | None
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Withhold:
     """What a failed check withholds from the ledger and the action it allows."""
 
```

Classification: 

### _cells_complete

#### analyst_iv_diagnose/quality.py:249:38:cond:ifexp-True

cond / ifexp-True; 11 test functions selected (line), 27 test items ran. NOT CONFIRMED: judged by the 11 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -246,7 +246,7 @@
 
 
 def _cells_complete(header: Header, windows: Windows, table: RetentionTable) -> Check:
-    age = header.retention.ages[0] if header.retention else 1
+    age = header.retention.ages[0] if True else 1
     due = {
         cohort for window in (windows.base, windows.current) for cohort in _cohorts(table, window)
     }
```

Classification: 

#### analyst_iv_diagnose/quality.py:249:60:int:1->0

int / 1->0; 11 test functions selected (line), 27 test items ran. NOT CONFIRMED: judged by the 11 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -246,7 +246,7 @@
 
 
 def _cells_complete(header: Header, windows: Windows, table: RetentionTable) -> Check:
-    age = header.retention.ages[0] if header.retention else 1
+    age = header.retention.ages[0] if header.retention else 0
     due = {
         cohort for window in (windows.base, windows.current) for cohort in _cohorts(table, window)
     }
```

Classification: 

#### analyst_iv_diagnose/quality.py:251:30:elem:delete-0

elem / delete-0; 11 test functions selected (line), 27 test items ran. NOT CONFIRMED: judged by the 11 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -248,7 +248,7 @@
 def _cells_complete(header: Header, windows: Windows, table: RetentionTable) -> Check:
     age = header.retention.ages[0] if header.retention else 1
     due = {
-        cohort for window in (windows.base, windows.current) for cohort in _cohorts(table, window)
+        cohort for window in (windows.current,) for cohort in _cohorts(table, window)
     }
     held = [
         cell
```

Classification: 

#### analyst_iv_diagnose/quality.py:256:11:cond:comp-False

cond / comp-False; 11 test functions selected (line), 27 test items ran. NOT CONFIRMED: judged by the 11 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -253,7 +253,7 @@
     held = [
         cell
         for cell in table.cells
-        if cell.dim is None and cell.age == age and (cell.cohort_start, cell.cohort_end) in due
+        if False
     ]
     # a cohort with no row at the age is a cell that is not there: it is read as blank, so that a
     # window with a cohort that is not yet observable is not valued over the cohorts that are
```

Classification: 

#### analyst_iv_diagnose/quality.py:256:70:elem:delete-1

elem / delete-1; 11 test functions selected (line), 27 test items ran. NOT CONFIRMED: judged by the 11 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -253,7 +253,7 @@
     held = [
         cell
         for cell in table.cells
-        if cell.dim is None and cell.age == age and (cell.cohort_start, cell.cohort_end) in due
+        if cell.dim is None and cell.age == age and (cell.cohort_start,) in due
     ]
     # a cohort with no row at the age is a cell that is not there: it is read as blank, so that a
     # window with a cohort that is not yet observable is not valued over the cohorts that are
```

Classification: 

### _cohorts

#### analyst_iv_diagnose/quality.py:285:7:cond:if-False

cond / if-False; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -282,7 +282,7 @@
 
 def _cohorts(table: RetentionTable, window: DateRange) -> list[tuple[date, date]]:
     """The cohorts a window holds: each of its days, or for 7-day cohorts the window itself."""
-    if table.cohort_grain == "week":
+    if False:
         return [(window.first, window.last)]
     return [(day, day) for day in window.dates()]
 
```

Classification: 

#### analyst_iv_diagnose/quality.py:285:34:str:append-X

str / append-X; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -282,7 +282,7 @@
 
 def _cohorts(table: RetentionTable, window: DateRange) -> list[tuple[date, date]]:
     """The cohorts a window holds: each of its days, or for 7-day cohorts the window itself."""
-    if table.cohort_grain == "week":
+    if table.cohort_grain == "weekX":
         return [(window.first, window.last)]
     return [(day, day) for day in window.dates()]
 
```

Classification: 

### _rows_complete

#### analyst_iv_diagnose/quality.py:305:50:elem:delete-1

elem / delete-1; 27 test functions selected (line), 335 test items ran. NOT CONFIRMED: judged by the 27 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -302,7 +302,7 @@
     )
     faults = [] if retention is None else _retention_faults(retention, header, windows)
     if data is not None and retention is not None:
-        faults = [*_other_letters(data, retention), *faults]
+        faults = [*_other_letters(data, retention)]
     holes += len(faults)
     if not holes:
         return _check("rows_complete", "passed")
```

Classification: 

### _other_letters

#### analyst_iv_diagnose/quality.py:321:52:cond:comp-True

cond / comp-True; 26 test functions selected (line), 334 test items ran. NOT CONFIRMED: judged by the 26 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -318,7 +318,7 @@
     A value that the breakdown does not hold in any letters is no fault."""
     faults = []
     for column in table.segment_columns:
-        held = {cell.seg for cell in table.cells if cell.dim == column}
+        held = {cell.seg for cell in table.cells if True}
         for index, dim in enumerate(data.dimensions):
             if column.casefold() != dim.casefold():
                 continue
```

Classification: 

### _retention_faults

#### analyst_iv_diagnose/quality.py:344:59:elem:delete-0

elem / delete-0; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -341,7 +341,7 @@
     declared age that is blank or has no row although it is due, and a cohort whose size is not
     the same in every age row. A cell that is not yet observable may be blank; an age that the
     header does not declare is not read but for the size of its cohorts."""
-    ages = header.retention.ages if header.retention else (1, 7, 30)
+    ages = header.retention.ages if header.retention else (7, 30)
     faults: list[str] = []
     rows: dict[tuple[date, date, int, str | None, str], Cell] = {}
     for cell in table.cells:
```

Classification: 

#### analyst_iv_diagnose/quality.py:344:59:int:1->0

int / 1->0; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -341,7 +341,7 @@
     declared age that is blank or has no row although it is due, and a cohort whose size is not
     the same in every age row. A cell that is not yet observable may be blank; an age that the
     header does not declare is not read but for the size of its cohorts."""
-    ages = header.retention.ages if header.retention else (1, 7, 30)
+    ages = header.retention.ages if header.retention else (0, 7, 30)
     faults: list[str] = []
     rows: dict[tuple[date, date, int, str | None, str], Cell] = {}
     for cell in table.cells:
```

Classification: 

#### analyst_iv_diagnose/quality.py:344:63:elem:delete-2

elem / delete-2; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -341,7 +341,7 @@
     declared age that is blank or has no row although it is due, and a cohort whose size is not
     the same in every age row. A cell that is not yet observable may be blank; an age that the
     header does not declare is not read but for the size of its cohorts."""
-    ages = header.retention.ages if header.retention else (1, 7, 30)
+    ages = header.retention.ages if header.retention else (1, 7)
     faults: list[str] = []
     rows: dict[tuple[date, date, int, str | None, str], Cell] = {}
     for cell in table.cells:
```

Classification: 

#### analyst_iv_diagnose/quality.py:356:35:elem:delete-0

elem / delete-0; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -353,7 +353,7 @@
         name = f"{cell.cohort_start} D{cell.age} {_row_name(cell.dim, cell.seg)}"
         faults.append(f"{name} is repeated at {where}")
     units = {cell.age: cell.age_unit for cell in table.cells}
-    for dim, seg in dict.fromkeys([(None, "all"), *((cell.dim, cell.seg) for cell in table.cells)]):
+    for dim, seg in dict.fromkeys([*((cell.dim, cell.seg) for cell in table.cells)]):
         for window in (windows.base, windows.current):
             for start, end in _cohorts(table, window):
                 for age in ages:
```

Classification: 

#### analyst_iv_diagnose/quality.py:357:23:elem:delete-0

elem / delete-0; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -354,7 +354,7 @@
         faults.append(f"{name} is repeated at {where}")
     units = {cell.age: cell.age_unit for cell in table.cells}
     for dim, seg in dict.fromkeys([(None, "all"), *((cell.dim, cell.seg) for cell in table.cells)]):
-        for window in (windows.base, windows.current):
+        for window in (windows.current,):
             for start, end in _cohorts(table, window):
                 for age in ages:
                     found = rows.get((start, end, age, dim, seg))
```

Classification: 

### _blank

#### analyst_iv_diagnose/quality.py:387:36:cond:ifexp-False

cond / ifexp-False; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -384,7 +384,7 @@
     seg: str,
 ) -> Cell:
     """The cell that a row the table lacks would be: blank, of nobody."""
-    unit = units.get(age, "week" if table.cohort_grain == "week" else "day")
+    unit = units.get(age, "week" if False else "day")
     return Cell(
         cohort_start=start, cohort_end=end, age=age, age_unit=unit,
         cohort_size=0, retained=None, dim=dim, seg=seg, line=0,
```

Classification: 

#### analyst_iv_diagnose/quality.py:387:36:cond:ifexp-True

cond / ifexp-True; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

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

#### analyst_iv_diagnose/quality.py:387:55:cmp:Eq->NotEq

cmp / Eq->NotEq; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -384,7 +384,7 @@
     seg: str,
 ) -> Cell:
     """The cell that a row the table lacks would be: blank, of nobody."""
-    unit = units.get(age, "week" if table.cohort_grain == "week" else "day")
+    unit = units.get(age, "week" if table.cohort_grain != "week" else "day")
     return Cell(
         cohort_start=start, cohort_end=end, age=age, age_unit=unit,
         cohort_size=0, retained=None, dim=dim, seg=seg, line=0,
```

Classification: 

#### analyst_iv_diagnose/quality.py:387:63:str:append-X

str / append-X; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -384,7 +384,7 @@
     seg: str,
 ) -> Cell:
     """The cell that a row the table lacks would be: blank, of nobody."""
-    unit = units.get(age, "week" if table.cohort_grain == "week" else "day")
+    unit = units.get(age, "week" if table.cohort_grain == "weekX" else "day")
     return Cell(
         cohort_start=start, cohort_end=end, age=age, age_unit=unit,
         cohort_size=0, retained=None, dim=dim, seg=seg, line=0,
```

Classification: 

#### analyst_iv_diagnose/quality.py:390:20:int:0->1

int / 0->1; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -387,7 +387,7 @@
     unit = units.get(age, "week" if table.cohort_grain == "week" else "day")
     return Cell(
         cohort_start=start, cohort_end=end, age=age, age_unit=unit,
-        cohort_size=0, retained=None, dim=dim, seg=seg, line=0,
+        cohort_size=1, retained=None, dim=dim, seg=seg, line=0,
     )  # fmt: skip
 
 
```

Classification: 

#### analyst_iv_diagnose/quality.py:390:61:int:0->1

int / 0->1; 39 test functions selected (line), 357 test items ran. NOT CONFIRMED: judged by the 39 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -387,7 +387,7 @@
     unit = units.get(age, "week" if table.cohort_grain == "week" else "day")
     return Cell(
         cohort_start=start, cohort_end=end, age=age, age_unit=unit,
-        cohort_size=0, retained=None, dim=dim, seg=seg, line=0,
+        cohort_size=0, retained=None, dim=dim, seg=seg, line=1,
     )  # fmt: skip
 
 
```

Classification: 

### _row_name

#### analyst_iv_diagnose/quality.py:395:20:cond:ifexp-False

cond / ifexp-False; 6 test functions selected (line), 12 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -392,7 +392,7 @@
 
 
 def _row_name(dim: str | None, seg: str) -> str:
-    return "all" if dim is None else f"{dim}={seg}"
+    return "all" if False else f"{dim}={seg}"
 
 
 def _holes(
```

Classification: 

### _holes

#### analyst_iv_diagnose/quality.py:428:63:int:0->1

int / 0->1; 5 test functions selected (line), 35 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -425,7 +425,7 @@
     ]
     reach = ""
     if short:
-        day, name, window = min(short, key=lambda found: found[0])
+        day, name, window = min(short, key=lambda found: found[1])
         side = (
             f"after the last period {periods[-1]}"
             if day > last
```

Classification: 

#### analyst_iv_diagnose/quality.py:431:19:cmp:Gt->GtE

cmp / Gt->GtE; 5 test functions selected (line), 35 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -428,7 +428,7 @@
         day, name, window = min(short, key=lambda found: found[0])
         side = (
             f"after the last period {periods[-1]}"
-            if day > last
+            if day >= last
             else f"before the first period {periods[0]}"
         )
         reach = (
```

Classification: 

### _cell

#### analyst_iv_diagnose/quality.py:508:93:bool:True->False

bool / True->False; 5 test functions selected (line), 16 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -505,7 +505,7 @@
         name = TOTAL
     else:
         name = ";".join(
-            f"{dimension}={value}" for dimension, value in zip(data.dimensions, dims, strict=True)
+            f"{dimension}={value}" for dimension, value in zip(data.dimensions, dims, strict=False)
         )
     return name if step is None else f"{name}, step {step}"
 
```

Classification: 

### _counts

#### analyst_iv_diagnose/quality.py:516:33:boolop:And->Or

boolop / And->Or; 135 test functions selected (file), 1085 test items ran. NOT CONFIRMED: judged by the 135 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -513,7 +513,7 @@
 def _counts(row: Row) -> dict[str, Fraction]:
     """What a row counts, by name: a ratio row its numerator and its denominator, a funnel row the
     users at its step, an additive row its value."""
-    if row.numerator is not None and row.denominator is not None:
+    if row.numerator is not None or row.denominator is not None:
         return {"numerator": row.numerator, "denominator": row.denominator}
     assert row.value is not None  # an additive or a funnel row has its cell
     return {row.step or "value": row.value}
```

Classification: 

#### analyst_iv_diagnose/quality.py:517:26:str:append-X

str / append-X; 1 test functions selected (line), 2 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -514,7 +514,7 @@
     """What a row counts, by name: a ratio row its numerator and its denominator, a funnel row the
     users at its step, an additive row its value."""
     if row.numerator is not None and row.denominator is not None:
-        return {"numerator": row.numerator, "denominator": row.denominator}
+        return {"numeratorX": row.numerator, "denominator": row.denominator}
     assert row.value is not None  # an additive or a funnel row has its cell
     return {row.step or "value": row.value}
 
```

Classification: 

#### analyst_iv_diagnose/quality.py:517:56:str:append-X

str / append-X; 1 test functions selected (line), 2 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -514,7 +514,7 @@
     """What a row counts, by name: a ratio row its numerator and its denominator, a funnel row the
     users at its step, an additive row its value."""
     if row.numerator is not None and row.denominator is not None:
-        return {"numerator": row.numerator, "denominator": row.denominator}
+        return {"numerator": row.numerator, "denominatorX": row.denominator}
     assert row.value is not None  # an additive or a funnel row has its cell
     return {row.step or "value": row.value}
 
```

Classification: 

### _parts_sum_to_total

#### analyst_iv_diagnose/quality.py:537:58:int:0->1

int / 0->1; 4 test functions selected (line), 5 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -534,7 +534,7 @@
             reason = "the retention table has no segment column"
             return _check("parts_sum_to_total", "not_checkable", reason, _RETENTION_COLUMN)
         return (
-            _check("parts_sum_to_total", "failed", broken[0], _RETENTION_SUMS)
+            _check("parts_sum_to_total", "failed", broken[1], _RETENTION_SUMS)
             if broken
             else _check("parts_sum_to_total", "passed")
         )
```

Classification: 

#### analyst_iv_diagnose/quality.py:542:29:str:append-X

str / append-X; 135 test functions selected (file), 1085 test items ran. NOT CONFIRMED: judged by the 135 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -539,7 +539,7 @@
             else _check("parts_sum_to_total", "passed")
         )
     found = _breakdown_parts(data)
-    if found.state != "failed" and broken:
+    if found.state != "failedX" and broken:
         return _check("parts_sum_to_total", "failed", broken[0], _RETENTION_SUMS)
     return found
 
```

Classification: 

#### analyst_iv_diagnose/quality.py:543:61:int:0->1

int / 0->1; 2 test functions selected (line), 11 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -540,7 +540,7 @@
         )
     found = _breakdown_parts(data)
     if found.state != "failed" and broken:
-        return _check("parts_sum_to_total", "failed", broken[0], _RETENTION_SUMS)
+        return _check("parts_sum_to_total", "failed", broken[1], _RETENTION_SUMS)
     return found
 
 
```

Classification: 

### _breakdown_parts

#### analyst_iv_diagnose/quality.py:576:89:int:0->1

int / 0->1; 135 test functions selected (file), 1085 test items ran. NOT CONFIRMED: judged by the 135 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -573,7 +573,7 @@
                 totals.setdefault(key, held)  # a repeated total row is rows_complete's
             else:
                 parts[key] = parts.get(key, Fraction(0)) + held
-    differing = sorted({key[0] for key, held in totals.items() if held != parts.get(key, 0)})
+    differing = sorted({key[0] for key, held in totals.items() if held != parts.get(key, 1)})
     if not differing:
         return _check("parts_sum_to_total", "passed")
     first = differing[0]
```

Classification: 

### _players_tie_out

#### analyst_iv_diagnose/quality.py:646:17:arith:Add->Sub

arith / Add->Sub; 135 test functions selected (file), 1085 test items ran. NOT CONFIRMED: judged by the 135 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -643,7 +643,7 @@
             continue
         if not all(day in players for day in days):
             continue
-        compared += 1
+        compared -= 1
         counted = len(frozenset().union(*(players[day] for day in days)))
         if cell != counted:
             differing.append(
```

Classification: 

### _label_of

#### analyst_iv_diagnose/quality.py:664:33:cond:ifexp-False

cond / ifexp-False; 135 test functions selected (file), 1085 test items ran. NOT CONFIRMED: judged by the 135 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quality.py
+++ b/analyst_iv_diagnose/quality.py
@@ -661,5 +661,5 @@
 
 
 def _label_of(period: date | str) -> str:
-    return period.isoformat() if isinstance(period, date) else period
-
+    return period.isoformat() if False else period
+
```

Classification: 

## analyst_iv_diagnose/quotes.py (7 survivors)

### object_schema

#### analyst_iv_diagnose/quotes.py:27:11:return:return-None

return / return-None; 57 test functions selected (file), 918 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quotes.py
+++ b/analyst_iv_diagnose/quotes.py
@@ -24,12 +24,7 @@
 
 def object_schema(properties: dict[str, dict[str, Any]]) -> dict[str, Any]:
     """A schema for an object with exactly these properties, all of them required."""
-    return {
-        "type": "object",
-        "properties": properties,
-        "required": list(properties),
-        "additionalProperties": False,
-    }
+    return None
 
 
 TEXT_SCHEMA: dict[str, Any] = {"type": "string"}
```

Classification: 

#### analyst_iv_diagnose/quotes.py:28:13:str:append-X

str / append-X; 57 test functions selected (file), 918 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quotes.py
+++ b/analyst_iv_diagnose/quotes.py
@@ -25,7 +25,7 @@
 def object_schema(properties: dict[str, dict[str, Any]]) -> dict[str, Any]:
     """A schema for an object with exactly these properties, all of them required."""
     return {
-        "type": "object",
+        "typeX": "object",
         "properties": properties,
         "required": list(properties),
         "additionalProperties": False,
```

Classification: 

#### analyst_iv_diagnose/quotes.py:29:19:str:append-X

str / append-X; 57 test functions selected (file), 918 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quotes.py
+++ b/analyst_iv_diagnose/quotes.py
@@ -26,7 +26,7 @@
     """A schema for an object with exactly these properties, all of them required."""
     return {
         "type": "object",
-        "properties": properties,
+        "propertiesX": properties,
         "required": list(properties),
         "additionalProperties": False,
     }
```

Classification: 

#### analyst_iv_diagnose/quotes.py:30:17:str:append-X

str / append-X; 57 test functions selected (file), 918 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quotes.py
+++ b/analyst_iv_diagnose/quotes.py
@@ -27,7 +27,7 @@
     return {
         "type": "object",
         "properties": properties,
-        "required": list(properties),
+        "requiredX": list(properties),
         "additionalProperties": False,
     }
 
```

Classification: 

#### analyst_iv_diagnose/quotes.py:31:29:str:append-X

str / append-X; 57 test functions selected (file), 918 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quotes.py
+++ b/analyst_iv_diagnose/quotes.py
@@ -28,7 +28,7 @@
         "type": "object",
         "properties": properties,
         "required": list(properties),
-        "additionalProperties": False,
+        "additionalPropertiesX": False,
     }
 
 
```

Classification: 

#### analyst_iv_diagnose/quotes.py:31:32:bool:False->True

bool / False->True; 57 test functions selected (file), 918 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quotes.py
+++ b/analyst_iv_diagnose/quotes.py
@@ -28,7 +28,7 @@
         "type": "object",
         "properties": properties,
         "required": list(properties),
-        "additionalProperties": False,
+        "additionalProperties": True,
     }
 
 
```

Classification: 

### <module>

#### analyst_iv_diagnose/quotes.py:35:36:str:append-X

str / append-X; 57 test functions selected (file), 918 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/quotes.py
+++ b/analyst_iv_diagnose/quotes.py
@@ -32,7 +32,7 @@
     }
 
 
-TEXT_SCHEMA: dict[str, Any] = {"type": "string"}
+TEXT_SCHEMA: dict[str, Any] = {"typeX": "string"}
 
 _STRAIGHT = str.maketrans(
     {
```

Classification: 

## analyst_iv_diagnose/rank.py (10 survivors)

### Rank

#### analyst_iv_diagnose/rank.py:23:18:bool:True->False

bool / True->False; 149 test functions selected (file), 1091 test items ran. NOT CONFIRMED: judged by the 149 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/rank.py
+++ b/analyst_iv_diagnose/rank.py
@@ -20,7 +20,7 @@
 Kind = Literal["additive", "rate"]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Rank:
     """Where the series' own change stands among its earlier like-for-like changes."""
 
```

Classification: 

#### analyst_iv_diagnose/rank.py:23:32:bool:True->False

bool / True->False; 149 test functions selected (file), 1091 test items ran. NOT CONFIRMED: judged by the 149 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/rank.py
+++ b/analyst_iv_diagnose/rank.py
@@ -20,7 +20,7 @@
 Kind = Literal["additive", "rate"]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Rank:
     """Where the series' own change stands among its earlier like-for-like changes."""
 
```

Classification: 

### OnsetResult

#### analyst_iv_diagnose/rank.py:37:18:bool:True->False

bool / True->False; 149 test functions selected (file), 1091 test items ran. NOT CONFIRMED: judged by the 149 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/rank.py
+++ b/analyst_iv_diagnose/rank.py
@@ -34,7 +34,7 @@
     position: Position
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class OnsetResult:
     """The first day of a sustained move, searched over a pair of windows."""
 
```

Classification: 

#### analyst_iv_diagnose/rank.py:37:32:bool:True->False

bool / True->False; 149 test functions selected (file), 1091 test items ran. NOT CONFIRMED: judged by the 149 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/rank.py
+++ b/analyst_iv_diagnose/rank.py
@@ -34,7 +34,7 @@
     position: Position
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class OnsetResult:
     """The first day of a sustained move, searched over a pair of windows."""
 
```

Classification: 

### Looks

#### analyst_iv_diagnose/rank.py:46:18:bool:True->False

bool / True->False; 149 test functions selected (file), 1091 test items ran. NOT CONFIRMED: judged by the 149 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/rank.py
+++ b/analyst_iv_diagnose/rank.py
@@ -43,7 +43,7 @@
     days_checked: int  # 14 for a pair of 7-day windows; 0 when the days needed are not all there
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Looks:
     """How many comparisons the run made, for the chance count."""
 
```

Classification: 

#### analyst_iv_diagnose/rank.py:46:32:bool:True->False

bool / True->False; 149 test functions selected (file), 1091 test items ran. NOT CONFIRMED: judged by the 149 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/rank.py
+++ b/analyst_iv_diagnose/rank.py
@@ -43,7 +43,7 @@
     days_checked: int  # 14 for a pair of 7-day windows; 0 when the days needed are not all there
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Looks:
     """How many comparisons the run made, for the chance count."""
 
```

Classification: 

### SeriesRange

#### analyst_iv_diagnose/rank.py:57:18:bool:True->False

bool / True->False; 149 test functions selected (file), 1091 test items ran. NOT CONFIRMED: judged by the 149 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/rank.py
+++ b/analyst_iv_diagnose/rank.py
@@ -54,7 +54,7 @@
     m_contrasts: int
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class SeriesRange:
     """One entry set of the `range` family."""
 
```

Classification: 

#### analyst_iv_diagnose/rank.py:57:32:bool:True->False

bool / True->False; 149 test functions selected (file), 1091 test items ran. NOT CONFIRMED: judged by the 149 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/rank.py
+++ b/analyst_iv_diagnose/rank.py
@@ -54,7 +54,7 @@
     m_contrasts: int
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class SeriesRange:
     """One entry set of the `range` family."""
 
```

Classification: 

### _beyond_from

#### analyst_iv_diagnose/rank.py:125:19:return:return-None

return / return-None; 149 test functions selected (file), 1091 test items ran. NOT CONFIRMED: judged by the 149 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/rank.py
+++ b/analyst_iv_diagnose/rank.py
@@ -122,7 +122,7 @@
         else:
             beyond = daily[day] > max(baseline)
         if not beyond:
-            return False
+            return None
     return True
 
 
```

Classification: 

### series_range

#### analyst_iv_diagnose/rank.py:224:54:cmp:Lt->LtE

cmp / Lt->LtE; 149 test functions selected (file), 1091 test items ran. NOT CONFIRMED: judged by the 149 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/rank.py
+++ b/analyst_iv_diagnose/rank.py
@@ -221,7 +221,7 @@
     rank = rank_changes(changes[0], tuple(changes[1:]))
     onset = None
     if with_onset and win == "W1":
-        direction: Direction = "fall" if rank.current < 0 else "rise"
+        direction: Direction = "fall" if rank.current <= 0 else "rise"
         onset = find_onset(daily, windows, direction=direction)
     return SeriesRange(metric=metric, win=win, seg=seg, age=age, rank=rank, onset=onset)
 
```

Classification: 

## analyst_iv_diagnose/readers/breakdown.py (5 survivors)

### Row

#### analyst_iv_diagnose/readers/breakdown.py:32:18:bool:True->False

bool / True->False; 176 test functions selected (file), 1176 test items ran. NOT CONFIRMED: judged by the 176 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/breakdown.py
+++ b/analyst_iv_diagnose/readers/breakdown.py
@@ -29,7 +29,7 @@
 }
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Row:
     """One row of the file."""
 
```

Classification: 

#### analyst_iv_diagnose/readers/breakdown.py:32:32:bool:True->False

bool / True->False; 176 test functions selected (file), 1176 test items ran. NOT CONFIRMED: judged by the 176 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/breakdown.py
+++ b/analyst_iv_diagnose/readers/breakdown.py
@@ -29,7 +29,7 @@
 }
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Row:
     """One row of the file."""
 
```

Classification: 

### Breakdown

#### analyst_iv_diagnose/readers/breakdown.py:45:18:bool:True->False

bool / True->False; 176 test functions selected (file), 1176 test items ran. NOT CONFIRMED: judged by the 176 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/breakdown.py
+++ b/analyst_iv_diagnose/readers/breakdown.py
@@ -42,7 +42,7 @@
     line: int  # file line, for messages
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Breakdown:
     """The breakdown as read: duplicates and holes are not removed."""
 
```

Classification: 

#### analyst_iv_diagnose/readers/breakdown.py:45:32:bool:True->False

bool / True->False; 176 test functions selected (file), 1176 test items ran. NOT CONFIRMED: judged by the 176 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/breakdown.py
+++ b/analyst_iv_diagnose/readers/breakdown.py
@@ -42,7 +42,7 @@
     line: int  # file line, for messages
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Breakdown:
     """The breakdown as read: duplicates and holes are not removed."""
 
```

Classification: 

### read_breakdown

#### analyst_iv_diagnose/readers/breakdown.py:76:49:bool:True->False

bool / True->False; 176 test functions selected (file), 1176 test items ran. NOT CONFIRMED: judged by the 176 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/breakdown.py
+++ b/analyst_iv_diagnose/readers/breakdown.py
@@ -73,7 +73,7 @@
     found = 0
     grain: Literal["day", "week"] | None = None
     for line, cells in enumerate(table.rows, start=2):
-        record = dict(zip(columns, cells, strict=True))
+        record = dict(zip(columns, cells, strict=False))
         failures: list[tuple[str, str]] = []  # the column and what is wrong with its cell
         period: date | str | None = None
         numbers: dict[str, Fraction] = {}
```

Classification: 

## analyst_iv_diagnose/readers/changelog.py (6 survivors)

### Scope

#### analyst_iv_diagnose/readers/changelog.py:24:18:bool:True->False

bool / True->False; 147 test functions selected (file), 1583 test items ran. NOT CONFIRMED: judged by the 147 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/changelog.py
+++ b/analyst_iv_diagnose/readers/changelog.py
@@ -21,7 +21,7 @@
 _HOLDS_BAR = "holds ' | ', which separates the parts of an event"
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Scope:
     """The part of the product an event touches."""
 
```

Classification: 

#### analyst_iv_diagnose/readers/changelog.py:24:32:bool:True->False

bool / True->False; 147 test functions selected (file), 1583 test items ran. NOT CONFIRMED: judged by the 147 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/changelog.py
+++ b/analyst_iv_diagnose/readers/changelog.py
@@ -21,7 +21,7 @@
 _HOLDS_BAR = "holds ' | ', which separates the parts of an event"
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Scope:
     """The part of the product an event touches."""
 
```

Classification: 

### Event

#### analyst_iv_diagnose/readers/changelog.py:40:18:bool:True->False

bool / True->False; 147 test functions selected (file), 1583 test items ran. NOT CONFIRMED: judged by the 147 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/changelog.py
+++ b/analyst_iv_diagnose/readers/changelog.py
@@ -37,7 +37,7 @@
         return all(mine.get(name, value) == value for name, value in other.pairs)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Event:
     """One row of the change log."""
 
```

Classification: 

#### analyst_iv_diagnose/readers/changelog.py:40:32:bool:True->False

bool / True->False; 147 test functions selected (file), 1583 test items ran. NOT CONFIRMED: judged by the 147 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/changelog.py
+++ b/analyst_iv_diagnose/readers/changelog.py
@@ -37,7 +37,7 @@
         return all(mine.get(name, value) == value for name, value in other.pairs)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Event:
     """One row of the change log."""
 
```

Classification: 

### read_changelog

#### analyst_iv_diagnose/readers/changelog.py:81:49:bool:True->False

bool / True->False; 147 test functions selected (file), 1583 test items ran. NOT CONFIRMED: judged by the 147 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/changelog.py
+++ b/analyst_iv_diagnose/readers/changelog.py
@@ -78,7 +78,7 @@
     problems: list[str] = []
     found = 0
     for line, cells in enumerate(table.rows, start=2):
-        record = dict(zip(columns, cells, strict=True))
+        record = dict(zip(columns, cells, strict=False))
         failures: list[tuple[str, str]] = []  # the column and what is wrong with its cell
         start = _day(record["start"], "start", failures)
         end_text = record.get("end", "")
```

Classification: 

#### analyst_iv_diagnose/readers/changelog.py:108:37:boolop:And->Or

boolop / And->Or; 147 test functions selected (file), 1583 test items ran. NOT CONFIRMED: judged by the 147 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/changelog.py
+++ b/analyst_iv_diagnose/readers/changelog.py
@@ -105,7 +105,7 @@
                 shown = record[column] or "(empty)"
                 problems.append(f"{file}: row {line}, column {column}: {shown} {reason}")
         if not failures:
-            assert start is not None and kind is not None and pairs is not None
+            assert start is not None or kind is not None or pairs is not None
             events.append(
                 Event(
                     id=f"ev{len(events) + 1}",
```

Classification: 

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

## analyst_iv_diagnose/readers/players.py (1 survivors)

### read_players.day

#### analyst_iv_diagnose/readers/players.py:35:11:cond:if-True

cond / if-True; 36 test functions selected (file), 850 test items ran. NOT CONFIRMED: judged by the 36 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/players.py
+++ b/analyst_iv_diagnose/readers/players.py
@@ -32,7 +32,7 @@
     days: dict[str, date | None] = {}  # the file repeats a few dates over and over: parse each once
 
     def day(text: str) -> date | None:
-        if text not in days:
+        if True:
             try:
                 days[text] = parse_day(text)
             except PeriodError:
```

Classification: 

## analyst_iv_diagnose/readers/retention.py (7 survivors)

### Cell

#### analyst_iv_diagnose/readers/retention.py:33:18:bool:True->False

bool / True->False; 117 test functions selected (file), 591 test items ran. NOT CONFIRMED: judged by the 117 selected test functions only (see the note at the top).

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

#### analyst_iv_diagnose/readers/retention.py:33:32:bool:True->False

bool / True->False; 117 test functions selected (file), 591 test items ran. NOT CONFIRMED: judged by the 117 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/retention.py
+++ b/analyst_iv_diagnose/readers/retention.py
@@ -30,7 +30,7 @@
 _KINDS: Final = {"day": "a day cohort", "week": "a 7-day cohort"}
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Cell:
     """One row of the file: a cohort, an age and one segment."""
 
```

Classification: 

### RetentionTable

#### analyst_iv_diagnose/readers/retention.py:48:18:bool:True->False

bool / True->False; 117 test functions selected (file), 591 test items ran. NOT CONFIRMED: judged by the 117 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/retention.py
+++ b/analyst_iv_diagnose/readers/retention.py
@@ -45,7 +45,7 @@
     line: int  # file line, for messages
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class RetentionTable:
     """The cells as read: holes and duplicates are kept for the checks."""
 
```

Classification: 

#### analyst_iv_diagnose/readers/retention.py:48:32:bool:True->False

bool / True->False; 117 test functions selected (file), 591 test items ran. NOT CONFIRMED: judged by the 117 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/retention.py
+++ b/analyst_iv_diagnose/readers/retention.py
@@ -45,7 +45,7 @@
     line: int  # file line, for messages
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class RetentionTable:
     """The cells as read: holes and duplicates are kept for the checks."""
 
```

Classification: 

### read_retention

#### analyst_iv_diagnose/readers/retention.py:77:50:bool:True->False

bool / True->False; 79 test functions selected (line), 466 test items ran. NOT CONFIRMED: judged by the 79 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/retention.py
+++ b/analyst_iv_diagnose/readers/retention.py
@@ -74,7 +74,7 @@
     found = 0
     grain: Literal["day", "week"] | None = None
     for line, values in enumerate(table.rows, start=2):
-        record = dict(zip(columns, values, strict=True))
+        record = dict(zip(columns, values, strict=False))
         cell, failures, kind = _read_row(file, line, record, segment_columns, grain)
         grain = grain or kind
         found += len(failures)
```

Classification: 

#### analyst_iv_diagnose/readers/retention.py:82:11:cond:if-True

cond / if-True; 79 test functions selected (line), 466 test items ran. NOT CONFIRMED: judged by the 79 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/retention.py
+++ b/analyst_iv_diagnose/readers/retention.py
@@ -79,7 +79,7 @@
         grain = grain or kind
         found += len(failures)
         problems.extend(failures[: _MAX_PROBLEMS - len(problems)])
-        if cell is not None:
+        if True:
             cells.append(cell)
     if found:
         first = problems[0]
```

Classification: 

### _read_row

#### analyst_iv_diagnose/readers/retention.py:172:51:int:0->1

int / 0->1; 79 test functions selected (line), 466 test items ran. NOT CONFIRMED: judged by the 79 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/retention.py
+++ b/analyst_iv_diagnose/readers/retention.py
@@ -169,7 +169,7 @@
     if record["age_unit"] not in ("day", "week"):
         fail("age_unit", "is not day or week")
     size = counts.get("cohort_size")
-    if size is not None and counts.get("retained", 0) > size:
+    if size is not None and counts.get("retained", 1) > size:
         fail("retained", f"is more than its cohort_size ({size})")
     named = [name for name in segment_columns if record[name] != "all"]
     if len(named) > 1:
```

Classification: 

## analyst_iv_diagnose/readers/table.py (5 survivors)

### Table

#### analyst_iv_diagnose/readers/table.py:38:18:bool:True->False

bool / True->False; 256 test functions selected (file), 1659 test items ran. NOT CONFIRMED: judged by the 256 selected test functions only (see the note at the top).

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

#### analyst_iv_diagnose/readers/table.py:38:32:bool:True->False

bool / True->False; 256 test functions selected (file), 1659 test items ran. NOT CONFIRMED: judged by the 256 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/table.py
+++ b/analyst_iv_diagnose/readers/table.py
@@ -35,7 +35,7 @@
 _DELIMITERS = ((";", "semicolon"), ("\t", "tab"), ("|", "pipe"))
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Table:
     """Every row of a CSV file, cleaned, in file order but for the blank ones (so row i is
     spreadsheet row i + 2 unless a blank row comes before it)."""
```

Classification: 

### _filled_rows

#### analyst_iv_diagnose/readers/table.py:67:13:int:0->1

int / 0->1; 256 test functions selected (file), 1659 test items ran. NOT CONFIRMED: judged by the 256 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/table.py
+++ b/analyst_iv_diagnose/readers/table.py
@@ -64,7 +64,7 @@
     break count as one row each. The first is the header.
     """
     rows: _Rows = []
-    number = 0
+    number = 1
     # strict: an unterminated quote is an error, not a cell that swallows the rest of the file.
     reader = csv.reader(io.StringIO(text, newline=""), strict=True)
     try:
```

Classification: 

### _check_header

#### analyst_iv_diagnose/readers/table.py:83:7:cond:if-True

cond / if-True; 256 test functions selected (file), 1659 test items ran. NOT CONFIRMED: judged by the 256 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/table.py
+++ b/analyst_iv_diagnose/readers/table.py
@@ -80,7 +80,7 @@
 
 
 def _check_header(name: str, header: list[str]) -> None:
-    if len(header) == 1:
+    if True:
         for char, word in _DELIMITERS:
             if char in header[0]:
                 raise InputError(
```

Classification: 

### _column_letters

#### analyst_iv_diagnose/readers/table.py:120:40:int:26->27

int / 26->27; 1 test functions selected (line), 13 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/table.py
+++ b/analyst_iv_diagnose/readers/table.py
@@ -117,7 +117,7 @@
     letters = ""
     index += 1
     while index:
-        index, rest = divmod(index - 1, 26)
+        index, rest = divmod(index - 1, 27)
         letters = chr(65 + rest) + letters
     return letters
 
```

Classification: 

## analyst_iv_diagnose/readers/text.py (1 survivors)

### clean_text

#### analyst_iv_diagnose/readers/text.py:56:43:str:append-X

str / append-X; 261 test functions selected (file), 1490 test items ran. NOT CONFIRMED: judged by the 261 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/readers/text.py
+++ b/analyst_iv_diagnose/readers/text.py
@@ -53,7 +53,7 @@
     that is written with a visible glyph is changed (no normalisation: the source's digits stay).
     """
     spaced = text.translate(_NO_BREAK_SPACES)
-    kept = (c for c in spaced if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Cf"))
+    kept = (c for c in spaced if c in "\n\tX" or unicodedata.category(c) not in ("Cc", "Cf"))
     return "".join(kept).strip()
 
 
```

Classification: 

## analyst_iv_diagnose/repair.py (8 survivors)

### AnswerError.__init__

#### analyst_iv_diagnose/repair.py:34:8:call:pass

call / pass; 11 test functions selected (line), 43 test items ran. NOT CONFIRMED: judged by the 11 selected test functions only (see the note at the top).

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

#### analyst_iv_diagnose/repair.py:38:18:bool:True->False

bool / True->False; 33 test functions selected (file), 73 test items ran. NOT CONFIRMED: judged by the 33 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/repair.py
+++ b/analyst_iv_diagnose/repair.py
@@ -35,7 +35,7 @@
         self.violations: tuple[str, ...] = tuple(violations)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class Attempt:
     """One model call: the raw answer, the problems found in it, what was sent back."""
 
```

Classification: 

#### analyst_iv_diagnose/repair.py:38:32:bool:True->False

bool / True->False; 33 test functions selected (file), 73 test items ran. NOT CONFIRMED: judged by the 33 selected test functions only (see the note at the top).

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

### AttemptLog

#### analyst_iv_diagnose/repair.py:48:18:bool:True->False

bool / True->False; 33 test functions selected (file), 73 test items ran. NOT CONFIRMED: judged by the 33 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/repair.py
+++ b/analyst_iv_diagnose/repair.py
@@ -45,7 +45,7 @@
     feedback_sent: tuple[str, ...]  # the lines sent with this attempt (empty for attempt 1)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class AttemptLog:
     """All attempts of one stage: "mapping" (the premise) or "draft"."""
 
```

Classification: 

#### analyst_iv_diagnose/repair.py:48:32:bool:True->False

bool / True->False; 33 test functions selected (file), 73 test items ran. NOT CONFIRMED: judged by the 33 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/repair.py
+++ b/analyst_iv_diagnose/repair.py
@@ -45,7 +45,7 @@
     feedback_sent: tuple[str, ...]  # the lines sent with this attempt (empty for attempt 1)
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class AttemptLog:
     """All attempts of one stage: "mapping" (the premise) or "draft"."""
 
```

Classification: 

### RepairResult

#### analyst_iv_diagnose/repair.py:56:18:bool:True->False

bool / True->False; 33 test functions selected (file), 73 test items ran. NOT CONFIRMED: judged by the 33 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/repair.py
+++ b/analyst_iv_diagnose/repair.py
@@ -53,7 +53,7 @@
     attempts: tuple[Attempt, ...]
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class RepairResult[T]:
     """The final parsed answer and the problems still present in it."""
 
```

Classification: 

#### analyst_iv_diagnose/repair.py:56:32:bool:True->False

bool / True->False; 33 test functions selected (file), 73 test items ran. NOT CONFIRMED: judged by the 33 selected test functions only (see the note at the top).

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

### _feedback_lines

#### analyst_iv_diagnose/repair.py:140:18:cmp:Gt->GtE

cmp / Gt->GtE; 33 test functions selected (file), 73 test items ran. NOT CONFIRMED: judged by the 33 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/repair.py
+++ b/analyst_iv_diagnose/repair.py
@@ -137,7 +137,7 @@
 def _feedback_lines(problems: Sequence[Problem]) -> tuple[str, ...]:
     """One line for each problem the model can fix, cut to MAX_FEEDBACK_LINES and saying so."""
     lines = [problem.line() for problem in problems if problem.repairable]
-    if len(lines) > MAX_FEEDBACK_LINES:
+    if len(lines) >= MAX_FEEDBACK_LINES:
         more = len(lines) - MAX_FEEDBACK_LINES
         lines[MAX_FEEDBACK_LINES:] = [
             f"... and {more} more problems of the same kinds; fix the pattern, not just these"
```

Classification: 

## analyst_iv_diagnose/report.py (17 survivors)

### Diagnosis

#### analyst_iv_diagnose/report.py:107:32:bool:True->False

bool / True->False; 82 test functions selected (file), 188 test items ran. NOT CONFIRMED: judged by the 82 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -104,7 +104,7 @@
 }
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class Diagnosis:
     """Everything one run produced and the report prints."""
 
```

Classification: 

### render_markdown

#### analyst_iv_diagnose/report.py:146:22:cond:ifexp-False

cond / ifexp-False; 82 test functions selected (file), 188 test items ran. NOT CONFIRMED: judged by the 82 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -143,7 +143,7 @@
         (
             "Premise",
             _blocks(
-                [] if diagnosis.gates is None else named_cause_row(ledger, diagnosis.gates),
+                [] if False else named_cause_row(ledger, diagnosis.gates),
                 _sentences(diagnosis, "premise"),
             ),
         ),
```

Classification: 

#### analyst_iv_diagnose/report.py:153:42:cond:ifexp-True

cond / ifexp-True; 82 test functions selected (file), 188 test items ran. NOT CONFIRMED: judged by the 82 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -150,7 +150,7 @@
         (
             "What moved",
             _blocks(
-                movement_table(ledger) if _holds(ledger, "movement") else [],
+                movement_table(ledger) if True else [],
                 _sentences(diagnosis, "what_moved"),
             ),
         ),
```

Classification: 

### _fell

#### analyst_iv_diagnose/report.py:236:43:boolop:And->Or

boolop / And->Or; 1 test functions selected (line), 1 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -233,7 +233,7 @@
             continue
         keys = parse(entry.location).keys
         if keys["seg"] == "all" and keys["stat"] == "change_pct":
-            return entry.value is not None and entry.value < 0
+            return entry.value is not None or entry.value < 0
     return False
 
 
```

Classification: 

#### analyst_iv_diagnose/report.py:236:61:int:0->1

int / 0->1; 1 test functions selected (line), 1 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -233,7 +233,7 @@
             continue
         keys = parse(entry.location).keys
         if keys["seg"] == "all" and keys["stat"] == "change_pct":
-            return entry.value is not None and entry.value < 0
+            return entry.value is not None and entry.value < 1
     return False
 
 
```

Classification: 

### _sentence

#### analyst_iv_diagnose/report.py:255:7:cond:if-True

cond / if-True; 20 test functions selected (line), 46 test items ran. NOT CONFIRMED: judged by the 20 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -252,7 +252,7 @@
     gates = diagnosis.gates
     if sentence.section == "reasons" and gates is not None:
         lines.append(fit_line(diagnosis.ledger, gates, sentence))
-    if sentence.section == "recommendations":
+    if True:
         if sentence.action == "product_action":
             lines.append(f"  {free_text_notice()}")
         if gates is not None and sentence.action in ("run_check", "product_action"):
```

Classification: 

#### analyst_iv_diagnose/report.py:258:11:cond:if-True

cond / if-True; 14 test functions selected (line), 21 test items ran. NOT CONFIRMED: judged by the 14 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -255,7 +255,7 @@
     if sentence.section == "recommendations":
         if sentence.action == "product_action":
             lines.append(f"  {free_text_notice()}")
-        if gates is not None and sentence.action in ("run_check", "product_action"):
+        if True:
             held = next((gate for gate in gates.events if gate.ev == sentence.event), None)
             if held is not None:
                 if held.open and sentence.action == "run_check" and sentence.expect:
```

Classification: 

#### analyst_iv_diagnose/report.py:258:29:boolop:And->Or

boolop / And->Or; 14 test functions selected (line), 21 test items ran. NOT CONFIRMED: judged by the 14 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -255,7 +255,7 @@
     if sentence.section == "recommendations":
         if sentence.action == "product_action":
             lines.append(f"  {free_text_notice()}")
-        if gates is not None and sentence.action in ("run_check", "product_action"):
+        if gates is not None or sentence.action in ("run_check", "product_action"):
             held = next((gate for gate in gates.events if gate.ev == sentence.event), None)
             if held is not None:
                 if held.open and sentence.action == "run_check" and sentence.expect:
```

Classification: 

#### analyst_iv_diagnose/report.py:264:55:boolop:Or->And

boolop / Or->And; 1 test functions selected (line), 1 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -261,7 +261,7 @@
                 if held.open and sentence.action == "run_check" and sentence.expect:
                     lines += [
                         support_line(sentence, fall=_fell(diagnosis)),
-                        data_needs_line(sentence.check or ""),
+                        data_needs_line(sentence.check and ""),
                     ]
                 lines += ["", *gate_line(gates, held.ev, final=True)]
     return lines
```

Classification: 

### _sentences

#### analyst_iv_diagnose/report.py:274:15:return:return-None

return / return-None; 82 test functions selected (file), 188 test items ran. NOT CONFIRMED: judged by the 82 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -271,7 +271,7 @@
     """The kept sentences of one section, in the order of the answer. Recommendations come in the
     order of their actions (D16), and in the order of the answer within one action."""
     if diagnosis.kept is None:
-        return []
+        return None
     found = diagnosis.kept.in_section(section)
     if section == "recommendations":
         found = tuple(sorted(found, key=lambda sentence: ACTIONS.index(sentence.action)))
```

Classification: 

### _mapping

#### analyst_iv_diagnose/report.py:324:15:return:return-None

return / return-None; 3 test functions selected (line), 31 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -321,7 +321,7 @@
     """What is known of the header, then what the run did not use of it and the premise."""
     header, computed, gates = diagnosis.header, diagnosis.computed, diagnosis.gates
     if header is None:
-        return []
+        return None
     lines = mapping_block(header, diagnosis.closed, header_source=header.source)
     if computed is not None:  # only a run that read its files can say that a key was not read
         if header.retention is not None and not computed.retention:
```

Classification: 

### _mapping_json

#### analyst_iv_diagnose/report.py:379:53:elem:delete-1

elem / delete-1; 27 test functions selected (line), 81 test items ran. NOT CONFIRMED: judged by the 27 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -376,7 +376,7 @@
 
 def _mapping_json(diagnosis: Diagnosis) -> dict[str, Any]:
     header, gates = diagnosis.header, diagnosis.gates
-    known: dict[str, Any] = dict.fromkeys(("header", "source", "windows", "basis"))
+    known: dict[str, Any] = dict.fromkeys(("header", "windows", "basis"))
     if header is not None:
         before = window_before(header.base)
         known = {
```

Classification: 

#### analyst_iv_diagnose/report.py:379:63:elem:delete-2

elem / delete-2; 27 test functions selected (line), 81 test items ran. NOT CONFIRMED: judged by the 27 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -376,7 +376,7 @@
 
 def _mapping_json(diagnosis: Diagnosis) -> dict[str, Any]:
     header, gates = diagnosis.header, diagnosis.gates
-    known: dict[str, Any] = dict.fromkeys(("header", "source", "windows", "basis"))
+    known: dict[str, Any] = dict.fromkeys(("header", "source", "basis"))
     if header is not None:
         before = window_before(header.base)
         known = {
```

Classification: 

#### analyst_iv_diagnose/report.py:379:72:elem:delete-3

elem / delete-3; 27 test functions selected (line), 81 test items ran. NOT CONFIRMED: judged by the 27 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -376,7 +376,7 @@
 
 def _mapping_json(diagnosis: Diagnosis) -> dict[str, Any]:
     header, gates = diagnosis.header, diagnosis.gates
-    known: dict[str, Any] = dict.fromkeys(("header", "source", "windows", "basis"))
+    known: dict[str, Any] = dict.fromkeys(("header", "source", "windows"))
     if header is not None:
         before = window_before(header.base)
         known = {
```

Classification: 

### _write_part

#### analyst_iv_diagnose/report.py:527:69:int:438->439

int / 438->439; 16 test functions selected (line), 37 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -524,7 +524,7 @@
     itself and not what it points to, and the file is created exclusively, which refuses a link
     that is planted after the removal."""
     part.unlink(missing_ok=True)
-    descriptor = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
+    descriptor = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 439)
     with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
         handle.write(text)
 
```

Classification: 

### write_outputs

#### analyst_iv_diagnose/report.py:557:51:bool:True->False

bool / True->False; 16 test functions selected (line), 37 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -554,7 +554,7 @@
     folder.mkdir(parents=True, exist_ok=True)
     parts = [folder / f".{name}.part" for name in OUTPUT_NAMES]
     try:
-        for part, text in zip(parts, texts, strict=True):
+        for part, text in zip(parts, texts, strict=False):
             _write_part(part, text)
         for part, name in zip(parts, OUTPUT_NAMES, strict=True):
             os.replace(part, folder / name)
```

Classification: 

#### analyst_iv_diagnose/report.py:559:58:bool:True->False

bool / True->False; 16 test functions selected (line), 37 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/report.py
+++ b/analyst_iv_diagnose/report.py
@@ -556,7 +556,7 @@
     try:
         for part, text in zip(parts, texts, strict=True):
             _write_part(part, text)
-        for part, name in zip(parts, OUTPUT_NAMES, strict=True):
+        for part, name in zip(parts, OUTPUT_NAMES, strict=False):
             os.replace(part, folder / name)
     finally:
         for part in parts:
```

Classification: 

## analyst_iv_diagnose/tables.py (29 survivors)

### _escape

#### analyst_iv_diagnose/tables.py:181:36:cmp:LtE->Lt

cmp / LtE->Lt; 9 test functions selected (line), 104 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -178,7 +178,7 @@
     """A character that is written by its number: \\uXXXX, and \\UXXXXXXXX above U+FFFF, where
     four digits after \\u would read as another character and a digit."""
     code = ord(char)
-    return f"\\u{code:04x}" if code <= 0xFFFF else f"\\U{code:08x}"
+    return f"\\u{code:04x}" if code < 0xFFFF else f"\\U{code:08x}"
 
 
 def _controls(text: str) -> str:
```

Classification: 

#### analyst_iv_diagnose/tables.py:181:39:int:65535->65536

int / 65535->65536; 9 test functions selected (line), 104 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -178,7 +178,7 @@
     """A character that is written by its number: \\uXXXX, and \\UXXXXXXXX above U+FFFF, where
     four digits after \\u would read as another character and a digit."""
     code = ord(char)
-    return f"\\u{code:04x}" if code <= 0xFFFF else f"\\U{code:08x}"
+    return f"\\u{code:04x}" if code <= 65536 else f"\\U{code:08x}"
 
 
 def _controls(text: str) -> str:
```

Classification: 

### _check_text

#### analyst_iv_diagnose/tables.py:369:7:cond:if-False

cond / if-False; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -366,7 +366,7 @@
 def _check_text(text: str) -> tuple[str, str, str]:
     """The state, the reason and the input of a `check` entry: `passed`, or `<state>: <reason>;
     checkable with: <input>`."""
-    if text == "passed":
+    if False:
         return text, "", ""
     state, _, rest = text.partition(": ")
     reason, _, needs = rest.rpartition("; checkable with: ")
```

Classification: 

#### analyst_iv_diagnose/tables.py:369:22:str:append-X

str / append-X; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -366,7 +366,7 @@
 def _check_text(text: str) -> tuple[str, str, str]:
     """The state, the reason and the input of a `check` entry: `passed`, or `<state>: <reason>;
     checkable with: <input>`."""
-    if text == "passed":
+    if text == "passedX":
         return text, "", ""
     state, _, rest = text.partition(": ")
     reason, _, needs = rest.rpartition("; checkable with: ")
```

Classification: 

### _by_kind

#### analyst_iv_diagnose/tables.py:418:22:elem:delete-0

elem / delete-0; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -415,7 +415,7 @@
     lines: list[str] = []
     for block in blocks:
         if block:
-            lines += ["", *block] if lines else block
+            lines += [*block] if lines else block
     return lines
 
 
```

Classification: 

### range_table

#### analyst_iv_diagnose/tables.py:476:36:cond:ifexp-False

cond / ifexp-False; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -473,7 +473,7 @@
             if (metric in rates) != rate:
                 continue
             held = _held_by(found, "range", win)
-            where = {"age": age} if age is not None else {}
+            where = {"age": age} if False else {}
             cells = [
                 _show(
                     found.get(make("range", metric=metric, win=win, seg=seg, stat=stat, **where)),
```

Classification: 

### split_tables

#### analyst_iv_diagnose/tables.py:523:39:cond:ifexp-False

cond / ifexp-False; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -520,7 +520,7 @@
         splits.setdefault(where, {}).setdefault(keys["seg"], {})[keys["stat"]] = entry
     held = _held_by(found, "split", "W1")
     typed = {split.dim: split for split in computed.additive} if computed else {}
-    metric = computed.header.metric if computed else ""
+    metric = computed.header.metric if False else ""
     lines: list[str] = []
     for (name, age, dim), segs in splits.items():
         if lines:
```

Classification: 

#### analyst_iv_diagnose/tables.py:533:69:cond:ifexp-True

cond / ifexp-True; 28 test functions selected (line), 66 test items ran. NOT CONFIRMED: judged by the 28 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -530,7 +530,7 @@
         if dim == _TOTAL:
             lines.append(f"no segments: {_effects(segs['all'], _OVERALL, held)}")
         elif "rate_effect_pp" in segs.get("all", {}):  # a ratio's split: its whole is its effects
-            lines += _ratio_block(dim, segs, computed, held, None if age is None else int(age))
+            lines += _ratio_block(dim, segs, computed, held, None if True else int(age))
         else:
             lines += _split_block(dim, segs, typed.get(dim), held, metric)
     return lines
```

Classification: 

### _ratio_block

#### analyst_iv_diagnose/tables.py:570:11:cond:if-True

cond / if-True; 28 test functions selected (line), 66 test items ran. NOT CONFIRMED: judged by the 28 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -567,7 +567,7 @@
             for seg, cells in segs.items()
             if seg != "all"
         }
-        if beyond:
+        if True:
             shown.pop(f"{dim}=(other)", None)
         for seg, cells in beyond.items():
             shown[seg] = [
```

Classification: 

### _split_block

#### analyst_iv_diagnose/tables.py:601:46:cond:ifexp-True

cond / ifexp-True; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -598,7 +598,7 @@
     floor = {None: "", True: "gross floor", False: "share floor"}[gross]
     shown = {
         seg: {
-            stat: _show(entry, held, floor if stat == "share_of_change" else "")
+            stat: _show(entry, held, floor if True else "")
             for stat, entry in cells.items()
         }
         for seg, cells in segs.items()
```

Classification: 

#### analyst_iv_diagnose/tables.py:608:47:cond:comp-True

cond / comp-True; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -605,7 +605,7 @@
         if seg != "all"
     }
     if typed is not None:
-        beyond = [row for row in typed.rows if row.seg not in segs]
+        beyond = [row for row in typed.rows if True]
         if beyond:
             shown.pop("(other)" if crossed else f"{dim}=(other)", None)
         for row in beyond:
```

Classification: 

#### analyst_iv_diagnose/tables.py:609:11:cond:if-True

cond / if-True; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -606,7 +606,7 @@
     }
     if typed is not None:
         beyond = [row for row in typed.rows if row.seg not in segs]
-        if beyond:
+        if True:
             shown.pop("(other)" if crossed else f"{dim}=(other)", None)
         for row in beyond:
             shown[row.seg] = _typed_cells(metric, typed, row, held, floor)
```

Classification: 

#### analyst_iv_diagnose/tables.py:615:32:cond:ifexp-False

cond / ifexp-False; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -612,7 +612,7 @@
             shown[row.seg] = _typed_cells(metric, typed, row, held, floor)
     rows = [
         [
-            escape_prose(seg if crossed else seg.removeprefix(f"{dim}=")),
+            escape_prose(seg if False else seg.removeprefix(f"{dim}=")),
             *(cells.get(stat, "n/a") for stat in stats),
         ]
         for seg, cells in shown.items()
```

Classification: 

### _typed_cells

#### analyst_iv_diagnose/tables.py:642:50:cond:ifexp-True

cond / ifexp-True; 2 test functions selected (line), 2 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -639,7 +639,7 @@
         if held:
             cells[stat] = _withheld(held)
         elif value is None:
-            cells[stat] = _withheld("", floor) if stat == "share_of_change" else "n/a"
+            cells[stat] = _withheld("", floor) if True else "n/a"
         else:
             location = make("split", metric=metric, win="W1", dim=split.dim, seg=row.seg, stat=stat)
             cells[stat] = number_fact(location, stat_class("split", stat), value).text
```

Classification: 

### _interval

#### analyst_iv_diagnose/tables.py:710:19:boolop:Or->And

boolop / Or->And; 25 test functions selected (line), 62 test items ran. NOT CONFIRMED: judged by the 25 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -707,7 +707,7 @@
 def _interval(low: Entry | None, high: Entry | None, held: str) -> str:
     """`<low> to <high>` from two entries; `n/a` when the ledger holds either no entry, and
     `withheld` and why when an entry has no text."""
-    if low is None or high is None:
+    if low is None and high is None:
         return "n/a"
     return _withheld(held) if low.withheld or high.withheld else f"{low.text} to {high.text}"
 
```

Classification: 

#### analyst_iv_diagnose/tables.py:712:43:boolop:Or->And

boolop / Or->And; 24 test functions selected (line), 61 test items ran. NOT CONFIRMED: judged by the 24 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -709,7 +709,7 @@
     `withheld` and why when an entry has no text."""
     if low is None or high is None:
         return "n/a"
-    return _withheld(held) if low.withheld or high.withheld else f"{low.text} to {high.text}"
+    return _withheld(held) if low.withheld and high.withheld else f"{low.text} to {high.text}"
 
 
 def retention_tables(ledger: Ledger, computed: Computed | None) -> list[str]:
```

Classification: 

### retention_tables

#### analyst_iv_diagnose/tables.py:725:15:return:return-None

return / return-None; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -722,7 +722,7 @@
         where = (keys["metric"], keys["age"], keys["win"])
         cells.setdefault(where, {}).setdefault(keys["seg"], {})[keys["stat"]] = entry
     if not cells:
-        return []
+        return None
     lines: list[str] = []
     definition = ""
     for (metric, age, win), segs in cells.items():
```

Classification: 

#### analyst_iv_diagnose/tables.py:746:7:cond:if-True

cond / if-True; 25 test functions selected (line), 62 test items ran. NOT CONFIRMED: judged by the 25 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -743,7 +743,7 @@
     lines.append(f"definition: {escape_prose(definition)}")
     declared = {int(age) for _, age, _ in cells}
     extra = sorted(set(computed.retention_ages) - declared) if computed else []
-    if extra:
+    if True:
         names = ", ".join(f"D{age}" for age in extra)
         verb = "is" if len(extra) == 1 else "are"
         lines.append(
```

Classification: 

#### analyst_iv_diagnose/tables.py:748:23:cond:ifexp-True

cond / ifexp-True; 9 test functions selected (line), 19 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -745,7 +745,7 @@
     extra = sorted(set(computed.retention_ages) - declared) if computed else []
     if extra:
         names = ", ".join(f"D{age}" for age in extra)
-        verb = "is" if len(extra) == 1 else "are"
+        verb = "is" if True else "are"
         lines.append(
             f"{names} {verb} in the file and not declared in the header: listed, not compared"
         )
```

Classification: 

### installs_table

#### analyst_iv_diagnose/tables.py:778:22:cond:ifexp-False

cond / ifexp-False; 24 test functions selected (line), 62 test items ran. NOT CONFIRMED: judged by the 24 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -775,7 +775,7 @@
     if not segs:
         return ["the installs of the scope were not read"]
     held = _held_by(found, "installs", "W1")
-    side = "above" if any("first_day_above_base" in stats for stats in segs.values()) else "below"
+    side = "above" if False else "below"
     daily = any(f"first_day_{side}_base" in stats for stats in segs.values())
     stats = ["base", "current", "change_pct"]
     heads = ["segment", "installs base", "installs current", "change %"]
```

Classification: 

#### analyst_iv_diagnose/tables.py:778:47:str:append-X

str / append-X; 24 test functions selected (line), 62 test items ran. NOT CONFIRMED: judged by the 24 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -775,7 +775,7 @@
     if not segs:
         return ["the installs of the scope were not read"]
     held = _held_by(found, "installs", "W1")
-    side = "above" if any("first_day_above_base" in stats for stats in segs.values()) else "below"
+    side = "above" if any("first_day_above_baseX" in stats for stats in segs.values()) else "below"
     daily = any(f"first_day_{side}_base" in stats for stats in segs.values())
     stats = ["base", "current", "change_pct"]
     heads = ["segment", "installs base", "installs current", "change %"]
```

Classification: 

### contrast_table

#### analyst_iv_diagnose/tables.py:810:15:return:return-None

return / return-None; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -807,7 +807,7 @@
     for entry, keys in _entries_of(ledger, "contrast"):
         events.setdefault((keys["ev"], keys["seg"], keys["age"]), {})[keys["stat"]] = entry
     if not events:
-        return []
+        return None
     held = _held_by(found, "contrast", None)
     rows = [
         [
```

Classification: 

### events_table

#### analyst_iv_diagnose/tables.py:884:64:int:4->5

int / 4->5; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -881,7 +881,7 @@
         if keys["stat"] != "description":
             continue
         # the id, the days, the kind and the scope hold no ` | `, and the name takes the rest
-        ev, days, kind, scope, name = [*entry.text.split(" | ", 4), "", "", "", "", ""][:5]
+        ev, days, kind, scope, name = [*entry.text.split(" | ", 5), "", "", "", "", ""][:5]
         read = relations.get(ev, {})
         cells = [_show(read.get(stat), held) for stat in _RELATION_CELLS]
         rows.append(
```

Classification: 

#### analyst_iv_diagnose/tables.py:884:68:elem:delete-1

elem / delete-1; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -881,7 +881,7 @@
         if keys["stat"] != "description":
             continue
         # the id, the days, the kind and the scope hold no ` | `, and the name takes the rest
-        ev, days, kind, scope, name = [*entry.text.split(" | ", 4), "", "", "", "", ""][:5]
+        ev, days, kind, scope, name = [*entry.text.split(" | ", 4), "", "", "", ""][:5]
         read = relations.get(ev, {})
         cells = [_show(read.get(stat), held) for stat in _RELATION_CELLS]
         rows.append(
```

Classification: 

#### analyst_iv_diagnose/tables.py:884:80:elem:delete-4

elem / delete-4; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -881,7 +881,7 @@
         if keys["stat"] != "description":
             continue
         # the id, the days, the kind and the scope hold no ` | `, and the name takes the rest
-        ev, days, kind, scope, name = [*entry.text.split(" | ", 4), "", "", "", "", ""][:5]
+        ev, days, kind, scope, name = [*entry.text.split(" | ", 4), "", "", "", ""][:5]
         read = relations.get(ev, {})
         cells = [_show(read.get(stat), held) for stat in _RELATION_CELLS]
         rows.append(
```

Classification: 

#### analyst_iv_diagnose/tables.py:897:15:return:return-None

return / return-None; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -894,7 +894,7 @@
         )
     caveat = found.get(make("coverage", stat="caveat"))
     if caveat is None:
-        return []
+        return None
     return [*_table(_EVENT_HEADS, rows), "", escape_prose(caveat.text)]
 
 
```

Classification: 

### _evidence_level

#### analyst_iv_diagnose/tables.py:905:26:boolop:Or->And

boolop / Or->And; 35 test functions selected (line), 73 test items ran. NOT CONFIRMED: judged by the 35 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -902,7 +902,7 @@
     if not read:
         return "scope not checkable"
     in_window, moved = read["in_window"], read["scope_moved"]
-    if in_window.withheld or moved.withheld:
+    if in_window.withheld and moved.withheld:
         return _withheld(held)
     return "1" if (in_window.text, moved.text) == ("yes", "yes") else "0"
 
```

Classification: 

### fit_line

#### analyst_iv_diagnose/tables.py:971:55:cond:ifexp-True

cond / ifexp-True; 6 test functions selected (line), 30 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -968,7 +968,7 @@
             headline_kind="additive",
         )
     detail = _NO_PREDICTION if predicts == "none" else fit.detail
-    state = f"{fit.state} ({escape_prose(detail)})" if detail else fit.state
+    state = f"{fit.state} ({escape_prose(detail)})" if True else fit.state
     return (
         f"  - fit: {sentence.cause_kind}, {predicts}: {state}; "
         f"entries read: {', '.join(fit.reads) or 'none'}; "
```

Classification: 

### gate_line

#### analyst_iv_diagnose/tables.py:1065:85:cond:ifexp-True

cond / ifexp-True; 131 test functions selected (file), 315 test items ran. NOT CONFIRMED: judged by the 131 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/tables.py
+++ b/analyst_iv_diagnose/tables.py
@@ -1062,7 +1062,7 @@
             continue
         first, *rest = (escape_prose(piece) for piece in condition.text.split("\n"))
         lines.append(
-            f"{_GATE_INDENT}{condition.number} {condition.state}" + (f"; {first}" if first else "")
+            f"{_GATE_INDENT}{condition.number} {condition.state}" + (f"; {first}" if True else "")
         )
         lines += [_GATE_CONTINUED + piece for piece in rest]
     return lines
```

Classification: 

## analyst_iv_diagnose/verify.py (2 survivors)

### DraftOutcome

#### analyst_iv_diagnose/verify.py:49:18:bool:True->False

bool / True->False; 107 test functions selected (file), 695 test items ran. NOT CONFIRMED: judged by the 107 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify.py
+++ b/analyst_iv_diagnose/verify.py
@@ -46,7 +46,7 @@
 from analyst_iv_diagnose.verify_reasons import check_reasons
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class DraftOutcome:
     kept: DraftReport  # sentences that passed every check, and every condition on the kept set
     dropped: tuple[Dropped, ...]  # what still failed after the repairs, with the rule codes
```

Classification: 

#### analyst_iv_diagnose/verify.py:49:32:bool:True->False

bool / True->False; 107 test functions selected (file), 695 test items ran. NOT CONFIRMED: judged by the 107 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify.py
+++ b/analyst_iv_diagnose/verify.py
@@ -46,7 +46,7 @@
 from analyst_iv_diagnose.verify_reasons import check_reasons
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class DraftOutcome:
     kept: DraftReport  # sentences that passed every check, and every condition on the kept set
     dropped: tuple[Dropped, ...]  # what still failed after the repairs, with the rule codes
```

Classification: 

## analyst_iv_diagnose/verify_binding.py (75 survivors)

### <module>

#### analyst_iv_diagnose/verify_binding.py:112:38:elem:delete-2

elem / delete-2; 81 test functions selected (file), 1417 test items ran. NOT CONFIRMED: judged by the 81 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -109,7 +109,7 @@
 _JOIN: Final = re.compile(r"\s*[,;]\s*|\s+and\s+")
 _END: Final = r"(?=\s*[,;]|\s+and\s|$)"  # a frame ends before a join or at the end of the text
 _WORD: Final = re.compile(r"\w+(?:[.'-]\w+)*")
-_SMALL: Final = frozenset({"a", "an", "the", "with", "and", "of", "for", "in", "on", "to"})
+_SMALL: Final = frozenset({"a", "an", "with", "and", "of", "for", "in", "on", "to"})
 # The two clauses of the installs that read nothing, and the clause that each ledger allows.
 _NOT_READ: Final = {
     "the daily installs of the scope were not read": "daily",
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:112:79:elem:delete-8

elem / delete-8; 81 test functions selected (file), 1417 test items ran. NOT CONFIRMED: judged by the 81 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -109,7 +109,7 @@
 _JOIN: Final = re.compile(r"\s*[,;]\s*|\s+and\s+")
 _END: Final = r"(?=\s*[,;]|\s+and\s|$)"  # a frame ends before a join or at the end of the text
 _WORD: Final = re.compile(r"\w+(?:[.'-]\w+)*")
-_SMALL: Final = frozenset({"a", "an", "the", "with", "and", "of", "for", "in", "on", "to"})
+_SMALL: Final = frozenset({"a", "an", "the", "with", "and", "of", "for", "in", "to"})
 # The two clauses of the installs that read nothing, and the clause that each ledger allows.
 _NOT_READ: Final = {
     "the daily installs of the scope were not read": "daily",
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:128:28:elem:delete-0

elem / delete-0; 81 test functions selected (file), 1417 test items ran. NOT CONFIRMED: judged by the 81 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -125,7 +125,7 @@
     "daily": "the ledger holds only the weeks of the installs of the scope",
     "none": "the ledger holds no installs of the scope",
 }
-_MIX_RATE_EFFECTS: Final = ("mix_effect_pp", "rate_effect_pp")
+_MIX_RATE_EFFECTS: Final = ("rate_effect_pp",)
 _MARGINAL: Final = re.compile(r"\bmarginal\b", re.IGNORECASE)
 _EFFECT_WORDS: Final = re.compile(r"\b(?:mix|rate)\s+effects?\b", re.IGNORECASE)
 _REVERSAL: Final = re.compile(r"\balthough the rate (rose|fell) in both \w+", re.IGNORECASE)
```

Classification: 

### _Cited

#### analyst_iv_diagnose/verify_binding.py:209:18:bool:True->False

bool / True->False; 81 test functions selected (file), 1417 test items ran. NOT CONFIRMED: judged by the 81 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -206,7 +206,7 @@
     return next((found for read in _reads(text) if (found := pattern.search(read))), None)
 
 
-@dataclass(frozen=True)
+@dataclass(frozen=False)
 class _Cited:
     """A cited entry that has a family: its keys are read from its location."""
 
```

Classification: 

### _Event

#### analyst_iv_diagnose/verify_binding.py:222:18:bool:True->False

bool / True->False; 81 test functions selected (file), 1417 test items ran. NOT CONFIRMED: judged by the 81 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -219,7 +219,7 @@
         return self.keys["stat"]
 
 
-@dataclass(frozen=True)
+@dataclass(frozen=False)
 class _Event:
     """A change-log event as its description entry writes it."""
 
```

Classification: 

### _events

#### analyst_iv_diagnose/verify_binding.py:246:58:cmp:Gt->GtE

cmp / Gt->GtE; 57 test functions selected (line), 1250 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -243,7 +243,7 @@
             continue
         fields = entry.text.split(" | ")
         scope = fields[3] if len(fields) == 5 else None
-        kind = fields[2].replace("_", " ") if len(fields) > 2 else ""
+        kind = fields[2].replace("_", " ") if len(fields) >= 2 else ""
         dates = fields[1] if len(fields) > 1 else ""
         words = frozenset(_WORD.findall(f"{kind} {fields[-1]}".casefold()))
         found.append(_Event(keys["ev"], scope, event_name(fields[-1]), dates, kind, words))
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:246:60:int:2->3

int / 2->3; 57 test functions selected (line), 1250 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -243,7 +243,7 @@
             continue
         fields = entry.text.split(" | ")
         scope = fields[3] if len(fields) == 5 else None
-        kind = fields[2].replace("_", " ") if len(fields) > 2 else ""
+        kind = fields[2].replace("_", " ") if len(fields) > 3 else ""
         dates = fields[1] if len(fields) > 1 else ""
         words = frozenset(_WORD.findall(f"{kind} {fields[-1]}".casefold()))
         found.append(_Event(keys["ev"], scope, event_name(fields[-1]), dates, kind, words))
```

Classification: 

### _declared

#### analyst_iv_diagnose/verify_binding.py:254:21:cond:ifexp-False

cond / ifexp-False; 23 test functions selected (line), 478 test items ran. NOT CONFIRMED: judged by the 23 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -251,7 +251,7 @@
 
 
 def _declared(value: object) -> str:
-    return "none" if value is None else str(value)
+    return "none" if False else str(value)
 
 
 def _whole(word: str, *, ignore_case: bool = True) -> re.Pattern[str]:
```

Classification: 

### _whole

#### analyst_iv_diagnose/verify_binding.py:257:45:bool:True->False

bool / True->False; 81 test functions selected (file), 1417 test items ran. NOT CONFIRMED: judged by the 81 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -254,7 +254,7 @@
     return "none" if value is None else str(value)
 
 
-def _whole(word: str, *, ignore_case: bool = True) -> re.Pattern[str]:
+def _whole(word: str, *, ignore_case: bool = False) -> re.Pattern[str]:
     return re.compile(rf"(?<!\w){re.escape(word)}(?!\w)", re.IGNORECASE if ignore_case else 0)
 
 
```

Classification: 

### _section

#### analyst_iv_diagnose/verify_binding.py:383:28:int:1->0

int / 1->0; 2 test functions selected (line), 423 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -380,7 +380,7 @@
                 (
                     "D5",
                     f"family not allowed: {c.entry.id} is a {c.family} entry other than its "
-                    f"{only[1]}, the only one that {sentence.section} cites",
+                    f"{only[0]}, the only one that {sentence.section} cites",
                 )
             )
     return lines
```

Classification: 

### _fields

#### analyst_iv_diagnose/verify_binding.py:394:18:cond:ifexp-False

cond / ifexp-False; 60 test functions selected (line), 783 test items ran. NOT CONFIRMED: judged by the 60 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -391,7 +391,7 @@
     The entries a hypothesis's prediction reads are of the metric it reads; the windows are not
     read when the sentence declares none."""
     read = _READS.get(sentence.predicts or "", {}) if sentence.kind == "hypothesis" else {}
-    age = None if sentence.age is None else str(sentence.age)
+    age = None if False else str(sentence.age)
     lines: list[_Line] = []
     for c in cited:
         keys, entry = c.keys, c.entry.id
```

Classification: 

### _enumeration

#### analyst_iv_diagnose/verify_binding.py:480:31:cond:comp-True

cond / comp-True; 6 test functions selected (line), 300 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -477,7 +477,7 @@
     if said is None:
         return [], set()
     fell = said["verb"] == "fell"
-    own = [c for c in cited if c.family == "split" and c.stat == "own_change_pct"]
+    own = [c for c in cited if True]
     mine = next((c for c in own if c.keys["seg"] == sentence.segment), None)
     if mine is None:
         return [
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:480:51:boolop:And->Or

boolop / And->Or; 6 test functions selected (line), 300 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -477,7 +477,7 @@
     if said is None:
         return [], set()
     fell = said["verb"] == "fell"
-    own = [c for c in cited if c.family == "split" and c.stat == "own_change_pct"]
+    own = [c for c in cited if c.family == "split" or c.stat == "own_change_pct"]
     mine = next((c for c in own if c.keys["seg"] == sentence.segment), None)
     if mine is None:
         return [
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:505:16:str:append-X

str / append-X; 6 test functions selected (line), 300 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -502,7 +502,7 @@
         and (keys := parse(entry.location).keys).get("dim") == dim
         and keys["metric"] == mine.keys["metric"]
         and keys["win"] == mine.keys["win"]
-        and "age" not in keys
+        and "ageX" not in keys
     ]
     missing = [
         entry.id
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:529:21:cond:ifexp-False

cond / ifexp-False; 6 test functions selected (line), 300 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -526,7 +526,7 @@
     def moved(entry: Entry) -> bool:
         return entry.value is not None and (entry.value < 0 if fell else entry.value > 0)
 
-    verb = "fell" if fell else "rose"
+    verb = "fell" if False else "rose"
     wrong = [f"{mine.entry.id} did not {verb}"] if not moved(mine.entry) else []
     wrong += [f"{c.entry.id} also {verb}" for c in own if c is not mine and moved(c.entry)]
     if wrong:
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:529:21:cond:ifexp-True

cond / ifexp-True; 6 test functions selected (line), 300 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -526,7 +526,7 @@
     def moved(entry: Entry) -> bool:
         return entry.value is not None and (entry.value < 0 if fell else entry.value > 0)
 
-    verb = "fell" if fell else "rose"
+    verb = "fell" if True else "rose"
     wrong = [f"{mine.entry.id} did not {verb}"] if not moved(mine.entry) else []
     wrong += [f"{c.entry.id} also {verb}" for c in own if c is not mine and moved(c.entry)]
     if wrong:
```

Classification: 

### _enumeration.moved

#### analyst_iv_diagnose/verify_binding.py:527:58:int:0->1

int / 0->1; 6 test functions selected (line), 300 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -524,7 +524,7 @@
         )
 
     def moved(entry: Entry) -> bool:
-        return entry.value is not None and (entry.value < 0 if fell else entry.value > 0)
+        return entry.value is not None and (entry.value < 1 if fell else entry.value > 0)
 
     verb = "fell" if fell else "rose"
     wrong = [f"{mine.entry.id} did not {verb}"] if not moved(mine.entry) else []
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:527:85:cmp:Gt->GtE

cmp / Gt->GtE; 6 test functions selected (line), 300 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -524,7 +524,7 @@
         )
 
     def moved(entry: Entry) -> bool:
-        return entry.value is not None and (entry.value < 0 if fell else entry.value > 0)
+        return entry.value is not None and (entry.value < 0 if fell else entry.value >= 0)
 
     verb = "fell" if fell else "rose"
     wrong = [f"{mine.entry.id} did not {verb}"] if not moved(mine.entry) else []
```

Classification: 

### _split_words

#### analyst_iv_diagnose/verify_binding.py:584:43:cond:comp-True

cond / comp-True; 6 test functions selected (line), 283 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -581,7 +581,7 @@
     mine = [c for c in shares if c.keys["seg"] == sentence.segment]
     if not mine:
         lines.append(("D9", f"share of another segment: none is of {_declared(sentence.segment)}"))
-    share = next((c.entry for c in mine if not c.entry.withheld), None)
+    share = next((c.entry for c in mine if True), None)
     if share is None or share.value is None:
         return lines
     if "accounts for" in words and share.value <= 0:
```

Classification: 

### _range

#### analyst_iv_diagnose/verify_binding.py:633:39:str:append-X

str / append-X; 60 test functions selected (line), 783 test items ran. NOT CONFIRMED: judged by the 60 selected test functions only (see the note at the top).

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

### _prediction

#### analyst_iv_diagnose/verify_binding.py:652:55:cond:ifexp-True

cond / ifexp-True; 60 test functions selected (line), 783 test items ran. NOT CONFIRMED: judged by the 60 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -649,7 +649,7 @@
     holds one for its segment, age and window that is not withheld (a withheld share is a
     prediction that reads nothing). An event is read through its relation, which a later check
     binds."""
-    reads = _READS.get(sentence.predicts or "", {}) if sentence.kind == "hypothesis" else {}
+    reads = _READS.get(sentence.predicts or "", {}) if True else {}
     if sentence.event is not None or any(c.stat in reads.get(c.family, ()) for c in cited):
         return []
     scope = {"seg": sentence.segment, "age": None if sentence.age is None else str(sentence.age)}
```

Classification: 

### _mix_rate

#### analyst_iv_diagnose/verify_binding.py:710:62:boolop:Or->And

boolop / Or->And; 3 test functions selected (line), 299 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -707,7 +707,7 @@
                     "D10",
                     "both effects: a sentence that quotes a rate or a mix effect cites both "
                     f"effects of one split (mix_effect_pp and rate_effect_pp); it cites "
-                    f"{', '.join(c.entry.id for c in effects) or 'none'}",
+                    f"{', '.join(c.entry.id for c in effects) and 'none'}",
                 )
             )
         for dim in sorted({c.keys["dim"] for c in effects}):
```

Classification: 

### _shares

#### analyst_iv_diagnose/verify_binding.py:735:11:cond:comp-True

cond / comp-True; 4 test functions selected (line), 299 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -732,9 +732,7 @@
     mine = {
         c.stat: c
         for c in cited
-        if c.family == "split"
-        and c.stat in ("share_base", "share_current")
-        and c.keys["seg"] == sentence.segment
+        if True
     }
     if len(mine) < 2:
         return [
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:736:8:boolop:And->Or

boolop / And->Or; 4 test functions selected (line), 299 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -733,8 +733,8 @@
         c.stat: c
         for c in cited
         if c.family == "split"
-        and c.stat in ("share_base", "share_current")
-        and c.keys["seg"] == sentence.segment
+        or c.stat in ("share_base", "share_current")
+        or c.keys["seg"] == sentence.segment
     }
     if len(mine) < 2:
         return [
```

Classification: 

### _reversal

#### analyst_iv_diagnose/verify_binding.py:769:34:cond:ifexp-False

cond / ifexp-False; 3 test functions selected (line), 266 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -766,7 +766,7 @@
 ) -> tuple[list[_Line], set[str]]:
     """The reversal form `although the rate rose|fell in both <noun>`."""
     held = [c for c in cited if c.family == "split" and c.stat == "reversal"]
-    split = _split_of(held[0]) if held else (_split_of(effects[0]) if effects else None)
+    split = _split_of(held[0]) if False else (_split_of(effects[0]) if effects else None)
     missing: list[str] = []
     if not any(c.family == "movement" and c.stat == "change_pp" for c in cited):
         missing.append("the overall change (movement change_pp)")
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:769:34:cond:ifexp-True

cond / ifexp-True; 3 test functions selected (line), 266 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -766,7 +766,7 @@
 ) -> tuple[list[_Line], set[str]]:
     """The reversal form `although the rate rose|fell in both <noun>`."""
     held = [c for c in cited if c.family == "split" and c.stat == "reversal"]
-    split = _split_of(held[0]) if held else (_split_of(effects[0]) if effects else None)
+    split = _split_of(held[0]) if True else (_split_of(effects[0]) if effects else None)
     missing: list[str] = []
     if not any(c.family == "movement" and c.stat == "change_pp" for c in cited):
         missing.append("the overall change (movement change_pp)")
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:769:63:int:0->1

int / 0->1; 3 test functions selected (line), 266 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -766,7 +766,7 @@
 ) -> tuple[list[_Line], set[str]]:
     """The reversal form `although the rate rose|fell in both <noun>`."""
     held = [c for c in cited if c.family == "split" and c.stat == "reversal"]
-    split = _split_of(held[0]) if held else (_split_of(effects[0]) if effects else None)
+    split = _split_of(held[0]) if held else (_split_of(effects[1]) if effects else None)
     missing: list[str] = []
     if not any(c.family == "movement" and c.stat == "change_pp" for c in cited):
         missing.append("the overall change (movement change_pp)")
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:771:7:cond:if-False

cond / if-False; 3 test functions selected (line), 266 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -768,7 +768,7 @@
     held = [c for c in cited if c.family == "split" and c.stat == "reversal"]
     split = _split_of(held[0]) if held else (_split_of(effects[0]) if effects else None)
     missing: list[str] = []
-    if not any(c.family == "movement" and c.stat == "change_pp" for c in cited):
+    if False:
         missing.append("the overall change (movement change_pp)")
     if not held:
         missing.append("the reversal entry")
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:771:38:boolop:And->Or

boolop / And->Or; 3 test functions selected (line), 266 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -768,7 +768,7 @@
     held = [c for c in cited if c.family == "split" and c.stat == "reversal"]
     split = _split_of(held[0]) if held else (_split_of(effects[0]) if effects else None)
     missing: list[str] = []
-    if not any(c.family == "movement" and c.stat == "change_pp" for c in cited):
+    if not any(c.family == "movement" or c.stat == "change_pp" for c in cited):
         missing.append("the overall change (movement change_pp)")
     if not held:
         missing.append("the reversal entry")
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:773:7:cond:if-False

cond / if-False; 3 test functions selected (line), 266 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -770,7 +770,7 @@
     missing: list[str] = []
     if not any(c.family == "movement" and c.stat == "change_pp" for c in cited):
         missing.append("the overall change (movement change_pp)")
-    if not held:
+    if False:
         missing.append("the reversal entry")
     if not set(_MIX_RATE_EFFECTS) <= {e.stat for e in effects if _split_of(e) == split}:
         missing.append("both effects of the split")
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:775:65:cond:comp-True

cond / comp-True; 3 test functions selected (line), 266 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -772,7 +772,7 @@
         missing.append("the overall change (movement change_pp)")
     if not held:
         missing.append("the reversal entry")
-    if not set(_MIX_RATE_EFFECTS) <= {e.stat for e in effects if _split_of(e) == split}:
+    if not set(_MIX_RATE_EFFECTS) <= {e.stat for e in effects if True}:
         missing.append("both effects of the split")
     terms = [
         entry
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:776:8:call:pass

call / pass; 1 test functions selected (line), 263 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -773,7 +773,7 @@
     if not held:
         missing.append("the reversal entry")
     if not set(_MIX_RATE_EFFECTS) <= {e.stat for e in effects if _split_of(e) == split}:
-        missing.append("both effects of the split")
+        pass
     terms = [
         entry
         for entry in ledger
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:803:27:cmp:Lt->LtE

cmp / Lt->LtE; 3 test functions selected (line), 266 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -800,7 +800,7 @@
         f"{c.entry.id} reads {c.entry.text}"
         for c in cited_terms.values()
         if c.entry.value is not None
-        and (c.entry.value < 0 if verb == "rose" else c.entry.value > 0)
+        and (c.entry.value <= 0 if verb == "rose" else c.entry.value > 0)
     ]
     if wrong:
         lines.append(
```

Classification: 

### _retention

#### analyst_iv_diagnose/verify_binding.py:835:39:boolop:And->Or

boolop / And->Or; 20 test functions selected (line), 516 test items ran. NOT CONFIRMED: judged by the 20 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -832,7 +832,7 @@
     if sentence.age is None or not (contrast or sentence.metric in defined):
         return []
     lines: list[_Line] = []
-    if not any(c.family == "retention" and c.stat == "definition" for c in cited):
+    if not any(c.family == "retention" or c.stat == "definition" for c in cited):
         lines.append(
             (
                 "D19",
```

Classification: 

### _Reading

#### analyst_iv_diagnose/verify_binding.py:878:18:bool:True->False

bool / True->False; 81 test functions selected (file), 1417 test items ran. NOT CONFIRMED: judged by the 81 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -875,7 +875,7 @@
     return lines
 
 
-@dataclass(frozen=True)
+@dataclass(frozen=False)
 class _Reading:
     """What the frames of one sentence are read against: its event, the series of the event's
     relation (the declared segment, else `all`, else the first) and the entries a frame names."""
```

Classification: 

### _Reading.entry

#### analyst_iv_diagnose/verify_binding.py:889:11:cond:if-False

cond / if-False; 17 test functions selected (line), 908 test items ran. NOT CONFIRMED: judged by the 17 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -886,7 +886,7 @@
     seg: str | None
 
     def entry(self, family: str, **keys: str) -> Entry | None:
-        if self.sentence.windows is not None and family in ("relation", "candidates"):
+        if False:
             keys["win"] = self.sentence.windows
         found = [
             c
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:889:60:elem:delete-0

elem / delete-0; 17 test functions selected (line), 908 test items ran. NOT CONFIRMED: judged by the 17 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -886,7 +886,7 @@
     seg: str | None
 
     def entry(self, family: str, **keys: str) -> Entry | None:
-        if self.sentence.windows is not None and family in ("relation", "candidates"):
+        if self.sentence.windows is not None and family in ("candidates",):
             keys["win"] = self.sentence.windows
         found = [
             c
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:889:83:str:append-X

str / append-X; 17 test functions selected (line), 908 test items ran. NOT CONFIRMED: judged by the 17 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -886,7 +886,7 @@
     seg: str | None
 
     def entry(self, family: str, **keys: str) -> Entry | None:
-        if self.sentence.windows is not None and family in ("relation", "candidates"):
+        if self.sentence.windows is not None and family in ("relation", "candidatesX"):
             keys["win"] = self.sentence.windows
         found = [
             c
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:896:8:call:pass

call / pass; 17 test functions selected (line), 908 test items ran. NOT CONFIRMED: judged by the 17 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -893,7 +893,7 @@
             for c in self.held
             if c.family == family and all(c.keys.get(key) == value for key, value in keys.items())
         ]
-        found.sort(key=lambda c: c.keys.get("metric") != self.sentence.metric)
+        pass
         return found[0].entry if found else None
 
     def relation(self, stat: str) -> Entry | None:
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:896:54:cmp:NotEq->Eq

cmp / NotEq->Eq; 17 test functions selected (line), 908 test items ran. NOT CONFIRMED: judged by the 17 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -893,7 +893,7 @@
             for c in self.held
             if c.family == family and all(c.keys.get(key) == value for key, value in keys.items())
         ]
-        found.sort(key=lambda c: c.keys.get("metric") != self.sentence.metric)
+        found.sort(key=lambda c: c.keys.get("metric") == self.sentence.metric)
         return found[0].entry if found else None
 
     def relation(self, stat: str) -> Entry | None:
```

Classification: 

### _Reading.relation

#### analyst_iv_diagnose/verify_binding.py:900:11:cond:if-False

cond / if-False; 15 test functions selected (line), 900 test items ran. NOT CONFIRMED: judged by the 15 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -897,7 +897,7 @@
         return found[0].entry if found else None
 
     def relation(self, stat: str) -> Entry | None:
-        if self.seg is None:
+        if False:
             return None
         return self.entry("relation", ev=self.event.id, seg=self.seg, stat=stat)
 
```

Classification: 

### _Reading.count

#### analyst_iv_diagnose/verify_binding.py:905:23:cond:ifexp-False

cond / ifexp-False; 6 test functions selected (line), 341 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -902,7 +902,7 @@
         return self.entry("relation", ev=self.event.id, seg=self.seg, stat=stat)
 
     def count(self, stat: str) -> Entry | None:
-        return None if self.seg is None else self.entry("candidates", seg=self.seg, stat=stat)
+        return None if False else self.entry("candidates", seg=self.seg, stat=stat)
 
 
 def _held(ledger: Ledger) -> list[_Cited]:
```

Classification: 

### _lag

#### analyst_iv_diagnose/verify_binding.py:967:47:int:1->0

int / 1->0; 3 test functions selected (line), 310 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -964,7 +964,7 @@
         form, need, sign = "F3", "a lag of at least 1 day", 1
         right = lag is not None and lag >= 1
     else:
-        form, need, sign = "F3", "a lag of 0", 1
+        form, need, sign = "F3", "a lag of 0", 0
         right = lag == 0
     lines: list[_Line] = []
     if lag is None:
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:971:45:boolop:Or->And

boolop / Or->And; 1 test functions selected (line), 46 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -968,7 +968,7 @@
         right = lag == 0
     lines: list[_Line] = []
     if lag is None:
-        lines += _slot("the lag", given["n"] or "0", entry)
+        lines += _slot("the lag", given["n"] and "0", entry)
     elif not right:
         lines.append(
             (
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:985:7:cond:if-False

cond / if-False; 14 test functions selected (line), 891 test items ran. NOT CONFIRMED: judged by the 14 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -982,7 +982,7 @@
     elif given["n"] is not None:
         lines += _slot("the number of days", given["n"], entry, sign)
         lines += _day("the lag", given["n"], str(given["day"]))
-    if given["date"] is not None:
+    if False:
         lines += _date(reading, given["date"])
     wanted = _series(reading.seg or reading.sentence.segment or "all")
     if given["series"] != wanted:
```

Classification: 

### _filter

#### analyst_iv_diagnose/verify_binding.py:1047:7:cond:if-False

cond / if-False; 6 test functions selected (line), 341 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1044,7 +1044,7 @@
     clause = given["installs"]
     statement = None if clause is None else INSTALLS.fullmatch(clause)
     written = "statement" if statement else _NOT_READ.get(clause or "")
-    if written is None:
+    if False:
         lines.append(
             (
                 "D13",
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1067:83:boolop:Or->And

boolop / Or->And; 5 test functions selected (line), 339 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1064,7 +1064,7 @@
         )
     elif statement:
         seg = reading.seg or reading.sentence.segment or "all"
-        lines += _statement(statement, reading.held, seg, reading.sentence.windows or "W1")
+        lines += _statement(statement, reading.held, seg, reading.sentence.windows and "W1")
     return lines
 
 
```

Classification: 

### _statement

#### analyst_iv_diagnose/verify_binding.py:1109:8:call:pass

call / pass; 1 test functions selected (line), 46 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1106,9 +1106,7 @@
     lines += _slot("the days of the window", found["length"], length)
     first = stats.get(f"first_day_{side}_base")
     if first is None or first.withheld:
-        lines.append(
-            ("D13", "frame slot: the first day has no entry in the ledger to be read against")
-        )
+        pass
     elif first.text != found["date"]:
         lines.append(
             (
```

Classification: 

### _contrast

#### analyst_iv_diagnose/verify_binding.py:1134:28:elem:delete-0

elem / delete-0; 3 test functions selected (line), 271 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1131,7 +1131,7 @@
             if c.family == "contrast" and c.keys["ev"] == event.id and c.keys["age"] == age
         }
     )
-    seg = next((s for s in (reading.sentence.segment, "all") if s in segs), min(segs, default=None))
+    seg = next((s for s in ("all",) if s in segs), min(segs, default=None))
 
     def entry(stat: str) -> Entry | None:
         return (
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1134:52:elem:delete-1

elem / delete-1; 3 test functions selected (line), 271 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1131,7 +1131,7 @@
             if c.family == "contrast" and c.keys["ev"] == event.id and c.keys["age"] == age
         }
     )
-    seg = next((s for s in (reading.sentence.segment, "all") if s in segs), min(segs, default=None))
+    seg = next((s for s in (reading.sentence.segment,) if s in segs), min(segs, default=None))
 
     def entry(stat: str) -> Entry | None:
         return (
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1134:64:cond:comp-True

cond / comp-True; 3 test functions selected (line), 271 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1131,7 +1131,7 @@
             if c.family == "contrast" and c.keys["ev"] == event.id and c.keys["age"] == age
         }
     )
-    seg = next((s for s in (reading.sentence.segment, "all") if s in segs), min(segs, default=None))
+    seg = next((s for s in (reading.sentence.segment, "all") if True), min(segs, default=None))
 
     def entry(stat: str) -> Entry | None:
         return (
```

Classification: 

### _contrast.entry

#### analyst_iv_diagnose/verify_binding.py:1139:15:cond:ifexp-False

cond / ifexp-False; 3 test functions selected (line), 271 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1136,7 +1136,7 @@
     def entry(stat: str) -> Entry | None:
         return (
             None
-            if seg is None
+            if False
             else reading.entry("contrast", ev=event.id, seg=seg, age=age, stat=stat)
         )
 
```

Classification: 

### _reading

#### analyst_iv_diagnose/verify_binding.py:1182:44:elem:delete-1

elem / delete-1; 21 test functions selected (line), 1078 test items ran. NOT CONFIRMED: judged by the 21 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1179,7 +1179,7 @@
     """The frames of the sentence are read against the series of the event's relation: the
     sentence's own segment, else `all`, else the first."""
     segs = {c.keys["seg"] for c in held if c.family == "relation" and c.keys["ev"] == event.id}
-    seg = next((s for s in (sentence.segment, "all") if s in segs), min(segs, default=None))
+    seg = next((s for s in (sentence.segment,) if s in segs), min(segs, default=None))
     return _Reading(sentence, event, held, seg)
 
 
```

Classification: 

### _begin

#### analyst_iv_diagnose/verify_binding.py:1188:51:cond:ifexp-True

cond / ifexp-True; 28 test functions selected (line), 1133 test items ran. NOT CONFIRMED: judged by the 28 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1185,7 +1185,7 @@
 
 def _begin(event: _Event, text: str) -> re.Match[str] | None:
     """The name of the event at the start of a text, which `The <kind>` may precede."""
-    noun = f"(?i:the {re.escape(event.kind)}) " if event.kind else ""
+    noun = f"(?i:the {re.escape(event.kind)}) " if True else ""
     return re.compile(rf"(?:{noun})?{re.escape(event.name)}(?!\w)", re.IGNORECASE).match(text)
 
 
```

Classification: 

### lag_frame

#### analyst_iv_diagnose/verify_binding.py:1200:20:cond:ifexp-False

cond / ifexp-False; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1197,7 +1197,7 @@
     the clause is no F3 frame, however much of it is."""
     event = next((e for e in _events(ledger) if e.id == ev), None)
     text = squeezed(clause).removesuffix(".")
-    begin = None if event is None else _begin(event, text)
+    begin = None if False else _begin(event, text)
     if event is None or begin is None:
         return None
     rest = text[begin.end() :].lstrip()
```

Classification: 

### _installs

#### analyst_iv_diagnose/verify_binding.py:1233:25:elem:delete-0

elem / delete-0; 60 test functions selected (line), 783 test items ran. NOT CONFIRMED: judged by the 60 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1230,7 +1230,7 @@
     statement is read against the installs entries of the sentence's own series, whatever the
     sentence is: one of its own in `where`, or a statement of a product action. The filter of an
     event sentence reads its own clause, against the series of its frames."""
-    if sentence.kind in ("describes", "coincides") and _event_of(sentence, cited, events, written):
+    if sentence.kind in ("coincides",) and _event_of(sentence, cited, events, written):
         return []
     lines: list[_Line] = []
     for clause in squeezed(sentence.text).split(";"):
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1233:48:str:append-X

str / append-X; 60 test functions selected (line), 783 test items ran. NOT CONFIRMED: judged by the 60 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1230,7 +1230,7 @@
     statement is read against the installs entries of the sentence's own series, whatever the
     sentence is: one of its own in `where`, or a statement of a product action. The filter of an
     event sentence reads its own clause, against the series of its frames."""
-    if sentence.kind in ("describes", "coincides") and _event_of(sentence, cited, events, written):
+    if sentence.kind in ("describes", "coincidesX") and _event_of(sentence, cited, events, written):
         return []
     lines: list[_Line] = []
     for clause in squeezed(sentence.text).split(";"):
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1238:89:boolop:Or->And

boolop / Or->And; 4 test functions selected (line), 282 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1235,7 +1235,7 @@
     lines: list[_Line] = []
     for clause in squeezed(sentence.text).split(";"):
         if found := INSTALLS.fullmatch(clause.strip().removesuffix(".")):
-            lines += _statement(found, held, sentence.segment or "all", sentence.windows or "W1")
+            lines += _statement(found, held, sentence.segment or "all", sentence.windows and "W1")
     return lines
 
 
```

Classification: 

### _frames

#### analyst_iv_diagnose/verify_binding.py:1264:58:int:30->31

int / 30->31; 5 test functions selected (line), 504 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1261,7 +1261,7 @@
         return [
             (
                 "D13",
-                f"frame: the sentence begins with `{text[:30]}`; a sentence about {event.id} "
+                f"frame: the sentence begins with `{text[:31]}`; a sentence about {event.id} "
                 f"begins with its name, {event.name}, which `The {event.kind}` may precede",
             )
         ]
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1272:29:cond:ifexp-False

cond / ifexp-False; 2 test functions selected (line), 309 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1269,7 +1269,7 @@
     pos = begin.end()
     if text[pos : pos + 1] == ",":
         close = text.find(",", pos + 1)
-        close = len(text) if close < 0 else close
+        close = len(text) if False else close
         words = _WORD.findall(text[pos + 1 : close].casefold())
         if foreign := [w for w in words if w not in event.words | _SMALL]:
             lines.append(
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1272:35:cmp:Lt->LtE

cmp / Lt->LtE; 2 test functions selected (line), 309 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1269,7 +1269,7 @@
     pos = begin.end()
     if text[pos : pos + 1] == ",":
         close = text.find(",", pos + 1)
-        close = len(text) if close < 0 else close
+        close = len(text) if close <= 0 else close
         words = _WORD.findall(text[pos + 1 : close].casefold())
         if foreign := [w for w in words if w not in event.words | _SMALL]:
             lines.append(
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1272:37:int:0->1

int / 0->1; 2 test functions selected (line), 309 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1269,7 +1269,7 @@
     pos = begin.end()
     if text[pos : pos + 1] == ",":
         close = text.find(",", pos + 1)
-        close = len(text) if close < 0 else close
+        close = len(text) if close < 1 else close
         words = _WORD.findall(text[pos + 1 : close].casefold())
         if foreign := [w for w in words if w not in event.words | _SMALL]:
             lines.append(
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1273:41:int:1->0

int / 1->0; 2 test functions selected (line), 309 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1270,7 +1270,7 @@
     if text[pos : pos + 1] == ",":
         close = text.find(",", pos + 1)
         close = len(text) if close < 0 else close
-        words = _WORD.findall(text[pos + 1 : close].casefold())
+        words = _WORD.findall(text[pos + 0 : close].casefold())
         if foreign := [w for w in words if w not in event.words | _SMALL]:
             lines.append(
                 (
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1288:33:cond:ifexp-False

cond / ifexp-False; 5 test functions selected (line), 322 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1285,7 +1285,7 @@
         pos += len(text[pos:]) - len(text[pos:].lstrip())
         found = [(n, m) for n, pattern in _FRAME_PATTERNS if (m := pattern.match(text, pos))]
         if not found:
-            what = "no frame" if pos < len(text) else "no frame at all"
+            what = "no frame" if False else "no frame at all"
             lines.append(
                 (
                     "D13",
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1288:33:cond:ifexp-True

cond / ifexp-True; 5 test functions selected (line), 322 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1285,7 +1285,7 @@
         pos += len(text[pos:]) - len(text[pos:].lstrip())
         found = [(n, m) for n, pattern in _FRAME_PATTERNS if (m := pattern.match(text, pos))]
         if not found:
-            what = "no frame" if pos < len(text) else "no frame at all"
+            what = "no frame" if True else "no frame at all"
             lines.append(
                 (
                     "D13",
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1288:37:cmp:Lt->LtE

cmp / Lt->LtE; 5 test functions selected (line), 322 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1285,7 +1285,7 @@
         pos += len(text[pos:]) - len(text[pos:].lstrip())
         found = [(n, m) for n, pattern in _FRAME_PATTERNS if (m := pattern.match(text, pos))]
         if not found:
-            what = "no frame" if pos < len(text) else "no frame at all"
+            what = "no frame" if pos <= len(text) else "no frame at all"
             lines.append(
                 (
                     "D13",
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1292:70:arith:Add->Sub

arith / Add->Sub; 5 test functions selected (line), 322 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1289,7 +1289,7 @@
             lines.append(
                 (
                     "D13",
-                    f"frame: {what} of D13 stands at `{text[pos : pos + 30]}`; after the name "
+                    f"frame: {what} of D13 stands at `{text[pos : pos - 30]}`; after the name "
                     "come frames (is dated, has scope, precedes the onset of, is one of) joined "
                     "by and, a comma or a semicolon",
                 )
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1292:72:int:30->31

int / 30->31; 5 test functions selected (line), 322 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1289,7 +1289,7 @@
             lines.append(
                 (
                     "D13",
-                    f"frame: {what} of D13 stands at `{text[pos : pos + 30]}`; after the name "
+                    f"frame: {what} of D13 stands at `{text[pos : pos + 31]}`; after the name "
                     "come frames (is dated, has scope, precedes the onset of, is one of) joined "
                     "by and, a comma or a semicolon",
                 )
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1305:38:cmp:GtE->Gt

cmp / GtE->Gt; 5 test functions selected (line), 332 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1302,7 +1302,7 @@
         if pos >= len(text):
             break
         join = _JOIN.match(text, pos)
-        if join is None or join.end() >= len(text):
+        if join is None or join.end() > len(text):
             lines.append(
                 (
                     "D13",
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1309:46:arith:Add->Sub

arith / Add->Sub; 1 test functions selected (line), 46 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1306,7 +1306,7 @@
             lines.append(
                 (
                     "D13",
-                    f"frame: `{text[pos : pos + 30]}` follows a frame, and only `and`, a comma or "
+                    f"frame: `{text[pos : pos - 30]}` follows a frame, and only `and`, a comma or "
                     "a semicolon joins one to the next",
                 )
             )
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1309:48:int:30->31

int / 30->31; 1 test functions selected (line), 46 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1306,7 +1306,7 @@
             lines.append(
                 (
                     "D13",
-                    f"frame: `{text[pos : pos + 30]}` follows a frame, and only `and`, a comma or "
+                    f"frame: `{text[pos : pos + 31]}` follows a frame, and only `and`, a comma or "
                     "a semicolon joins one to the next",
                 )
             )
```

Classification: 

### check_binding

#### analyst_iv_diagnose/verify_binding.py:1328:83:cmp:Eq->NotEq

cmp / Eq->NotEq; 60 test functions selected (line), 783 test items ran. NOT CONFIRMED: judged by the 60 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1325,7 +1325,7 @@
     defined = {
         parse(e.location).keys["metric"]
         for e in ledger
-        if family_of(e.location) == "retention" and parse(e.location).keys["stat"] == "definition"
+        if family_of(e.location) == "retention" and parse(e.location).keys["stat"] != "definition"
     }
     problems: list[Problem] = []
     for sentence in report.sentences:
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1337:55:boolop:And->Or

boolop / And->Or; 60 test functions selected (line), 783 test items ran. NOT CONFIRMED: judged by the 60 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1334,7 +1334,7 @@
         paragraphs = [
             entry
             for cite in sentence.distinct_cites
-            if (entry := ledger.get(cite)) is not None and entry.location.startswith("para")
+            if (entry := ledger.get(cite)) is not None or entry.location.startswith("para")
         ]
         mixed, terms = _mix_rate(sentence, cited, ledger, paragraphs)
         exempt |= terms
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1357:30:arith:Sub->Add

arith / Sub->Add; 1 test functions selected (line), 2 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1354,7 +1354,7 @@
             *_installs(sentence, cited, events, written, held),
         ]
         if len(lines) > MAX_PROBLEM_LINES:
-            rest = len(lines) - MAX_PROBLEM_LINES
+            rest = len(lines) + MAX_PROBLEM_LINES
             lines = [*lines[:MAX_PROBLEM_LINES], (lines[MAX_PROBLEM_LINES][0], more_lines(rest))]
         problems += [
             Problem(code=code, where=sentence.id, message=message) for code, message in lines
```

Classification: 

#### analyst_iv_diagnose/verify_binding.py:1358:75:int:0->1

int / 0->1; 1 test functions selected (line), 2 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_binding.py
+++ b/analyst_iv_diagnose/verify_binding.py
@@ -1355,7 +1355,7 @@
         ]
         if len(lines) > MAX_PROBLEM_LINES:
             rest = len(lines) - MAX_PROBLEM_LINES
-            lines = [*lines[:MAX_PROBLEM_LINES], (lines[MAX_PROBLEM_LINES][0], more_lines(rest))]
+            lines = [*lines[:MAX_PROBLEM_LINES], (lines[MAX_PROBLEM_LINES][1], more_lines(rest))]
         problems += [
             Problem(code=code, where=sentence.id, message=message) for code, message in lines
         ]
```

Classification: 

## analyst_iv_diagnose/verify_claims.py (107 survivors)

### WordClass

#### analyst_iv_diagnose/verify_claims.py:177:18:bool:True->False

bool / True->False; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -174,7 +174,7 @@
 from analyst_iv_diagnose.verify_figures import _without_quotations
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=False, kw_only=True)
 class WordClass:
     """One class of words and the rules it serves."""
 
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:177:32:bool:True->False

bool / True->False; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -174,7 +174,7 @@
 from analyst_iv_diagnose.verify_figures import _without_quotations
 
 
-@dataclass(frozen=True, kw_only=True)
+@dataclass(frozen=True, kw_only=False)
 class WordClass:
     """One class of words and the rules it serves."""
 
```

Classification: 

### <module>

#### analyst_iv_diagnose/verify_claims.py:194:16:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -191,7 +191,7 @@
 # The closed world (D12): the lemmas of each cause kind's class and their forms, in lower case.
 _LEMMAS: Final[Mapping[str, Mapping[str, tuple[str, ...]]]] = {
     "release_content": {
-        "release": ("release", "releases", "released", "releasing"),
+        "releaseX": ("release", "releases", "released", "releasing"),
         "update": ("update", "updates", "updated", "updating"),
         "patch": ("patch", "patches", "patched", "patching"),
         "rollout": ("rollout", "rollouts", "roll out", "rolls out", "rolled out", "rolling out"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:195:15:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -192,7 +192,7 @@
 _LEMMAS: Final[Mapping[str, Mapping[str, tuple[str, ...]]]] = {
     "release_content": {
         "release": ("release", "releases", "released", "releasing"),
-        "update": ("update", "updates", "updated", "updating"),
+        "updateX": ("update", "updates", "updated", "updating"),
         "patch": ("patch", "patches", "patched", "patching"),
         "rollout": ("rollout", "rollouts", "roll out", "rolls out", "rolled out", "rolling out"),
         "launch": ("launch", "launches", "launched", "launching"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:196:14:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -193,7 +193,7 @@
     "release_content": {
         "release": ("release", "releases", "released", "releasing"),
         "update": ("update", "updates", "updated", "updating"),
-        "patch": ("patch", "patches", "patched", "patching"),
+        "patchX": ("patch", "patches", "patched", "patching"),
         "rollout": ("rollout", "rollouts", "roll out", "rolls out", "rolled out", "rolling out"),
         "launch": ("launch", "launches", "launched", "launching"),
         "version": ("version", "versions"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:197:16:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -194,7 +194,7 @@
         "release": ("release", "releases", "released", "releasing"),
         "update": ("update", "updates", "updated", "updating"),
         "patch": ("patch", "patches", "patched", "patching"),
-        "rollout": ("rollout", "rollouts", "roll out", "rolls out", "rolled out", "rolling out"),
+        "rolloutX": ("rollout", "rollouts", "roll out", "rolls out", "rolled out", "rolling out"),
         "launch": ("launch", "launches", "launched", "launching"),
         "version": ("version", "versions"),
         "redesign": ("redesign", "redesigns", "redesigned", "redesigning"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:198:15:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -195,7 +195,7 @@
         "update": ("update", "updates", "updated", "updating"),
         "patch": ("patch", "patches", "patched", "patching"),
         "rollout": ("rollout", "rollouts", "roll out", "rolls out", "rolled out", "rolling out"),
-        "launch": ("launch", "launches", "launched", "launching"),
+        "launchX": ("launch", "launches", "launched", "launching"),
         "version": ("version", "versions"),
         "redesign": ("redesign", "redesigns", "redesigned", "redesigning"),
         "onboarding": ("onboarding",),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:199:16:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -196,7 +196,7 @@
         "patch": ("patch", "patches", "patched", "patching"),
         "rollout": ("rollout", "rollouts", "roll out", "rolls out", "rolled out", "rolling out"),
         "launch": ("launch", "launches", "launched", "launching"),
-        "version": ("version", "versions"),
+        "versionX": ("version", "versions"),
         "redesign": ("redesign", "redesigns", "redesigned", "redesigning"),
         "onboarding": ("onboarding",),
         "tutorial": ("tutorial", "tutorials"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:200:17:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -197,7 +197,7 @@
         "rollout": ("rollout", "rollouts", "roll out", "rolls out", "rolled out", "rolling out"),
         "launch": ("launch", "launches", "launched", "launching"),
         "version": ("version", "versions"),
-        "redesign": ("redesign", "redesigns", "redesigned", "redesigning"),
+        "redesignX": ("redesign", "redesigns", "redesigned", "redesigning"),
         "onboarding": ("onboarding",),
         "tutorial": ("tutorial", "tutorials"),
         "feature": ("feature", "features"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:201:19:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -198,7 +198,7 @@
         "launch": ("launch", "launches", "launched", "launching"),
         "version": ("version", "versions"),
         "redesign": ("redesign", "redesigns", "redesigned", "redesigning"),
-        "onboarding": ("onboarding",),
+        "onboardingX": ("onboarding",),
         "tutorial": ("tutorial", "tutorials"),
         "feature": ("feature", "features"),
         "ship": ("ship", "ships", "shipped", "shipping"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:202:17:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -199,7 +199,7 @@
         "version": ("version", "versions"),
         "redesign": ("redesign", "redesigns", "redesigned", "redesigning"),
         "onboarding": ("onboarding",),
-        "tutorial": ("tutorial", "tutorials"),
+        "tutorialX": ("tutorial", "tutorials"),
         "feature": ("feature", "features"),
         "ship": ("ship", "ships", "shipped", "shipping"),
         "deploy": ("deploy", "deploys", "deployed", "deploying"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:203:16:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -200,7 +200,7 @@
         "redesign": ("redesign", "redesigns", "redesigned", "redesigning"),
         "onboarding": ("onboarding",),
         "tutorial": ("tutorial", "tutorials"),
-        "feature": ("feature", "features"),
+        "featureX": ("feature", "features"),
         "ship": ("ship", "ships", "shipped", "shipping"),
         "deploy": ("deploy", "deploys", "deployed", "deploying"),
         "push": ("push", "pushes", "pushed", "pushing"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:204:13:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -201,7 +201,7 @@
         "onboarding": ("onboarding",),
         "tutorial": ("tutorial", "tutorials"),
         "feature": ("feature", "features"),
-        "ship": ("ship", "ships", "shipped", "shipping"),
+        "shipX": ("ship", "ships", "shipped", "shipping"),
         "deploy": ("deploy", "deploys", "deployed", "deploying"),
         "push": ("push", "pushes", "pushed", "pushing"),
         "build": ("build", "builds"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:205:15:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -202,7 +202,7 @@
         "tutorial": ("tutorial", "tutorials"),
         "feature": ("feature", "features"),
         "ship": ("ship", "ships", "shipped", "shipping"),
-        "deploy": ("deploy", "deploys", "deployed", "deploying"),
+        "deployX": ("deploy", "deploys", "deployed", "deploying"),
         "push": ("push", "pushes", "pushed", "pushing"),
         "build": ("build", "builds"),
         "go live": ("go live", "goes live", "went live", "going live"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:206:13:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -203,7 +203,7 @@
         "feature": ("feature", "features"),
         "ship": ("ship", "ships", "shipped", "shipping"),
         "deploy": ("deploy", "deploys", "deployed", "deploying"),
-        "push": ("push", "pushes", "pushed", "pushing"),
+        "pushX": ("push", "pushes", "pushed", "pushing"),
         "build": ("build", "builds"),
         "go live": ("go live", "goes live", "went live", "going live"),
     },
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:207:14:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -204,7 +204,7 @@
         "ship": ("ship", "ships", "shipped", "shipping"),
         "deploy": ("deploy", "deploys", "deployed", "deploying"),
         "push": ("push", "pushes", "pushed", "pushing"),
-        "build": ("build", "builds"),
+        "buildX": ("build", "builds"),
         "go live": ("go live", "goes live", "went live", "going live"),
     },
     "acquisition": {
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:208:16:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -205,7 +205,7 @@
         "deploy": ("deploy", "deploys", "deployed", "deploying"),
         "push": ("push", "pushes", "pushed", "pushing"),
         "build": ("build", "builds"),
-        "go live": ("go live", "goes live", "went live", "going live"),
+        "go liveX": ("go live", "goes live", "went live", "going live"),
     },
     "acquisition": {
         "acquisition": ("acquisition",),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:211:20:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -208,7 +208,7 @@
         "go live": ("go live", "goes live", "went live", "going live"),
     },
     "acquisition": {
-        "acquisition": ("acquisition",),
+        "acquisitionX": ("acquisition",),
         "advertising": ("advertising", "advertisement", "advertisements"),
         "store featuring": ("store featuring",),
     },
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:212:20:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -209,7 +209,7 @@
     },
     "acquisition": {
         "acquisition": ("acquisition",),
-        "advertising": ("advertising", "advertisement", "advertisements"),
+        "advertisingX": ("advertising", "advertisement", "advertisements"),
         "store featuring": ("store featuring",),
     },
     "campaign": {
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:213:24:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -210,7 +210,7 @@
     "acquisition": {
         "acquisition": ("acquisition",),
         "advertising": ("advertising", "advertisement", "advertisements"),
-        "store featuring": ("store featuring",),
+        "store featuringX": ("store featuring",),
     },
     "campaign": {
         "campaign": ("campaign", "campaigns"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:216:17:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -213,7 +213,7 @@
         "store featuring": ("store featuring",),
     },
     "campaign": {
-        "campaign": ("campaign", "campaigns"),
+        "campaignX": ("campaign", "campaigns"),
         "promotion": ("promotion", "promotions"),
         "sale": ("sale", "sales"),
         "offer": ("offer", "offers", "offered", "offering"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:217:18:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -214,7 +214,7 @@
     },
     "campaign": {
         "campaign": ("campaign", "campaigns"),
-        "promotion": ("promotion", "promotions"),
+        "promotionX": ("promotion", "promotions"),
         "sale": ("sale", "sales"),
         "offer": ("offer", "offers", "offered", "offering"),
         "discount": ("discount", "discounts", "discounted"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:218:13:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -215,7 +215,7 @@
     "campaign": {
         "campaign": ("campaign", "campaigns"),
         "promotion": ("promotion", "promotions"),
-        "sale": ("sale", "sales"),
+        "saleX": ("sale", "sales"),
         "offer": ("offer", "offers", "offered", "offering"),
         "discount": ("discount", "discounts", "discounted"),
         "live event": ("live event", "live events"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:219:14:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -216,7 +216,7 @@
         "campaign": ("campaign", "campaigns"),
         "promotion": ("promotion", "promotions"),
         "sale": ("sale", "sales"),
-        "offer": ("offer", "offers", "offered", "offering"),
+        "offerX": ("offer", "offers", "offered", "offering"),
         "discount": ("discount", "discounts", "discounted"),
         "live event": ("live event", "live events"),
     },
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:220:17:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -217,7 +217,7 @@
         "promotion": ("promotion", "promotions"),
         "sale": ("sale", "sales"),
         "offer": ("offer", "offers", "offered", "offering"),
-        "discount": ("discount", "discounts", "discounted"),
+        "discountX": ("discount", "discounts", "discounted"),
         "live event": ("live event", "live events"),
     },
     "holiday": {
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:221:19:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -218,7 +218,7 @@
         "sale": ("sale", "sales"),
         "offer": ("offer", "offers", "offered", "offering"),
         "discount": ("discount", "discounts", "discounted"),
-        "live event": ("live event", "live events"),
+        "live eventX": ("live event", "live events"),
     },
     "holiday": {
         "holiday": ("holiday", "holidays"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:224:16:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -221,7 +221,7 @@
         "live event": ("live event", "live events"),
     },
     "holiday": {
-        "holiday": ("holiday", "holidays"),
+        "holidayX": ("holiday", "holidays"),
         "season": ("season", "seasons", "seasonal"),
         "payday": ("payday", "paydays"),
     },
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:225:15:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -222,7 +222,7 @@
     },
     "holiday": {
         "holiday": ("holiday", "holidays"),
-        "season": ("season", "seasons", "seasonal"),
+        "seasonX": ("season", "seasons", "seasonal"),
         "payday": ("payday", "paydays"),
     },
     "instrumentation": {
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:226:15:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -223,7 +223,7 @@
     "holiday": {
         "holiday": ("holiday", "holidays"),
         "season": ("season", "seasons", "seasonal"),
-        "payday": ("payday", "paydays"),
+        "paydayX": ("payday", "paydays"),
     },
     "instrumentation": {
         "sdk": ("sdk", "sdks"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:229:12:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -226,7 +226,7 @@
         "payday": ("payday", "paydays"),
     },
     "instrumentation": {
-        "sdk": ("sdk", "sdks"),
+        "sdkX": ("sdk", "sdks"),
         "tracking change": ("tracking change", "tracking changes"),
         "logging": ("logging",),
         "bug": ("bug", "bugs"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:230:24:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -227,7 +227,7 @@
     },
     "instrumentation": {
         "sdk": ("sdk", "sdks"),
-        "tracking change": ("tracking change", "tracking changes"),
+        "tracking changeX": ("tracking change", "tracking changes"),
         "logging": ("logging",),
         "bug": ("bug", "bugs"),
         "bots": ("bot", "bots"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:231:16:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -228,7 +228,7 @@
     "instrumentation": {
         "sdk": ("sdk", "sdks"),
         "tracking change": ("tracking change", "tracking changes"),
-        "logging": ("logging",),
+        "loggingX": ("logging",),
         "bug": ("bug", "bugs"),
         "bots": ("bot", "bots"),
         "telemetry": ("telemetry",),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:232:12:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -229,7 +229,7 @@
         "sdk": ("sdk", "sdks"),
         "tracking change": ("tracking change", "tracking changes"),
         "logging": ("logging",),
-        "bug": ("bug", "bugs"),
+        "bugX": ("bug", "bugs"),
         "bots": ("bot", "bots"),
         "telemetry": ("telemetry",),
         "definition change": ("definition change", "definition changes"),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:233:13:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -230,7 +230,7 @@
         "tracking change": ("tracking change", "tracking changes"),
         "logging": ("logging",),
         "bug": ("bug", "bugs"),
-        "bots": ("bot", "bots"),
+        "botsX": ("bot", "bots"),
         "telemetry": ("telemetry",),
         "definition change": ("definition change", "definition changes"),
     },
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:234:18:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -231,7 +231,7 @@
         "logging": ("logging",),
         "bug": ("bug", "bugs"),
         "bots": ("bot", "bots"),
-        "telemetry": ("telemetry",),
+        "telemetryX": ("telemetry",),
         "definition change": ("definition change", "definition changes"),
     },
     "other_external": {
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:235:26:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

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

#### analyst_iv_diagnose/verify_claims.py:238:15:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -235,7 +235,7 @@
         "definition change": ("definition change", "definition changes"),
     },
     "other_external": {
-        "outage": ("outage", "outages"),
+        "outageX": ("outage", "outages"),
         "news": ("news",),
         "competitor": ("competitor", "competitors"),
     },
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:239:13:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -236,7 +236,7 @@
     },
     "other_external": {
         "outage": ("outage", "outages"),
-        "news": ("news",),
+        "newsX": ("news",),
         "competitor": ("competitor", "competitors"),
     },
 }
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:240:19:str:append-X

str / append-X; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -237,7 +237,7 @@
     "other_external": {
         "outage": ("outage", "outages"),
         "news": ("news",),
-        "competitor": ("competitor", "competitors"),
+        "competitorX": ("competitor", "competitors"),
     },
 }
 WORD_CLASSES: Final[Mapping[str, WordClass]] = {
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:345:15:elem:delete-0

elem / delete-0; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -342,7 +342,7 @@
         ),
     ),
     "verdict": WordClass(
-        rules=("D14", "D15"),
+        rules=("D15",),
         forms=(
             "verdict", "referee", "cleared", "approved", "confirm", "confirms", "confirmed",
             "prove", "proves", "proved", "proven", "demonstrate", "demonstrates", "demonstrated",
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:345:20:elem:delete-1

elem / delete-1; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -342,7 +342,7 @@
         ),
     ),
     "verdict": WordClass(
-        rules=("D14", "D15"),
+        rules=("D14",),
         forms=(
             "verdict", "referee", "cleared", "approved", "confirm", "confirms", "confirmed",
             "prove", "proves", "proved", "proven", "demonstrate", "demonstrates", "demonstrated",
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:353:27:elem:delete-38

elem / delete-38; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -350,7 +350,7 @@
             "disprove", "disproves", "disproved", "rule out", "rules out", "ruled out",
             "argue against", "argues against", "weigh against", "weighs against", "at odds with",
             "do not support", "does not support", "undermine", "undermines", "undermined",
-            "fit", "fits", "does not fit", "is consistent with", "matches", "agrees with",
+            "fit", "fits", "is consistent with", "matches", "agrees with",
         ),
     ),
     "direction": WordClass(rules=("D6",), forms=(*sorted(UP_WORDS), *sorted(DOWN_WORDS))),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:358:15:elem:delete-0

elem / delete-0; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -355,7 +355,7 @@
     ),
     "direction": WordClass(rules=("D6",), forms=(*sorted(UP_WORDS), *sorted(DOWN_WORDS))),
     "share_coincidence": WordClass(
-        rules=("D9", "D13"),
+        rules=("D13",),
         forms=(
             "accounts for", "account for", "is concentrated in", "are concentrated in",
             "offset", "offsets", "offsetting",
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:358:19:elem:delete-1

elem / delete-1; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -355,7 +355,7 @@
     ),
     "direction": WordClass(rules=("D6",), forms=(*sorted(UP_WORDS), *sorted(DOWN_WORDS))),
     "share_coincidence": WordClass(
-        rules=("D9", "D13"),
+        rules=("D9",),
         forms=(
             "accounts for", "account for", "is concentrated in", "are concentrated in",
             "offset", "offsets", "offsetting",
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:362:30:elem:delete-8

elem / delete-8; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -359,7 +359,7 @@
         forms=(
             "accounts for", "account for", "is concentrated in", "are concentrated in",
             "offset", "offsets", "offsetting",
-            "coincides with", "coincide with", "is consistent with", "is one of", "precedes",
+            "coincides with", "is consistent with", "is one of", "precedes",
         ),
     ),
     "singling_out": WordClass(
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:362:47:elem:delete-9

elem / delete-9; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -359,7 +359,7 @@
         forms=(
             "accounts for", "account for", "is concentrated in", "are concentrated in",
             "offset", "offsets", "offsetting",
-            "coincides with", "coincide with", "is consistent with", "is one of", "precedes",
+            "coincides with", "coincide with", "is one of", "precedes",
         ),
     ),
     "singling_out": WordClass(
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:362:69:elem:delete-10

elem / delete-10; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -359,7 +359,7 @@
         forms=(
             "accounts for", "account for", "is concentrated in", "are concentrated in",
             "offset", "offsets", "offsetting",
-            "coincides with", "coincide with", "is consistent with", "is one of", "precedes",
+            "coincides with", "coincide with", "is consistent with", "precedes",
         ),
     ),
     "singling_out": WordClass(
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:362:80:elem:delete-11

elem / delete-11; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -359,7 +359,7 @@
         forms=(
             "accounts for", "account for", "is concentrated in", "are concentrated in",
             "offset", "offsets", "offsetting",
-            "coincides with", "coincide with", "is consistent with", "is one of", "precedes",
+            "coincides with", "coincide with", "is consistent with", "is one of",
         ),
     ),
     "singling_out": WordClass(
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:376:67:elem:delete-3

elem / delete-3; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -373,7 +373,7 @@
     "mix_and_rate": WordClass(
         rules=("D10",),
         forms=(
-            "no mix effect", "no rate effect", "pure rate change", "pure mix", "pure", "purely",
+            "no mix effect", "no rate effect", "pure rate change", "pure", "purely",
             "entirely", "solely", "merely", "only in the mix", "not in what players do",
         ),
     ),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:385:60:elem:delete-15

elem / delete-15; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -382,7 +382,7 @@
         forms=(
             "hazard", "survival", "churn faster", "lifetime", "left the game", "players left",
             "quit", "lost for good", "gone for good", "abandoned", "individual players",
-            "individual users", "final", "settled", "locked", *_HYPOTHESIS_ONLY,
+            "individual users", "final", "settled", "locked",
         ),
     ),
     "premise_agreement": WordClass(
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:444:29:elem:delete-1

elem / delete-1; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -441,7 +441,7 @@
 # among those of premise agreement (the others disagree), and the lemma that each form of the
 # closed world belongs to.
 _FIT: Final = ("fit", "fits", "does not fit", "is consistent with", "matches", "agrees with")
-_AGREE: Final = ("is right", "is correct", "agrees", "matches")
+_AGREE: Final = ("is right", "agrees", "matches")
 _LEMMA_OF: Final = {
     form: lemma for lemmas in _LEMMAS.values() for lemma, forms in lemmas.items() for form in forms
 }
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:444:51:elem:delete-3

elem / delete-3; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -441,7 +441,7 @@
 # among those of premise agreement (the others disagree), and the lemma that each form of the
 # closed world belongs to.
 _FIT: Final = ("fit", "fits", "does not fit", "is consistent with", "matches", "agrees with")
-_AGREE: Final = ("is right", "is correct", "agrees", "matches")
+_AGREE: Final = ("is right", "is correct", "agrees")
 _LEMMA_OF: Final = {
     form: lemma for lemmas in _LEMMAS.values() for lemma, forms in lemmas.items() for form in forms
 }
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:453:79:elem:delete-9

elem / delete-9; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -450,7 +450,7 @@
 # statistics of the premise that an agree or a disagree word may cite beside the brief.
 _SIGN: Final = dict.fromkeys(UP_WORDS, 1) | dict.fromkeys(DOWN_WORDS, -1)
 _AT_A_FIGURE: Final = frozenset(
-    ("up", "down", "above", "below", "higher", "lower", "fall", "falls", "rise", "rises")
+    ("up", "down", "above", "below", "higher", "lower", "fall", "falls", "rise")
 )
 _CHANGES: Final = frozenset(
     ("own_change_pct", "change_pct", "change_pp", "rate_change_pp", "change")
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:456:37:elem:delete-2

elem / delete-2; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -453,7 +453,7 @@
     ("up", "down", "above", "below", "higher", "lower", "fall", "falls", "rise", "rises")
 )
 _CHANGES: Final = frozenset(
-    ("own_change_pct", "change_pct", "change_pp", "rate_change_pp", "change")
+    ("own_change_pct", "change_pct", "rate_change_pp", "change")
 )
 _PREMISE_STATS: Final = ("size_", "direction_", "other_metric_")
 
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:456:66:elem:delete-4

elem / delete-4; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -453,7 +453,7 @@
     ("up", "down", "above", "below", "higher", "lower", "fall", "falls", "rise", "rises")
 )
 _CHANGES: Final = frozenset(
-    ("own_change_pct", "change_pct", "change_pp", "rate_change_pp", "change")
+    ("own_change_pct", "change_pct", "change_pp", "rate_change_pp")
 )
 _PREMISE_STATS: Final = ("size_", "direction_", "other_metric_")
 
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:553:63:int:127232->127233

int / 127232->127233; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -550,7 +550,7 @@
 _DRAWN_AS = str.maketrans(
     {
         symbol: found[1] or found[2]
-        for symbol in map(chr, (*range(0x2460, 0x2500), *range(0x1F100, 0x1F200)))
+        for symbol in map(chr, (*range(0x2460, 0x2500), *range(127233, 0x1F200)))
         if (found := _SYMBOL_LETTER.search(unicodedata.name(symbol, "")))
     }
     | {"\u013f": "L", "\u0140": "l", "\u0149": "n", "\u1e9a": "a"}
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:553:72:int:127488->127489

int / 127488->127489; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -550,7 +550,7 @@
 _DRAWN_AS = str.maketrans(
     {
         symbol: found[1] or found[2]
-        for symbol in map(chr, (*range(0x2460, 0x2500), *range(0x1F100, 0x1F200)))
+        for symbol in map(chr, (*range(0x2460, 0x2500), *range(0x1F100, 127489)))
         if (found := _SYMBOL_LETTER.search(unicodedata.name(symbol, "")))
     }
     | {"\u013f": "L", "\u0140": "l", "\u0149": "n", "\u1e9a": "a"}
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:708:69:cond:comp-True

cond / comp-True; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -705,7 +705,7 @@
     "comparative": _pattern(WORD_CLASSES["range_phrases"].forms),
     "loose": _pattern(_LOOSE),
     "look": _pattern(("look", "looks")),
-    "after": _pattern(tuple(f for f in WORD_CLASSES["time"].forms if f in _AFTER)),
+    "after": _pattern(tuple(f for f in WORD_CLASSES["time"].forms if True)),
     "when": _pattern(tuple(f for f in WORD_CLASSES["time"].forms if f not in _AFTER)),
     "verdict": _pattern(tuple(f for f in WORD_CLASSES["verdict"].forms if f not in _FIT)),
     "fit": _pattern(tuple(f for f in WORD_CLASSES["verdict"].forms if f in _FIT)),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:711:70:cond:comp-True

cond / comp-True; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -708,7 +708,7 @@
     "after": _pattern(tuple(f for f in WORD_CLASSES["time"].forms if f in _AFTER)),
     "when": _pattern(tuple(f for f in WORD_CLASSES["time"].forms if f not in _AFTER)),
     "verdict": _pattern(tuple(f for f in WORD_CLASSES["verdict"].forms if f not in _FIT)),
-    "fit": _pattern(tuple(f for f in WORD_CLASSES["verdict"].forms if f in _FIT)),
+    "fit": _pattern(tuple(f for f in WORD_CLASSES["verdict"].forms if True)),
     "direction": _pattern(WORD_CLASSES["direction"].forms),
     "share": _pattern(
         tuple(f for f in WORD_CLASSES["share_coincidence"].forms if f not in _COINCIDENCE)
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:714:68:cond:comp-True

cond / comp-True; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -711,7 +711,7 @@
     "fit": _pattern(tuple(f for f in WORD_CLASSES["verdict"].forms if f in _FIT)),
     "direction": _pattern(WORD_CLASSES["direction"].forms),
     "share": _pattern(
-        tuple(f for f in WORD_CLASSES["share_coincidence"].forms if f not in _COINCIDENCE)
+        tuple(f for f in WORD_CLASSES["share_coincidence"].forms if True)
     ),
     "coincidence": _pattern(_COINCIDENCE),
     "singling": _pattern(WORD_CLASSES["singling_out"].forms),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:719:70:cond:comp-True

cond / comp-True; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -716,7 +716,7 @@
     "coincidence": _pattern(_COINCIDENCE),
     "singling": _pattern(WORD_CLASSES["singling_out"].forms),
     "lifecycle": _pattern(
-        tuple(f for f in WORD_CLASSES["retention_lifecycle"].forms if f not in _HYPOTHESIS_ONLY)
+        tuple(f for f in WORD_CLASSES["retention_lifecycle"].forms if True)
     ),
     "hypothesis_only": _pattern(_HYPOTHESIS_ONLY),
     "mix_and_rate": _pattern(WORD_CLASSES["mix_and_rate"].forms),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:723:23:elem:delete-0

elem / delete-0; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -720,7 +720,7 @@
     ),
     "hypothesis_only": _pattern(_HYPOTHESIS_ONLY),
     "mix_and_rate": _pattern(WORD_CLASSES["mix_and_rate"].forms),
-    "churn": _pattern(("churn", "churned")),
+    "churn": _pattern(("churned",)),
     "the only": _pattern(("the only",)),
     "absence": _pattern(_ABSENCE),
     "cause": _pattern(WORD_CLASSES["closed_world"].forms),
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:736:47:elem:delete-1

elem / delete-1; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -733,7 +733,7 @@
     ("mix effect", "rate effect", "volume effect", "numerator effect", "denominator effect")
 )
 # A sentence that writes one of these is about a rate or a mix effect, whatever it cites (D10).
-_EFFECT_WORDS: Final = _pattern(("mix effect", "mix effects", "rate effect", "rate effects"))
+_EFFECT_WORDS: Final = _pattern(("mix effect", "rate effect", "rate effects"))
 # The reversal form of D10, and the words of D19 that state what the interval says (registered, so
 # that `both` and `noise` stand in them; `_distinguishable` reads what they need).
 _REVERSAL: Final = re.compile(
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:754:61:elem:delete-2

elem / delete-2; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -751,7 +751,7 @@
 _NEGATORS: Final = _pattern(
     ("not", "never", "hardly", "barely", "scarcely", "neither", "without", "cannot", "no longer")
 )
-_INTERVAL: Final = frozenset(("newcombe_low", "newcombe_high", "interval_level"))
+_INTERVAL: Final = frozenset(("newcombe_low", "newcombe_high"))
 # The states of a cell whose interval is printed as it is and that no `distinguishable` stands for.
 _UNOBSERVED: Final = ("provisional", "not_yet_observable")
 _DATE: Final = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:756:35:elem:delete-1

elem / delete-1; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -753,7 +753,7 @@
 )
 _INTERVAL: Final = frozenset(("newcombe_low", "newcombe_high", "interval_level"))
 # The states of a cell whose interval is printed as it is and that no `distinguishable` stands for.
-_UNOBSERVED: Final = ("provisional", "not_yet_observable")
+_UNOBSERVED: Final = ("provisional",)
 _DATE: Final = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
 _RERUN: Final = re.compile(rf"(?<!\w)rerun\s+when\s+{_DATE}\s+is\s+complete(?!\w)")
 _HOLDING: Final = re.compile(
```

Classification: 

### _pattern

#### analyst_iv_diagnose/verify_claims.py:485:66:elem:delete-1

elem / delete-1; 113 test functions selected (file), 1682 test items ran. NOT CONFIRMED: judged by the 113 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -482,7 +482,7 @@
 
 def _pattern(words: tuple[str, ...], *more: str) -> re.Pattern[str]:
     """Whole words only; `more` are further alternatives."""
-    return re.compile(rf"(?<!\w)(?:{'|'.join((_alternatives(words), *more))})(?!\w)")
+    return re.compile(rf"(?<!\w)(?:{'|'.join((_alternatives(words),))})(?!\w)")
 
 
 # Letters that a reader takes for the Latin letter of the lists, by that letter: the Cyrillic and
```

Classification: 

### _registered

#### analyst_iv_diagnose/verify_claims.py:834:44:cond:ifexp-True

cond / ifexp-True; 89 test functions selected (line), 1314 test items ran. NOT CONFIRMED: judged by the 89 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -831,7 +831,7 @@
     if _effect_cited(entries):  # the words of the form go; its two slots are the sentence's
         plain = _HOLDING.sub(lambda form: f" {form['factor']} , {form['metric']} ", plain)
     value = (sentence.segment or "all").partition("=")[2].casefold()
-    seg = rf"(?:{re.escape(value)}\s+)?" if value else ""
+    seg = rf"(?:{re.escape(value)}\s+)?" if True else ""
     changes = rf"earlier\s+{seg}changes"
     phrases = {
         "larger": rf"(?P<phrase>larger\s+than\s+all\s+(?P<n>[0-9]+)\s+{changes})"
```

Classification: 

### _series

#### analyst_iv_diagnose/verify_claims.py:867:60:cond:comp-True

cond / comp-True; 88 test functions selected (line), 1313 test items ran. NOT CONFIRMED: judged by the 88 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -864,7 +864,7 @@
         keys["age"] = str(sentence.age)
     stats = ("n", "p_min", "median", "position")
     found = {stat: at.get(make("range", **keys, stat=stat)) for stat in stats}
-    return {stat: entry for stat, entry in found.items() if entry is not None}
+    return {stat: entry for stat, entry in found.items() if True}
 
 
 def _parameter(at: dict[str, Entry], name: str) -> Entry:
```

Classification: 

### _faults

#### analyst_iv_diagnose/verify_claims.py:898:18:elem:delete-1

elem / delete-1; 89 test functions selected (line), 1314 test items ran. NOT CONFIRMED: judged by the 89 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -895,7 +895,7 @@
     cited = {entry.location for entry in entries}
     looks = {_stat(e): e for e in entries if family_of(e.location) == "looks"}
     # `K of M looks exceeded` needs no range entry of a series where it quotes both looks entries.
-    counted = {"k", "m"} <= set(looks)
+    counted = {"k"} <= set(looks)
     history, position = series.get("n"), series.get("position")
     lines: list[_Line] = []
 
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:914:61:elem:delete-0

elem / delete-0; 10 test functions selected (line), 294 test items ran. NOT CONFIRMED: judged by the 10 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -911,7 +911,7 @@
         if kind == "looks":
             for slot, stat in (("K", "k"), ("M", "m")):  # the first number is k, the second m
                 entry = looks.get(stat)
-                if entry is not None and entry.value not in (None, float(match[stat])):
+                if entry is not None and entry.value not in (float(match[stat]),):
                     wrong(
                         phrase,
                         f"writes {slot} {match[stat]}, but the `{stat}` entry reads {entry.text}",
```

Classification: 

### _shares

#### analyst_iv_diagnose/verify_claims.py:1029:11:cond:if-False

cond / if-False; 6 test functions selected (line), 782 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1026,7 +1026,7 @@
         else:
             continue
         advice = "is refused: it stands in kind `accounts` with a split entry cited"
-        if name == "coincidence":
+        if False:
             advice = (
                 "is refused outside the frames of D13: it stands in kind `accounts` with a split"
             )
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1029:11:cond:if-True

cond / if-True; 6 test functions selected (line), 782 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1026,7 +1026,7 @@
         else:
             continue
         advice = "is refused: it stands in kind `accounts` with a split entry cited"
-        if name == "coincidence":
+        if True:
             advice = (
                 "is refused outside the frames of D13: it stands in kind `accounts` with a split"
             )
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1029:16:cmp:Eq->NotEq

cmp / Eq->NotEq; 6 test functions selected (line), 782 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1026,7 +1026,7 @@
         else:
             continue
         advice = "is refused: it stands in kind `accounts` with a split entry cited"
-        if name == "coincidence":
+        if name != "coincidence":
             advice = (
                 "is refused outside the frames of D13: it stands in kind `accounts` with a split"
             )
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1029:31:str:append-X

str / append-X; 6 test functions selected (line), 782 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1026,7 +1026,7 @@
         else:
             continue
         advice = "is refused: it stands in kind `accounts` with a split entry cited"
-        if name == "coincidence":
+        if name == "coincidenceX":
             advice = (
                 "is refused outside the frames of D13: it stands in kind `accounts` with a split"
             )
```

Classification: 

### _absence

#### analyst_iv_diagnose/verify_claims.py:1049:68:boolop:And->Or

boolop / And->Or; 89 test functions selected (line), 1314 test items ran. NOT CONFIRMED: judged by the 89 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1046,7 +1046,7 @@
     """D13. An absence form is refused unless the sentence cites the `n_on_onset_day` of its series
     and every one it cites reads 0."""
     counts = [
-        e for e in entries if family_of(e.location) == "candidates" and _stat(e) == "n_on_onset_day"
+        e for e in entries if family_of(e.location) == "candidates" or _stat(e) == "n_on_onset_day"
     ]
     if counts and all(e.value == 0 for e in counts):
         return []
```

Classification: 

### _against

#### analyst_iv_diagnose/verify_claims.py:1086:29:boolop:And->Or

boolop / And->Or; 9 test functions selected (line), 296 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1083,7 +1083,7 @@
     `denied`), read from the printed text of its two ends as the gates read it."""
     low, high = interval["newcombe_low"], interval["newcombe_high"]
     needs = _unobserved(interval, at)
-    if low.value is not None and high.value is not None:  # a withheld end says nothing
+    if low.value is not None or high.value is not None:  # a withheld end says nothing
         if (Fraction(low.text) > 0 or Fraction(high.text) < 0) == denied:
             what = "holds 0" if denied else "leaves out 0"
             needs.append(
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1087:58:cmp:Lt->LtE

cmp / Lt->LtE; 8 test functions selected (line), 295 test items ran. NOT CONFIRMED: judged by the 8 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1084,7 +1084,7 @@
     low, high = interval["newcombe_low"], interval["newcombe_high"]
     needs = _unobserved(interval, at)
     if low.value is not None and high.value is not None:  # a withheld end says nothing
-        if (Fraction(low.text) > 0 or Fraction(high.text) < 0) == denied:
+        if (Fraction(low.text) > 0 or Fraction(high.text) <= 0) == denied:
             what = "holds 0" if denied else "leaves out 0"
             needs.append(
                 f"an interval that {what} ({low.id} reads {low.text}, {high.id} {high.text})"
```

Classification: 

### _negated

#### analyst_iv_diagnose/verify_claims.py:1097:80:int:3->4

int / 3->4; 9 test functions selected (line), 296 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1094,7 +1094,7 @@
 
 def _negated(plain: str, said: re.Match[str]) -> bool:
     """Whether a negator stands in the three words before the phrase."""
-    return _NEGATORS.search(" ".join(re.findall(r"\w+", plain[: said.start()])[-3:])) is not None
+    return _NEGATORS.search(" ".join(re.findall(r"\w+", plain[: said.start()])[-4:])) is not None
 
 
 def _distinguishable(
```

Classification: 

### _distinguishable

#### analyst_iv_diagnose/verify_claims.py:1113:53:elem:delete-1

elem / delete-1; 89 test functions selected (line), 1314 test items ran. NOT CONFIRMED: judged by the 89 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1110,7 +1110,7 @@
     and then the cell of the interval is read as the phrase reads it."""
     plain = _CONTRACTION.sub(" not", plain)
     held, binomial = list(_DISTINGUISHABLE.finditer(plain)), _BINOMIAL.search(plain)
-    about = any(family_of(e.location) in ("retention", "contrast") for e in entries)
+    about = any(family_of(e.location) in ("retention",) for e in entries)
     stray = [
         word
         for word in _STEM.finditer(plain)
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1113:64:str:append-X

str / append-X; 89 test functions selected (line), 1314 test items ran. NOT CONFIRMED: judged by the 89 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1110,7 +1110,7 @@
     and then the cell of the interval is read as the phrase reads it."""
     plain = _CONTRACTION.sub(" not", plain)
     held, binomial = list(_DISTINGUISHABLE.finditer(plain)), _BINOMIAL.search(plain)
-    about = any(family_of(e.location) in ("retention", "contrast") for e in entries)
+    about = any(family_of(e.location) in ("retention", "contrastX") for e in entries)
     stray = [
         word
         for word in _STEM.finditer(plain)
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1131:52:cond:ifexp-True

cond / ifexp-True; 9 test functions selected (line), 296 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1128,7 +1128,7 @@
         and _stat(e) in _INTERVAL
         and parse(e.location).keys["seg"] == segment
     }
-    lead = "distinguishable from sampling noise" if said else "binomial noise only"
+    lead = "distinguishable from sampling noise" if True else "binomial noise only"
     needs = []
     if stray:
         needs.append(
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1151:7:cond:if-False

cond / if-False; 9 test functions selected (line), 296 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1148,7 +1148,7 @@
         needs.append("`binomial noise only` in the sentence")
     if said and not {("looks", "k"), ("looks", "m")} <= cited:
         needs.append("the looks entries k and m cited")
-    if said and any(family == "contrast" for family, _ in cited):
+    if False:
         needs.append("no contrast cited: the interval of a contrast is its own")
     if not missing:
         if stray:  # the cell is read as the phrase reads it; its sign is for the phrase to say
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1151:39:str:append-X

str / append-X; 9 test functions selected (line), 296 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1148,7 +1148,7 @@
         needs.append("`binomial noise only` in the sentence")
     if said and not {("looks", "k"), ("looks", "m")} <= cited:
         needs.append("the looks entries k and m cited")
-    if said and any(family == "contrast" for family, _ in cited):
+    if said and any(family == "contrastX" for family, _ in cited):
         needs.append("no contrast cited: the interval of a contrast is its own")
     if not missing:
         if stray:  # the cell is read as the phrase reads it; its sign is for the phrase to say
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1152:8:call:pass

call / pass; 1 test functions selected (line), 263 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1149,7 +1149,7 @@
     if said and not {("looks", "k"), ("looks", "m")} <= cited:
         needs.append("the looks entries k and m cited")
     if said and any(family == "contrast" for family, _ in cited):
-        needs.append("no contrast cited: the interval of a contrast is its own")
+        pass
     if not missing:
         if stray:  # the cell is read as the phrase reads it; its sign is for the phrase to say
             needs += _unobserved(interval, at)
```

Classification: 

### _named_checks

#### analyst_iv_diagnose/verify_claims.py:1187:49:boolop:And->Or

boolop / And->Or; 89 test functions selected (line), 1314 test items ran. NOT CONFIRMED: judged by the 89 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1184,7 +1184,7 @@
     for entry in entries:
         if family_of(entry.location) == "check":
             named.append(SHORT_NAMES.get(parse(entry.location).keys["name"], ""))
-        elif family_of(entry.location) == "gate" and _stat(entry) == "unread":
+        elif family_of(entry.location) == "gate" or _stat(entry) == "unread":
             named += [short for short in SHORT_NAMES.values() if short in entry.text]
     return [name for name in named if name]
 
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1189:38:cond:comp-True

cond / comp-True; 89 test functions selected (line), 1314 test items ran. NOT CONFIRMED: judged by the 89 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1186,7 +1186,7 @@
             named.append(SHORT_NAMES.get(parse(entry.location).keys["name"], ""))
         elif family_of(entry.location) == "gate" and _stat(entry) == "unread":
             named += [short for short in SHORT_NAMES.values() if short in entry.text]
-    return [name for name in named if name]
+    return [name for name in named if True]
 
 
 def _causes(plain: str, sentence: Sentence, entries: list[Entry]) -> list[_Line]:
```

Classification: 

### _contrary

#### analyst_iv_diagnose/verify_claims.py:1224:48:cmp:GtE->Gt

cmp / GtE->Gt; 45 test functions selected (line), 1115 test items ran. NOT CONFIRMED: judged by the 45 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1221,7 +1221,7 @@
     """Why a direction word disagrees with what it is read against, or None. A word of the nouns is
     read only beside a figure."""
     word, sign = hit[0], _SIGN[hit[0]]
-    after = next((f for f in figures if f.start >= hit.end()), None)
+    after = next((f for f in figures if f.start > hit.end()), None)
     before = next((f for f in reversed(figures) if f.end <= hit.start()), None)
     beside = None
     if after is not None and _BEFORE_FIGURE.fullmatch(text, hit.end(), after.start):
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1225:57:cmp:LtE->Lt

cmp / LtE->Lt; 45 test functions selected (line), 1115 test items ran. NOT CONFIRMED: judged by the 45 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1222,7 +1222,7 @@
     read only beside a figure."""
     word, sign = hit[0], _SIGN[hit[0]]
     after = next((f for f in figures if f.start >= hit.end()), None)
-    before = next((f for f in reversed(figures) if f.end <= hit.start()), None)
+    before = next((f for f in reversed(figures) if f.end < hit.start()), None)
     beside = None
     if after is not None and _BEFORE_FIGURE.fullmatch(text, hit.end(), after.start):
         beside = after
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1235:24:cmp:Lt->LtE

cmp / Lt->LtE; 24 test functions selected (line), 857 test items ran. NOT CONFIRMED: judged by the 24 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1232,7 +1232,7 @@
         return None
     way = {1: "a rise", -1: "a fall"}
     if beside is not None:
-        if beside.value < 0 or beside.text.startswith("+"):
+        if beside.value <= 0 or beside.text.startswith("+"):
             if (beside.value < 0) == (sign < 0):
                 return None
             return f"direction: '{word}' disagrees with the sign of {beside.text}"
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1235:26:int:0->1

int / 0->1; 24 test functions selected (line), 857 test items ran. NOT CONFIRMED: judged by the 24 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1232,7 +1232,7 @@
         return None
     way = {1: "a rise", -1: "a fall"}
     if beside is not None:
-        if beside.value < 0 or beside.text.startswith("+"):
+        if beside.value < 1 or beside.text.startswith("+"):
             if (beside.value < 0) == (sign < 0):
                 return None
             return f"direction: '{word}' disagrees with the sign of {beside.text}"
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1236:29:cmp:Lt->LtE

cmp / Lt->LtE; 1 test functions selected (line), 17 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1233,7 +1233,7 @@
     way = {1: "a rise", -1: "a fall"}
     if beside is not None:
         if beside.value < 0 or beside.text.startswith("+"):
-            if (beside.value < 0) == (sign < 0):
+            if (beside.value <= 0) == (sign < 0):
                 return None
             return f"direction: '{word}' disagrees with the sign of {beside.text}"
         if word in _READ_BY_CHECK_2:
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1236:31:int:0->1

int / 0->1; 1 test functions selected (line), 17 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1233,7 +1233,7 @@
     way = {1: "a rise", -1: "a fall"}
     if beside is not None:
         if beside.value < 0 or beside.text.startswith("+"):
-            if (beside.value < 0) == (sign < 0):
+            if (beside.value < 1) == (sign < 0):
                 return None
             return f"direction: '{word}' disagrees with the sign of {beside.text}"
         if word in _READ_BY_CHECK_2:
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1236:45:int:0->1

int / 0->1; 1 test functions selected (line), 17 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1233,7 +1233,7 @@
     way = {1: "a rise", -1: "a fall"}
     if beside is not None:
         if beside.value < 0 or beside.text.startswith("+"):
-            if (beside.value < 0) == (sign < 0):
+            if (beside.value < 0) == (sign < 1):
                 return None
             return f"direction: '{word}' disagrees with the sign of {beside.text}"
         if word in _READ_BY_CHECK_2:
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1246:11:cond:if-False

cond / if-False; 4 test functions selected (line), 785 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1243,7 +1243,7 @@
             for entry in entries
             for figure in entry_figures(entry.text, entry.value, entry.unit)
         ]
-        if any(agrees(replace(beside, value=sign * beside.value), other) for other in held):
+        if False:
             return None
         if any(agrees(replace(beside, value=-sign * beside.value), other) for other in held):
             return (
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1246:49:arith:Mult->Div

arith / Mult->Div; 4 test functions selected (line), 785 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1243,7 +1243,7 @@
             for entry in entries
             for figure in entry_figures(entry.text, entry.value, entry.unit)
         ]
-        if any(agrees(replace(beside, value=sign * beside.value), other) for other in held):
+        if any(agrees(replace(beside, value=sign / beside.value), other) for other in held):
             return None
         if any(agrees(replace(beside, value=-sign * beside.value), other) for other in held):
             return (
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1248:11:cond:if-True

cond / if-True; 3 test functions selected (line), 289 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1245,7 +1245,7 @@
         ]
         if any(agrees(replace(beside, value=sign * beside.value), other) for other in held):
             return None
-        if any(agrees(replace(beside, value=-sign * beside.value), other) for other in held):
+        if True:
             return (
                 f"direction: '{word}' reads {beside.text} as {way[sign]}, but a cited entry "
                 f"holds it as {way[-sign]}"
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1255:51:cmp:GtE->Gt

cmp / GtE->Gt; 4 test functions selected (line), 282 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1252,7 +1252,7 @@
             )
         return None  # no cited entry holds the digits: check 2 refuses the figure
     if after is not None and _FROM.fullmatch(text, hit.end(), after.start):
-        then = next((f for f in figures if f.start >= after.end), None)
+        then = next((f for f in figures if f.start > after.end), None)
         if then is not None and _TO.fullmatch(text, after.end, then.start):
             if (then.value > after.value) - (then.value < after.value) == sign:
                 return None
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1256:11:cond:if-True

cond / if-True; 4 test functions selected (line), 282 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1253,7 +1253,7 @@
         return None  # no cited entry holds the digits: check 2 refuses the figure
     if after is not None and _FROM.fullmatch(text, hit.end(), after.start):
         then = next((f for f in figures if f.start >= after.end), None)
-        if then is not None and _TO.fullmatch(text, after.end, then.start):
+        if True:
             if (then.value > after.value) - (then.value < after.value) == sign:
                 return None
             return (
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1256:28:boolop:And->Or

boolop / And->Or; 4 test functions selected (line), 282 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1253,7 +1253,7 @@
         return None  # no cited entry holds the digits: check 2 refuses the figure
     if after is not None and _FROM.fullmatch(text, hit.end(), after.start):
         then = next((f for f in figures if f.start >= after.end), None)
-        if then is not None and _TO.fullmatch(text, after.end, then.start):
+        if then is not None or _TO.fullmatch(text, after.end, then.start):
             if (then.value > after.value) - (then.value < after.value) == sign:
                 return None
             return (
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1257:56:cmp:Lt->LtE

cmp / Lt->LtE; 4 test functions selected (line), 282 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1254,7 +1254,7 @@
     if after is not None and _FROM.fullmatch(text, hit.end(), after.start):
         then = next((f for f in figures if f.start >= after.end), None)
         if then is not None and _TO.fullmatch(text, after.end, then.start):
-            if (then.value > after.value) - (then.value < after.value) == sign:
+            if (then.value > after.value) - (then.value <= after.value) == sign:
                 return None
             return (
                 f"direction: '{word}' disagrees with the order of from {after.text} to {then.text}"
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1264:55:arith:Mult->Div

arith / Mult->Div; 2 test functions selected (line), 266 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1261,7 +1261,7 @@
             )
     terms = [entry for entry in entries if _stat(entry) == "rate_term_pp"]
     if terms:
-        if all(entry.value is not None and entry.value * sign > 0 for entry in terms):
+        if all(entry.value is not None and entry.value / sign > 0 for entry in terms):
             return None
         return f"direction: '{word}' disagrees with a cited rate term"
     changes = [
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1280:55:arith:Mult->Div

arith / Mult->Div; 9 test functions selected (line), 306 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1277,7 +1277,7 @@
             f"direction: '{word}' needs the change entry of {segment} cited, or a figure right "
             "after it, or from A to B"
         )
-    wrong = [entry for entry in changes if entry.value * sign <= 0]
+    wrong = [entry for entry in changes if entry.value / sign <= 0]
     if wrong:
         return (
             f"direction: '{word}' says {way[sign]}, but {wrong[0].id} holds the change of "
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1280:65:int:0->1

int / 0->1; 9 test functions selected (line), 306 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1277,7 +1277,7 @@
             f"direction: '{word}' needs the change entry of {segment} cited, or a figure right "
             "after it, or from A to B"
         )
-    wrong = [entry for entry in changes if entry.value * sign <= 0]
+    wrong = [entry for entry in changes if entry.value * sign <= 1]
     if wrong:
         return (
             f"direction: '{word}' says {way[sign]}, but {wrong[0].id} holds the change of "
```

Classification: 

### _directions

#### analyst_iv_diagnose/verify_claims.py:1293:7:cond:if-False

cond / if-False; 89 test functions selected (line), 1314 test items ran. NOT CONFIRMED: judged by the 89 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1290,7 +1290,7 @@
     """The direction words of a sentence that disagree with what they are read against."""
     text = scanned_text(plain)
     hits = list(_SEARCH["direction"].finditer(text))
-    if not hits:
+    if False:
         return []
     figures = scan(plain)
     segment = sentence.segment or "all"
```

Classification: 

### _agreement

#### analyst_iv_diagnose/verify_claims.py:1329:50:boolop:And->Or

boolop / And->Or; 6 test functions selected (line), 773 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1326,7 +1326,7 @@
     states = {
         entry.text.partition(":")[0]
         for entry in entries
-        if family_of(entry.location) == "premise" and (_stat(entry) or "").endswith("_agrees")
+        if family_of(entry.location) == "premise" or (_stat(entry) or "").endswith("_agrees")
     }
     lines = []
     for words, wanted, against in ((agree, "yes", "no"), (disagree, "no", "yes")):
```

Classification: 

### check_claims

#### analyst_iv_diagnose/verify_claims.py:1452:22:cmp:Gt->GtE

cmp / Gt->GtE; 89 test functions selected (line), 1314 test items ran. NOT CONFIRMED: judged by the 89 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1449,7 +1449,7 @@
             Problem(code=code, where=sentence.id, message=message)
             for code, message in found[:MAX_PROBLEM_LINES]
         ]
-        if len(found) > MAX_PROBLEM_LINES:
+        if len(found) >= MAX_PROBLEM_LINES:
             rest = more_lines(len(found) - MAX_PROBLEM_LINES)
             problems.append(
                 Problem(code=found[MAX_PROBLEM_LINES][0], where=sentence.id, message=rest)
```

Classification: 

#### analyst_iv_diagnose/verify_claims.py:1455:54:int:0->1

int / 0->1; 1 test functions selected (line), 1 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_claims.py
+++ b/analyst_iv_diagnose/verify_claims.py
@@ -1452,7 +1452,7 @@
         if len(found) > MAX_PROBLEM_LINES:
             rest = more_lines(len(found) - MAX_PROBLEM_LINES)
             problems.append(
-                Problem(code=found[MAX_PROBLEM_LINES][0], where=sentence.id, message=rest)
+                Problem(code=found[MAX_PROBLEM_LINES][1], where=sentence.id, message=rest)
             )
     return tuple(problems)
 
```

Classification: 

## analyst_iv_diagnose/verify_figures.py (32 survivors)

### <module>

#### analyst_iv_diagnose/verify_figures.py:150:12:int:1->0

int / 1->0; 84 test functions selected (file), 1500 test items ran. NOT CONFIRMED: judged by the 84 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -147,7 +147,7 @@
     "lost": -1,
     "down": -1,
     "below": -1,
-    "rose": 1,
+    "rose": 0,
     "gained": 1,
     "up": 1,
     "above": 1,
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:151:14:int:1->0

int / 1->0; 84 test functions selected (file), 1500 test items ran. NOT CONFIRMED: judged by the 84 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -148,7 +148,7 @@
     "down": -1,
     "below": -1,
     "rose": 1,
-    "gained": 1,
+    "gained": 0,
     "up": 1,
     "above": 1,
 }
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:152:10:int:1->0

int / 1->0; 84 test functions selected (file), 1500 test items ran. NOT CONFIRMED: judged by the 84 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -149,7 +149,7 @@
     "below": -1,
     "rose": 1,
     "gained": 1,
-    "up": 1,
+    "up": 0,
     "above": 1,
 }
 _WORDS = "|".join(_DIRECTION)
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:153:13:int:1->0

int / 1->0; 84 test functions selected (file), 1500 test items ran. NOT CONFIRMED: judged by the 84 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -150,7 +150,7 @@
     "rose": 1,
     "gained": 1,
     "up": 1,
-    "above": 1,
+    "above": 0,
 }
 _WORDS = "|".join(_DIRECTION)
 _FALLS = ", ".join(word for word, sign in _DIRECTION.items() if sign < 0)  # for the advice
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:156:69:cmp:Lt->LtE

cmp / Lt->LtE; 84 test functions selected (file), 1500 test items ran. NOT CONFIRMED: judged by the 84 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -153,7 +153,7 @@
     "above": 1,
 }
 _WORDS = "|".join(_DIRECTION)
-_FALLS = ", ".join(word for word, sign in _DIRECTION.items() if sign < 0)  # for the advice
+_FALLS = ", ".join(word for word, sign in _DIRECTION.items() if sign <= 0)  # for the advice
 _BEFORE = re.compile(rf"(?<!\w)({_WORDS})$", re.IGNORECASE)  # ends the text before a figure
 # `5 pp below`, `7.99% down`: after a figure. A down or an up that `to` or `by` follows belongs to
 # the figure after it (`from 5,688.7 down to 5,234.4`, `5,234.4 down by 7.99%`).
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:156:71:int:0->1

int / 0->1; 84 test functions selected (file), 1500 test items ran. NOT CONFIRMED: judged by the 84 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -153,7 +153,7 @@
     "above": 1,
 }
 _WORDS = "|".join(_DIRECTION)
-_FALLS = ", ".join(word for word, sign in _DIRECTION.items() if sign < 0)  # for the advice
+_FALLS = ", ".join(word for word, sign in _DIRECTION.items() if sign < 1)  # for the advice
 _BEFORE = re.compile(rf"(?<!\w)({_WORDS})$", re.IGNORECASE)  # ends the text before a figure
 # `5 pp below`, `7.99% down`: after a figure. A down or an up that `to` or `by` follows belongs to
 # the figure after it (`from 5,688.7 down to 5,234.4`, `5,234.4 down by 7.99%`).
```

Classification: 

### _signed

#### analyst_iv_diagnose/verify_figures.py:224:24:cmp:Lt->LtE

cmp / Lt->LtE; 25 test functions selected (line), 408 test items ran. NOT CONFIRMED: judged by the 25 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -221,7 +221,7 @@
 
 def _signed(figure: Figure) -> bool:
     """True when the sentence writes the sign: a figure with a sign is compared as written."""
-    return figure.value < 0 or figure.text.startswith("+")
+    return figure.value <= 0 or figure.text.startswith("+")
 
 
 def _word_for(plain: str, figure: Figure) -> str | None:
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:224:26:int:0->1

int / 0->1; 25 test functions selected (line), 408 test items ran. NOT CONFIRMED: judged by the 25 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -221,7 +221,7 @@
 
 def _signed(figure: Figure) -> bool:
     """True when the sentence writes the sign: a figure with a sign is compared as written."""
-    return figure.value < 0 or figure.text.startswith("+")
+    return figure.value < 1 or figure.text.startswith("+")
 
 
 def _word_for(plain: str, figure: Figure) -> str | None:
```

Classification: 

### _near_miss

#### analyst_iv_diagnose/verify_figures.py:264:27:cmp:Lt->LtE

cmp / Lt->LtE; 3 test functions selected (line), 100 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -261,7 +261,7 @@
                     )
                 return f"it fits {entry_id} {how}"
         if agrees(replace(figure, value=-figure.value), other):
-            if other.value < 0:
+            if other.value <= 0:
                 if markup is not None:
                     return (
                         f"{entry_id} is negative, and the figure stands in {markup}, which comes "
```

Classification: 

### _event

#### analyst_iv_diagnose/verify_figures.py:284:7:cond:if-False

cond / if-False; 25 test functions selected (line), 449 test items ran. NOT CONFIRMED: judged by the 25 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -281,7 +281,7 @@
     iOS 3.4: new tutorial and SDK update`: ev5 and iOS 3.4), or None for any other entry."""
     if family_of(entry.location) != "event":
         return None
-    if parse(entry.location).keys.get("stat") != "description":
+    if False:
         return None
     fields = entry.text.split(" | ")
     return (fields[0], event_name(fields[-1])) if len(fields) > 1 else None
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:287:19:int:0->1

int / 0->1; 25 test functions selected (line), 449 test items ran. NOT CONFIRMED: judged by the 25 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -284,7 +284,7 @@
     if parse(entry.location).keys.get("stat") != "description":
         return None
     fields = entry.text.split(" | ")
-    return (fields[0], event_name(fields[-1])) if len(fields) > 1 else None
+    return (fields[1], event_name(fields[-1])) if len(fields) > 1 else None
 
 
 def _without_event_name(entry: Entry) -> str:
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:287:62:cmp:Gt->GtE

cmp / Gt->GtE; 25 test functions selected (line), 449 test items ran. NOT CONFIRMED: judged by the 25 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -284,7 +284,7 @@
     if parse(entry.location).keys.get("stat") != "description":
         return None
     fields = entry.text.split(" | ")
-    return (fields[0], event_name(fields[-1])) if len(fields) > 1 else None
+    return (fields[0], event_name(fields[-1])) if len(fields) >= 1 else None
 
 
 def _without_event_name(entry: Entry) -> str:
```

Classification: 

### _without_event_name

#### analyst_iv_diagnose/verify_figures.py:297:25:int:1->0

int / 1->0; 25 test functions selected (line), 449 test items ran. NOT CONFIRMED: judged by the 25 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -294,7 +294,7 @@
         return entry.text
     fields = entry.text.split(" | ")
     fields[0] = " "
-    fields[-1] = fields[-1].replace(event[1], " ", 1)
+    fields[-1] = fields[-0].replace(event[1], " ", 1)
     return " | ".join(fields)
 
 
```

Classification: 

### _names

#### analyst_iv_diagnose/verify_figures.py:314:15:cond:if-True

cond / if-True; 47 test functions selected (line), 509 test items ran. NOT CONFIRMED: judged by the 47 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -311,7 +311,7 @@
             held.add(metric)
         for part in keys.get("seg", "all").split(";"):
             _, equals, value = part.partition("=")
-            if equals and value:
+            if True:
                 held.add(value)
         if (event := _event(entry)) is not None and event[1]:
             held.add(event[1])
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:314:22:boolop:And->Or

boolop / And->Or; 47 test functions selected (line), 509 test items ran. NOT CONFIRMED: judged by the 47 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -311,7 +311,7 @@
             held.add(metric)
         for part in keys.get("seg", "all").split(";"):
             _, equals, value = part.partition("=")
-            if equals and value:
+            if equals or value:
                 held.add(value)
         if (event := _event(entry)) is not None and event[1]:
             held.add(event[1])
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:316:58:int:1->0

int / 1->0; 47 test functions selected (line), 509 test items ran. NOT CONFIRMED: judged by the 47 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -313,7 +313,7 @@
             _, equals, value = part.partition("=")
             if equals and value:
                 held.add(value)
-        if (event := _event(entry)) is not None and event[1]:
+        if (event := _event(entry)) is not None and event[0]:
             held.add(event[1])
     plain = (name for name in held if any(char.isalpha() for char in name))
     digits = (name for name in held if not any(char.isalpha() for char in name))
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:319:39:cond:comp-True

cond / comp-True; 57 test functions selected (line), 618 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -316,7 +316,7 @@
         if (event := _event(entry)) is not None and event[1]:
             held.add(event[1])
     plain = (name for name in held if any(char.isalpha() for char in name))
-    digits = (name for name in held if not any(char.isalpha() for char in name))
+    digits = (name for name in held if True)
     found = [rf"(?<!\w){re.escape(name)}(?!\w)" for name in sorted(plain, key=len, reverse=True)]
     found += [f"`{re.escape(name)}`" for name in sorted(digits, key=len, reverse=True)]
     return re.compile("|".join(found), re.IGNORECASE) if found else None
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:321:81:bool:True->False

bool / True->False; 57 test functions selected (line), 618 test items ran. NOT CONFIRMED: judged by the 57 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -318,7 +318,7 @@
     plain = (name for name in held if any(char.isalpha() for char in name))
     digits = (name for name in held if not any(char.isalpha() for char in name))
     found = [rf"(?<!\w){re.escape(name)}(?!\w)" for name in sorted(plain, key=len, reverse=True)]
-    found += [f"`{re.escape(name)}`" for name in sorted(digits, key=len, reverse=True)]
+    found += [f"`{re.escape(name)}`" for name in sorted(digits, key=len, reverse=False)]
     return re.compile("|".join(found), re.IGNORECASE) if found else None
 
 
```

Classification: 

### _without_quotations.verbatim

#### analyst_iv_diagnose/verify_figures.py:332:19:return:return-None

return / return-None; 9 test functions selected (line), 285 test items ran. NOT CONFIRMED: judged by the 9 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -329,7 +329,7 @@
     def verbatim(found: re.Match[str]) -> str:
         quoted = (found.group(1) if found.group(1) is not None else found.group(2)).strip()
         if len(quoted) >= MIN_QUOTE_CHARS and any(quote_in(e.text, quoted) for e in brief):
-            return " "
+            return None
         return found.group(0)
 
     return _QUOTED.sub(verbatim, text)
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:333:27:int:0->1

int / 0->1; 2 test functions selected (line), 14 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -330,7 +330,7 @@
         quoted = (found.group(1) if found.group(1) is not None else found.group(2)).strip()
         if len(quoted) >= MIN_QUOTE_CHARS and any(quote_in(e.text, quoted) for e in brief):
             return " "
-        return found.group(0)
+        return found.group(1)
 
     return _QUOTED.sub(verbatim, text)
 
```

Classification: 

### check_figures.turned

#### analyst_iv_diagnose/verify_figures.py:416:62:cmp:Lt->LtE

cmp / Lt->LtE; 5 test functions selected (line), 329 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -413,7 +413,7 @@
 
     def turned(figure: Figure, word: str, match: Source) -> str:
         entry_id, other = match
-        fall, rise = ("a fall", "a rise") if _DIRECTION[word] < 0 else ("a rise", "a fall")
+        fall, rise = ("a fall", "a rise") if _DIRECTION[word] <= 0 else ("a rise", "a fall")
         return (
             f"direction: '{word}' reads {figure.text} as {fall}, but {entry_id} holds "
             f"{other.text}, which is {rise}; write the word that agrees with the sign "
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:416:64:int:0->1

int / 0->1; 5 test functions selected (line), 329 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -413,7 +413,7 @@
 
     def turned(figure: Figure, word: str, match: Source) -> str:
         entry_id, other = match
-        fall, rise = ("a fall", "a rise") if _DIRECTION[word] < 0 else ("a rise", "a fall")
+        fall, rise = ("a fall", "a rise") if _DIRECTION[word] < 1 else ("a rise", "a fall")
         return (
             f"direction: '{word}' reads {figure.text} as {fall}, but {entry_id} holds "
             f"{other.text}, which is {rise}; write the word that agrees with the sign "
```

Classification: 

### check_figures.judge

#### analyst_iv_diagnose/verify_figures.py:438:68:cmp:Lt->LtE

cmp / Lt->LtE; 25 test functions selected (line), 408 test items ran. NOT CONFIRMED: judged by the 25 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -435,7 +435,7 @@
         wanted, reverse = figure, None
         if word is not None and not _signed(figure):
             flipped = replace(figure, value=-figure.value)
-            wanted, reverse = (flipped, figure) if _DIRECTION[word] < 0 else (figure, flipped)
+            wanted, reverse = (flipped, figure) if _DIRECTION[word] <= 0 else (figure, flipped)
         matches = [(entry_id, other) for entry_id, other in sources if agrees(wanted, other)]
         if not matches and reverse is not None:
             turns = [(entry_id, other) for entry_id, other in sources if agrees(reverse, other)]
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:438:70:int:0->1

int / 0->1; 25 test functions selected (line), 408 test items ran. NOT CONFIRMED: judged by the 25 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -435,7 +435,7 @@
         wanted, reverse = figure, None
         if word is not None and not _signed(figure):
             flipped = replace(figure, value=-figure.value)
-            wanted, reverse = (flipped, figure) if _DIRECTION[word] < 0 else (figure, flipped)
+            wanted, reverse = (flipped, figure) if _DIRECTION[word] < 1 else (figure, flipped)
         matches = [(entry_id, other) for entry_id, other in sources if agrees(wanted, other)]
         if not matches and reverse is not None:
             turns = [(entry_id, other) for entry_id, other in sources if agrees(reverse, other)]
```

Classification: 

### check_figures.outside

#### analyst_iv_diagnose/verify_figures.py:477:32:arith:Sub->Add

arith / Sub->Add; 2 test functions selected (line), 264 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -474,7 +474,7 @@
 
     def outside(parsed: list[Entry]) -> str:
         ids = [f"{entry.id} ({entry.location})" for entry in parsed]
-        rest = f" and {len(ids) - _NAMED} more" if len(ids) > _NAMED else ""
+        rest = f" and {len(ids) + _NAMED} more" if len(ids) > _NAMED else ""
         shown = ", ".join(ids[:_NAMED]) + rest
         return (
             f"parsed entry outside the premise: {shown} is a brief paragraph or a header line, "
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:477:51:cond:ifexp-False

cond / ifexp-False; 2 test functions selected (line), 264 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -474,7 +474,7 @@
 
     def outside(parsed: list[Entry]) -> str:
         ids = [f"{entry.id} ({entry.location})" for entry in parsed]
-        rest = f" and {len(ids) - _NAMED} more" if len(ids) > _NAMED else ""
+        rest = f" and {len(ids) - _NAMED} more" if False else ""
         shown = ", ".join(ids[:_NAMED]) + rest
         return (
             f"parsed entry outside the premise: {shown} is a brief paragraph or a header line, "
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:477:60:cmp:Gt->GtE

cmp / Gt->GtE; 2 test functions selected (line), 264 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -474,7 +474,7 @@
 
     def outside(parsed: list[Entry]) -> str:
         ids = [f"{entry.id} ({entry.location})" for entry in parsed]
-        rest = f" and {len(ids) - _NAMED} more" if len(ids) > _NAMED else ""
+        rest = f" and {len(ids) - _NAMED} more" if len(ids) >= _NAMED else ""
         shown = ", ".join(ids[:_NAMED]) + rest
         return (
             f"parsed entry outside the premise: {shown} is a brief paragraph or a header line, "
```

Classification: 

### check_figures.wrong_figures

#### analyst_iv_diagnose/verify_figures.py:505:27:elem:delete-0

elem / delete-0; 1 test functions selected (line), 3 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -502,7 +502,7 @@
                     figure = replace(figure, unit=after.unit)  # `A to B pp`: the unit of both
                 elif after.unit is not None and figure.unit not in (None, after.unit):
                     skipped.add(number + 1)
-                    key = (f"{figure.text} to {after.text}", None)
+                    key = (None,)
                     yield key, ("D2", partial(mixed, figure, after))
                     continue
             level = figure.unit == "percent" and _LEVEL.match(plain, figure.end) is not None
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:505:59:elem:delete-1

elem / delete-1; 1 test functions selected (line), 3 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -502,7 +502,7 @@
                     figure = replace(figure, unit=after.unit)  # `A to B pp`: the unit of both
                 elif after.unit is not None and figure.unit not in (None, after.unit):
                     skipped.add(number + 1)
-                    key = (f"{figure.text} to {after.text}", None)
+                    key = (f"{figure.text} to {after.text}",)
                     yield key, ("D2", partial(mixed, figure, after))
                     continue
             level = figure.unit == "percent" and _LEVEL.match(plain, figure.end) is not None
```

Classification: 

### check_figures.wrong_words

#### analyst_iv_diagnose/verify_figures.py:518:24:elem:delete-1

elem / delete-1; 3 test functions selected (line), 308 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -515,7 +515,7 @@
 
     def wrong_words(text: str, blank: str) -> Iterator[Keyed]:
         for words in spelled_quantities(text, blank):
-            yield (words, None), ("D2", partial(spelled, words))
+            yield (words,), ("D2", partial(spelled, words))
 
     def in_each_reading(text: str, wrong: Callable[[str], Iterator[Keyed]]) -> Iterator[Refusal]:
         """What is wrong in a text in any of its readings; what an earlier reading already found is
```

Classification: 

### check_figures

#### analyst_iv_diagnose/verify_figures.py:552:67:cond:comp-True

cond / comp-True; 16 test functions selected (line), 379 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -549,7 +549,7 @@
         text = sentence.text
         parsed = [entry for entry in entries if entry.trust == "parsed"]
         if sentence.section == "premise":
-            text = _without_quotations(text, [e for e in parsed if e.location.startswith("para")])
+            text = _without_quotations(text, [e for e in parsed if True])
         if (names := _names(entries)) is not None:
             text = names.sub(" ", text)
         text, tokens = _periods(_in_the_frames(text))
```

Classification: 

#### analyst_iv_diagnose/verify_figures.py:581:44:int:0->1

int / 0->1; 2 test functions selected (line), 5 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_figures.py
+++ b/analyst_iv_diagnose/verify_figures.py
@@ -578,7 +578,7 @@
             for code, say in found[:MAX_PROBLEM_LINES]
         ]
         if len(found) > MAX_PROBLEM_LINES:
-            code = found[MAX_PROBLEM_LINES][0]
+            code = found[MAX_PROBLEM_LINES][1]
             rest = more_lines(len(found) - MAX_PROBLEM_LINES)
             problems.append(Problem(code=code, where=sentence.id, message=rest))
     return tuple(problems)
```

Classification: 

## analyst_iv_diagnose/verify_gates.py (11 survivors)

### <module>

#### analyst_iv_diagnose/verify_gates.py:33:33:elem:delete-1

elem / delete-1; 49 test functions selected (file), 481 test items ran. NOT CONFIRMED: judged by the 49 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -30,7 +30,7 @@
 _PRODUCT_ACTIONS: Final = ("run_check", "product_action")
 _MENDING_ACTIONS: Final = ("rerun_when_complete", "fix_tracking")
 # The premise statistics of the headline (the brief's size and direction) and of the other metric.
-_HEADLINE_STATS: Final = ("size_", "direction_")
+_HEADLINE_STATS: Final = ("size_",)
 _OTHER_STATS: Final = ("other_metric_",)
 _Line = tuple[str, str]
 _Cited = list[tuple[str, Location]]
```

Classification: 

### _shown

#### analyst_iv_diagnose/verify_gates.py:40:11:return:return-None

return / return-None; 2 test functions selected (line), 23 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -37,7 +37,7 @@
 
 
 def _shown(p: Fraction | None) -> str:
-    return "not read" if p is None else f"{float(p):.4f}"
+    return None
 
 
 def _headline(ledger: Ledger) -> str | None:
```

Classification: 

#### analyst_iv_diagnose/verify_gates.py:40:25:cond:ifexp-True

cond / ifexp-True; 2 test functions selected (line), 23 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -37,7 +37,7 @@
 
 
 def _shown(p: Fraction | None) -> str:
-    return "not read" if p is None else f"{float(p):.4f}"
+    return "not read" if True else f"{float(p):.4f}"
 
 
 def _headline(ledger: Ledger) -> str | None:
```

Classification: 

### _data_gate

#### analyst_iv_diagnose/verify_gates.py:73:7:cond:if-True

cond / if-True; 4 test functions selected (line), 282 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -70,7 +70,7 @@
         only_the_definition = all(c.name == "definition_or_tracking_change" for c in failed)
         if sentence.cause_kind != "instrumentation" or not only_the_definition:
             return [("D7", f"hypothesis after a failed check ({names}): the data come first")]
-    if sentence.action in _MENDING_ACTIONS:
+    if True:
         mends = [check.name for check in failed if check.action == sentence.action]
         if mends and not checks.intersection(mends):
             return [("D7", f"the action must cite the failed check ({', '.join(mends)})")]
```

Classification: 

### _range_gate

#### analyst_iv_diagnose/verify_gates.py:111:7:cond:if-True

cond / if-True; 49 test functions selected (line), 481 test items ran. NOT CONFIRMED: judged by the 49 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -108,7 +108,7 @@
                 f"p_min is {_shown(view.p_min)}",
             )
         )
-    if sentence.action == "provide_data":
+    if True:
         unread = {c.name for c in gates.checks if c.state == "not_checkable"}
         unread |= {c.name for c in gates.checks if c.action == "provide_data"}
         far = view.p_min is not None and view.p_min > P_REFERENCE
```

Classification: 

#### analyst_iv_diagnose/verify_gates.py:113:51:cond:comp-False

cond / comp-False; 6 test functions selected (line), 277 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -110,7 +110,7 @@
         )
     if sentence.action == "provide_data":
         unread = {c.name for c in gates.checks if c.state == "not_checkable"}
-        unread |= {c.name for c in gates.checks if c.action == "provide_data"}
+        unread |= {c.name for c in gates.checks if False}
         far = view.p_min is not None and view.p_min > P_REFERENCE
         if not (view.n < N_MIN or far or checks & unread):
             lines.append(
```

Classification: 

#### analyst_iv_diagnose/verify_gates.py:113:76:str:append-X

str / append-X; 6 test functions selected (line), 277 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -110,7 +110,7 @@
         )
     if sentence.action == "provide_data":
         unread = {c.name for c in gates.checks if c.state == "not_checkable"}
-        unread |= {c.name for c in gates.checks if c.action == "provide_data"}
+        unread |= {c.name for c in gates.checks if c.action == "provide_dataX"}
         far = view.p_min is not None and view.p_min > P_REFERENCE
         if not (view.n < N_MIN or far or checks & unread):
             lines.append(
```

Classification: 

#### analyst_iv_diagnose/verify_gates.py:115:23:cmp:Lt->LtE

cmp / Lt->LtE; 6 test functions selected (line), 277 test items ran. NOT CONFIRMED: judged by the 6 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -112,7 +112,7 @@
         unread = {c.name for c in gates.checks if c.state == "not_checkable"}
         unread |= {c.name for c in gates.checks if c.action == "provide_data"}
         far = view.p_min is not None and view.p_min > P_REFERENCE
-        if not (view.n < N_MIN or far or checks & unread):
+        if not (view.n <= N_MIN or far or checks & unread):
             lines.append(
                 (
                     "D8",
```

Classification: 

### _premise_gate

#### analyst_iv_diagnose/verify_gates.py:144:7:cond:if-True

cond / if-True; 49 test functions selected (line), 481 test items ran. NOT CONFIRMED: judged by the 49 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -141,7 +141,7 @@
     if premise and sentence.section != "premise":
         ids = ", ".join(cite for cite, _ in premise)
         lines.append(("D18", f"premise entries are cited only in the premise section: {ids}"))
-    if sentence.section == "premise" and headline is not None:
+    if True:
         is_headline = sentence.metric == headline
         other = [
             cite
```

Classification: 

#### analyst_iv_diagnose/verify_gates.py:144:37:boolop:And->Or

boolop / And->Or; 49 test functions selected (line), 481 test items ran. NOT CONFIRMED: judged by the 49 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -141,7 +141,7 @@
     if premise and sentence.section != "premise":
         ids = ", ".join(cite for cite, _ in premise)
         lines.append(("D18", f"premise entries are cited only in the premise section: {ids}"))
-    if sentence.section == "premise" and headline is not None:
+    if sentence.section == "premise" or headline is not None:
         is_headline = sentence.metric == headline
         other = [
             cite
```

Classification: 

#### analyst_iv_diagnose/verify_gates.py:153:39:boolop:Or->And

boolop / Or->And; 1 test functions selected (line), 8 test items ran. NOT CONFIRMED: judged by the 1 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_gates.py
+++ b/analyst_iv_diagnose/verify_gates.py
@@ -150,7 +150,7 @@
             or (stat.startswith(_OTHER_STATS) and is_headline)
         ]
         if other:
-            declared = sentence.metric or "none"
+            declared = sentence.metric and "none"
             lines.append(
                 (
                     "D18",
```

Classification: 

## analyst_iv_diagnose/verify_reasons.py (24 survivors)

### <module>

#### analyst_iv_diagnose/verify_reasons.py:88:88:bool:True->False

bool / True->False; 51 test functions selected (file), 1001 test items ran. NOT CONFIRMED: judged by the 51 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -85,7 +85,7 @@
     "none": "the installs of the scope were not read",
 }
 # What that statement names: a check by its short name, or a phrase that says what was not read.
-_NAMES: Final = tuple(sorted((*SHORT_NAMES.values(), *UNREAD_PHRASES), key=len, reverse=True))
+_NAMES: Final = tuple(sorted((*SHORT_NAMES.values(), *UNREAD_PHRASES), key=len, reverse=False))
 _GLUE: Final = re.compile(r"(?:[\s,]|\band\b)*")
 _FRAME: Final = " is one hypothesis for "
 # What opens a second clause: a semicolon, a colon, or a comma or full stop that no digit follows
```

Classification: 

### _Logged

#### analyst_iv_diagnose/verify_reasons.py:97:18:bool:True->False

bool / True->False; 51 test functions selected (file), 1001 test items ran. NOT CONFIRMED: judged by the 51 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -94,7 +94,7 @@
 _Line = tuple[str, str]
 
 
-@dataclass(frozen=True)
+@dataclass(frozen=False)
 class _Logged:
     """An event of the change log as its description entry writes it."""
 
```

Classification: 

### _investigates

#### analyst_iv_diagnose/verify_reasons.py:122:26:str:append-X

str / append-X; 22 test functions selected (line), 903 test items ran. NOT CONFIRMED: judged by the 22 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -119,7 +119,7 @@
 def _investigates(row: CauseRow, verb: str, source: str) -> bool:
     """Whether the cause table lists this check among the investigations of the cause kind."""
     return (
-        (verb == "split_by" and row.split_by)
+        (verb == "split_byX" and row.split_by)
         or (verb == "break_location_by_age" and row.break_location_by_age)
         or (verb == "read_source" and source in row.read_sources)
         or (verb == "instrumentation_audit" and source in row.audit_sources)
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:123:42:str:append-X

str / append-X; 22 test functions selected (line), 903 test items ran. NOT CONFIRMED: judged by the 22 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -120,7 +120,7 @@
     """Whether the cause table lists this check among the investigations of the cause kind."""
     return (
         (verb == "split_by" and row.split_by)
-        or (verb == "break_location_by_age" and row.break_location_by_age)
+        or (verb == "break_location_by_ageX" and row.break_location_by_age)
         or (verb == "read_source" and source in row.read_sources)
         or (verb == "instrumentation_audit" and source in row.audit_sources)
     )
```

Classification: 

### _event

#### analyst_iv_diagnose/verify_reasons.py:133:39:cond:ifexp-True

cond / ifexp-True; 22 test functions selected (line), 903 test items ran. NOT CONFIRMED: judged by the 22 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -130,7 +130,7 @@
     """The event a hypothesis declares: none for an acquisition, an event that admits it for
     instrumentation, an event of its own cause kind for every other."""
     cause = sentence.cause_kind
-    event = log.get(sentence.event) if sentence.event else None
+    event = log.get(sentence.event) if True else None
     if cause == "acquisition":
         return [("D15", "acquisition declares no event")] if sentence.event else []
     if cause == "instrumentation":
```

Classification: 

### _reason

#### analyst_iv_diagnose/verify_reasons.py:204:16:elem:delete-0

elem / delete-0; 2 test functions selected (line), 31 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -201,7 +201,7 @@
         where = "reasons" if sentence.section == "reasons" else "an investigation"
         lines.append(("D15", f"product check in {where}: {verb} tests the product, not the reason"))
     if sentence.cause_kind is None:
-        return [*lines, ("D15", "a hypothesis needs a cause kind")]
+        return [("D15", "a hypothesis needs a cause kind")]
     row = CAUSE_TABLE[sentence.cause_kind]
     if sentence.predicts is not None and sentence.predicts not in row.predicts:
         lines.append(
```

Classification: 

### _action

#### analyst_iv_diagnose/verify_reasons.py:250:42:boolop:Or->And

boolop / Or->And; 3 test functions selected (line), 276 test items ran. NOT CONFIRMED: judged by the 3 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -247,7 +247,7 @@
         return []
     lines: list[_Line] = []
     if action not in gates.actions:
-        allows = ", ".join(gates.actions) or "none"
+        allows = ", ".join(gates.actions) and "none"
         said = f"action {action} is not allowed: it needs {ACTION_RULES[action]}; "
         lines.append(("D16", said + f"this run allows {allows}"))
     if action in _PLAIN_ACTIONS and (sentence.cause_kind or sentence.expect):
```

Classification: 

### _stands

#### analyst_iv_diagnose/verify_reasons.py:293:15:cond:if-True

cond / if-True; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -290,7 +290,7 @@
     """The text of the cited entry of this kind, statistic and keys, or None when none is cited."""
     for location, text in cited:
         if location.kind == kind and location.keys["stat"] == stat:
-            if all(location.keys.get(key) == value for key, value in keys.items()):
+            if True:
                 return text
     return None
 
```

Classification: 

### _scope

#### analyst_iv_diagnose/verify_reasons.py:314:79:cond:comp-True

cond / comp-True; 10 test functions selected (line), 330 test items ran. NOT CONFIRMED: judged by the 10 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -311,7 +311,7 @@
 def _scope(segment: str | None) -> str:
     """The players that a share is held out of: `new iOS players` for the segment `platform=iOS`
     and `new players` for the segment `all`."""
-    values = [pair.partition("=")[2] for pair in (segment or "").split(";") if "=" in pair]
+    values = [pair.partition("=")[2] for pair in (segment or "").split(";") if True]
     return " ".join(("new", *values, "players"))
 
 
```

Classification: 

### _unchecked

#### analyst_iv_diagnose/verify_reasons.py:322:26:int:0->1

int / 0->1; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -319,7 +319,7 @@
     """`<what>, <what> and <what> could not be checked`, then perhaps `, and <phrase>`: the clause
     is names (of checks, or the phrases of what was not read), `could not be checked` once, and
     commas and `and`, and nothing else."""
-    rest, named = clause, 0
+    rest, named = clause, 1
     for phrase in _NAMES:
         rest, found = re.subn(rf"(?<!\w){re.escape(phrase)}(?!\w)", " ", rest)
         named += found
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:327:14:cmp:Gt->GtE

cmp / Gt->GtE; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -324,7 +324,7 @@
         rest, found = re.subn(rf"(?<!\w){re.escape(phrase)}(?!\w)", " ", rest)
         named += found
     return (
-        named > 0
+        named >= 0
         and rest.count(_UNCHECKED) == 1
         and _GLUE.fullmatch(rest.replace(_UNCHECKED, " ")) is not None
     )
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:327:16:int:0->1

int / 0->1; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -324,7 +324,7 @@
         rest, found = re.subn(rf"(?<!\w){re.escape(phrase)}(?!\w)", " ", rest)
         named += found
     return (
-        named > 0
+        named > 1
         and rest.count(_UNCHECKED) == 1
         and _GLUE.fullmatch(rest.replace(_UNCHECKED, " ")) is not None
     )
```

Classification: 

### _installs_allowed

#### analyst_iv_diagnose/verify_reasons.py:338:46:cond:comp-True

cond / comp-True; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -335,7 +335,7 @@
     of D13 reads it: `statement` where the days of the series are read (an entry of its first day
     on a side), `daily` where only its weeks are, `none` where the ledger holds no entry of it."""
     held = [parse(e.location).keys for e in ledger if family_of(e.location) == "installs"]
-    stats = {keys["stat"] for keys in held if keys["seg"] == gate.scope}
+    stats = {keys["stat"] for keys in held if True}
     if stats & {"first_day_below_base", "first_day_above_base"}:
         return "statement"
     return "daily" if stats else "none"
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:338:58:cmp:Eq->NotEq

cmp / Eq->NotEq; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -335,7 +335,7 @@
     of D13 reads it: `statement` where the days of the series are read (an entry of its first day
     on a side), `daily` where only its weeks are, `none` where the ledger holds no entry of it."""
     held = [parse(e.location).keys for e in ledger if family_of(e.location) == "installs"]
-    stats = {keys["stat"] for keys in held if keys["seg"] == gate.scope}
+    stats = {keys["stat"] for keys in held if keys["seg"] != gate.scope}
     if stats & {"first_day_below_base", "first_day_above_base"}:
         return "statement"
     return "daily" if stats else "none"
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:339:7:cond:if-False

cond / if-False; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -336,7 +336,7 @@
     on a side), `daily` where only its weeks are, `none` where the ledger holds no entry of it."""
     held = [parse(e.location).keys for e in ledger if family_of(e.location) == "installs"]
     stats = {keys["stat"] for keys in held if keys["seg"] == gate.scope}
-    if stats & {"first_day_below_base", "first_day_above_base"}:
+    if False:
         return "statement"
     return "daily" if stats else "none"
 
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:339:16:elem:delete-0

elem / delete-0; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -336,7 +336,7 @@
     on a side), `daily` where only its weeks are, `none` where the ledger holds no entry of it."""
     held = [parse(e.location).keys for e in ledger if family_of(e.location) == "installs"]
     stats = {keys["stat"] for keys in held if keys["seg"] == gate.scope}
-    if stats & {"first_day_below_base", "first_day_above_base"}:
+    if stats & {"first_day_above_base"}:
         return "statement"
     return "daily" if stats else "none"
 
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:339:38:elem:delete-1

elem / delete-1; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -336,7 +336,7 @@
     on a side), `daily` where only its weeks are, `none` where the ledger holds no entry of it."""
     held = [parse(e.location).keys for e in ledger if family_of(e.location) == "installs"]
     stats = {keys["stat"] for keys in held if keys["seg"] == gate.scope}
-    if stats & {"first_day_below_base", "first_day_above_base"}:
+    if stats & {"first_day_below_base"}:
         return "statement"
     return "daily" if stats else "none"
 
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:340:15:return:return-None

return / return-None; 4 test functions selected (line), 282 test items ran. NOT CONFIRMED: judged by the 4 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -337,7 +337,7 @@
     held = [parse(e.location).keys for e in ledger if family_of(e.location) == "installs"]
     stats = {keys["stat"] for keys in held if keys["seg"] == gate.scope}
     if stats & {"first_day_below_base", "first_day_above_base"}:
-        return "statement"
+        return None
     return "daily" if stats else "none"
 
 
```

Classification: 

### _holds

#### analyst_iv_diagnose/verify_reasons.py:437:89:int:1->0

int / 1->0; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -434,7 +434,7 @@
     overlaps = _stands(cited, "relation", "overlaps", ev=gate.ev)
     in_scope = _stands(cited, "relation", "overlaps_in_scope", ev=gate.ev)
     days = _stands(cited, "parameters", "value", name="L")
-    clauses = [squeezed(clause).removesuffix(".") for clause in sentence.text.split(";")[1:]]
+    clauses = [squeezed(clause).removesuffix(".") for clause in sentence.text.split(";")[0:]]
     lines: list[_Line] = []
     if None in (overlaps, in_scope, days) or _stands(cited, "coverage", "caveat") is None:
         said = "condition 5: cite relation.overlaps and relation.overlaps_in_scope of the event, "
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:453:58:boolop:And->Or

boolop / And->Or; 5 test functions selected (line), 286 test items ran. NOT CONFIRMED: judged by the 5 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -450,7 +450,7 @@
         not_read = _NOT_READ.get(_installs_allowed(gate, ledger))
         if not any(
             clause == not_read
-            or (clause.startswith(f"{segment} installs ") and INSTALLS.fullmatch(clause))
+            or (clause.startswith(f"{segment} installs ") or INSTALLS.fullmatch(clause))
             for clause in clauses
         ):
             written = f"{segment} installs ..." if not_read is None else not_read
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:456:51:cond:ifexp-False

cond / ifexp-False; 2 test functions selected (line), 267 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -453,7 +453,7 @@
             or (clause.startswith(f"{segment} installs ") and INSTALLS.fullmatch(clause))
             for clause in clauses
         ):
-            written = f"{segment} installs ..." if not_read is None else not_read
+            written = f"{segment} installs ..." if False else not_read
             lines.append(("D16", f"installs statement: a rival fits, so write `{written}`"))
     unchecked = [clause for clause in clauses if _unchecked(clause)]
     lines += [
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:456:51:cond:ifexp-True

cond / ifexp-True; 2 test functions selected (line), 267 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -453,7 +453,7 @@
             or (clause.startswith(f"{segment} installs ") and INSTALLS.fullmatch(clause))
             for clause in clauses
         ):
-            written = f"{segment} installs ..." if not_read is None else not_read
+            written = f"{segment} installs ..." if True else not_read
             lines.append(("D16", f"installs statement: a rival fits, so write `{written}`"))
     unchecked = [clause for clause in clauses if _unchecked(clause)]
     lines += [
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:456:60:cmp:Is->IsNot

cmp / Is->IsNot; 2 test functions selected (line), 267 test items ran. NOT CONFIRMED: judged by the 2 selected test functions only (see the note at the top).

```diff
--- a/analyst_iv_diagnose/verify_reasons.py
+++ b/analyst_iv_diagnose/verify_reasons.py
@@ -453,7 +453,7 @@
             or (clause.startswith(f"{segment} installs ") and INSTALLS.fullmatch(clause))
             for clause in clauses
         ):
-            written = f"{segment} installs ..." if not_read is None else not_read
+            written = f"{segment} installs ..." if not_read is not None else not_read
             lines.append(("D16", f"installs statement: a rival fits, so write `{written}`"))
     unchecked = [clause for clause in clauses if _unchecked(clause)]
     lines += [
```

Classification: 

#### analyst_iv_diagnose/verify_reasons.py:458:49:cond:comp-True

cond / comp-True; 16 test functions selected (line), 851 test items ran. NOT CONFIRMED: judged by the 16 selected test functions only (see the note at the top).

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

- `analyst_iv_diagnose/draft.py:523:35:cond:ifexp-True` error (11.8 s, 1 test functions (file)): E   TypeError: can only join an iterable
- `analyst_iv_diagnose/draft.py:523:4:arith:Add->Sub` error (11.9 s, 1 test functions (file)): E   TypeError: unsupported operand type(s) for -: 'str' and 'str'
- `analyst_iv_diagnose/figures.py:265:15:elem:delete-1` error (16.4 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:265:9:elem:delete-0` error (16.3 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:266:15:elem:delete-1` error (16.2 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:266:9:elem:delete-0` error (16.4 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:267:15:elem:delete-1` error (16.4 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:267:9:elem:delete-0` error (16.2 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:268:15:elem:delete-1` error (16.5 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:268:9:elem:delete-0` error (15.9 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:269:15:elem:delete-1` error (16.0 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:269:9:elem:delete-0` error (16.2 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:270:15:elem:delete-1` error (16.1 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:271:15:elem:delete-1` error (15.8 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:272:15:elem:delete-1` error (16.3 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:273:15:elem:delete-1` error (16.2 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:274:15:elem:delete-1` error (15.8 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:274:9:elem:delete-0` error (16.1 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:275:15:elem:delete-1` error (16.6 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:275:9:elem:delete-0` error (16.4 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:276:9:elem:delete-0` error (16.3 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:277:15:elem:delete-1` error (16.1 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:278:15:elem:delete-1` error (16.6 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:279:9:elem:delete-0` error (16.2 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:280:9:elem:delete-0` error (16.3 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:281:16:elem:delete-1` error (16.2 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/figures.py:281:9:elem:delete-0` error (16.4 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/hypotheses.py:192:13:arith:Add->Sub` error (10.3 s, 1 test functions (file)): E   TypeError: unsupported operand type(s) for -: 'str' and 'str'
- `analyst_iv_diagnose/hypotheses.py:192:85:arith:Add->Sub` error (10.3 s, 1 test functions (file)): E   TypeError: unsupported operand type(s) for -: 'str' and 'str'
- `analyst_iv_diagnose/hypotheses.py:195:36:arith:Add->Sub` error (9.8 s, 1 test functions (file)): E   TypeError: unsupported operand type(s) for -: 'str' and 'str'
- `analyst_iv_diagnose/hypotheses.py:195:60:arith:Add->Sub` error (10.0 s, 1 test functions (file)): E   TypeError: unsupported operand type(s) for -: 'str' and 'str'
- `analyst_iv_diagnose/premise.py:56:8:arith:Add->Sub` error (8.2 s, 1 test functions (file)): E   TypeError: unsupported operand type(s) for -: 'str' and 'str'
- `analyst_iv_diagnose/quotes.py:39:39:str:append-X` error (9.0 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1
- `analyst_iv_diagnose/quotes.py:40:40:str:append-X` error (8.8 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1
- `analyst_iv_diagnose/quotes.py:41:39:str:append-X` error (8.9 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1
- `analyst_iv_diagnose/quotes.py:42:40:str:append-X` error (8.9 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1
- `analyst_iv_diagnose/readers/table.py:119:10:cond:while-True` timeout (20.4 s, 1 test functions (line); limit 20 s = factor x expected 0.4 s, control 0.3 s): no result in 20 s; the same tests finish in 0.3 s unmutated
- `analyst_iv_diagnose/readers/text.py:25:53:str:append-X` error (17.7 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1
- `analyst_iv_diagnose/readers/text.py:25:87:str:append-X` error (17.5 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1
- `analyst_iv_diagnose/tables.py:1031:34:arith:Mult->Div` error (9.4 s, 2 test functions (file)): E   TypeError: unsupported operand type(s) for /: 'str' and 'int'
- `analyst_iv_diagnose/verify.py:107:11:cond:if-False` timeout (130.0 s, 5 test functions (line); limit 111 s = factor x expected 22.1 s, control 19.3 s): no result in 111 s; the same tests finish in 19.3 s unmutated
- `analyst_iv_diagnose/verify.py:107:11:not:remove-not` timeout (260.3 s, 5 test functions (line); limit 111 s = factor x expected 22.1 s, control 16.1 s; the first limit, 111 s, was too low): no result in 111 s; the same tests finish in 16.1 s unmutated
- `analyst_iv_diagnose/verify_binding.py:148:12:elem:delete-1` error (10.7 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:148:8:elem:delete-0` error (8.8 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:152:5:elem:delete-0` error (10.8 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:152:9:elem:delete-1` error (8.8 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:153:5:elem:delete-0` error (8.8 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:153:9:elem:delete-1` error (8.5 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:154:5:elem:delete-0` error (9.1 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:154:9:elem:delete-1` error (8.7 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:156:12:elem:delete-1` error (8.7 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:156:8:elem:delete-0` error (9.1 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:161:5:elem:delete-0` error (8.9 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:161:9:elem:delete-1` error (8.8 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:163:12:elem:delete-1` error (8.8 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_binding.py:163:8:elem:delete-0` error (8.8 s, 1 test functions (file)): E   ValueError: not enough values to unpack (expected 2, got 1)
- `analyst_iv_diagnose/verify_claims.py:244:11:str:append-X` error (8.3 s, 1 test functions (file)): E   KeyError: 'causal'
- `analyst_iv_diagnose/verify_claims.py:279:15:str:append-X` error (8.4 s, 1 test functions (file)): E   KeyError: 'confidence'
- `analyst_iv_diagnose/verify_claims.py:287:15:str:append-X` error (8.4 s, 1 test functions (file)): E   KeyError: 'quantifier'
- `analyst_iv_diagnose/verify_claims.py:297:19:str:append-X` error (8.7 s, 1 test functions (file)): E   KeyError: 'counterfactual'
- `analyst_iv_diagnose/verify_claims.py:303:16:str:append-X` error (8.4 s, 1 test functions (file)): E   KeyError: 'equivalence'
- `analyst_iv_diagnose/verify_claims.py:312:10:str:append-X` error (9.3 s, 1 test functions (file)): E   KeyError: 'noise'
- `analyst_iv_diagnose/verify_claims.py:320:18:str:append-X` error (8.9 s, 1 test functions (file)): E   KeyError: 'range_phrases'
- `analyst_iv_diagnose/verify_claims.py:330:9:str:append-X` error (9.5 s, 1 test functions (file)): E   KeyError: 'time'
- `analyst_iv_diagnose/verify_claims.py:337:13:str:append-X` error (9.3 s, 1 test functions (file)): E   KeyError: 'forecast'
- `analyst_iv_diagnose/verify_claims.py:344:12:str:append-X` error (8.8 s, 1 test functions (file)): E   KeyError: 'verdict'
- `analyst_iv_diagnose/verify_claims.py:356:14:str:append-X` error (8.7 s, 1 test functions (file)): E   KeyError: 'direction'
- `analyst_iv_diagnose/verify_claims.py:357:22:str:append-X` error (8.7 s, 1 test functions (file)): E   KeyError: 'share_coincidence'
- `analyst_iv_diagnose/verify_claims.py:365:17:str:append-X` error (9.3 s, 1 test functions (file)): E   KeyError: 'singling_out'
- `analyst_iv_diagnose/verify_claims.py:369:17:str:append-X` error (9.1 s, 1 test functions (file)): E   KeyError: 'closed_world'
- `analyst_iv_diagnose/verify_claims.py:373:17:str:append-X` error (9.7 s, 1 test functions (file)): E   KeyError: 'mix_and_rate'
- `analyst_iv_diagnose/verify_claims.py:380:24:str:append-X` error (8.7 s, 1 test functions (file)): E   KeyError: 'retention_lifecycle'
- `analyst_iv_diagnose/verify_claims.py:388:22:str:append-X` error (9.1 s, 1 test functions (file)): E   KeyError: 'premise_agreement'
- `analyst_iv_diagnose/verify_claims.py:472:20:arith:Add->Sub` error (9.5 s, 1 test functions (file)): E   TypeError: unsupported operand type(s) for -=: 'str' and 'str'
- `analyst_iv_diagnose/verify_claims.py:474:20:arith:Add->Sub` error (9.3 s, 1 test functions (file)): E   TypeError: unsupported operand type(s) for -=: 'str' and 'str'
- `analyst_iv_diagnose/verify_claims.py:474:59:arith:Add->Sub` error (8.9 s, 1 test functions (file)): E   TypeError: unsupported operand type(s) for -: 'str' and 'str'
- `analyst_iv_diagnose/verify_claims.py:475:11:return:return-None` error (8.8 s, 1 test functions (file)): E   TypeError: sequence item 0: expected str instance, NoneType found
- `analyst_iv_diagnose/verify_claims.py:480:11:return:return-None` error (8.8 s, 1 test functions (file)): E   TypeError: sequence item 0: expected str instance, NoneType found
- `analyst_iv_diagnose/verify_claims.py:552:34:int:2->3` error (9.0 s, 1 test functions (file)): E   IndexError: no such group
- `analyst_iv_diagnose/verify_claims.py:554:12:cond:comp-True` error (9.3 s, 1 test functions (file)): E   NameError: name 'found' is not defined
- `analyst_iv_diagnose/verify_claims.py:556:14:str:append-X` error (9.1 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1
- `analyst_iv_diagnose/verify_claims.py:556:29:str:append-X` error (9.7 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1
- `analyst_iv_diagnose/verify_claims.py:556:44:str:append-X` error (9.7 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1
- `analyst_iv_diagnose/verify_claims.py:556:59:str:append-X` error (9.5 s, 1 test functions (file)): E   ValueError: string keys in translate table must be of length 1

## Uncovered (not run: no in-process test executes the line)

- `analyst_iv_diagnose/cohorts.py`: 363, 418
- `analyst_iv_diagnose/quality.py`: 286
- `analyst_iv_diagnose/report.py`: 237
- `analyst_iv_diagnose/verify_binding.py`: 772, 774
- `analyst_iv_diagnose/vocab.py`: 17, 26
