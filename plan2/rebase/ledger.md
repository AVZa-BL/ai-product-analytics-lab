# Ledger: how slice 2 gets its ledger on main's slice 1

Analyst: ledger. All numbers below were measured now, on temporary copies under
`rebase/tmp-ledger/` (nothing outside `rebase/` was written; see the last section for one read-only
`git log` I ran in `base2` by mistake).

## 0. Result

* Slice 2's src reads six of the heavy entry's nine fields (`id`, `text`, `location`, `file`, `unit`,
  `withheld`); its tests read eight directly (all but `label`) and copy all nine through
  `dataclasses.replace`. Main's entry has `id`, `label`, `value`, `unit`, `trust`, plus `key`
  and `source` where slice 2 says `location` and `file`; it lacks `text` and `withheld` and cannot hold
  `None` for value or unit. `location` is slice 2's machine key: 281,659 of the 321,168 entry reads in src
  (88%).
* Recommended: **design 2a**. Slice 2's `Entry` subclasses main's `Entry` and slice 2's `Ledger`
  subclasses main's `Ledger`; `analyst_iv.ledger` is the only import from slice 1's ledger. Measured:
  the old suite passes on it (1,143 of 1,145 tests; the other 2 read sibling paths that my temp tree
  does not have), plus 12 new ledger tests.
* It is faithful in **type identity** (`isinstance(entry, analyst_iv.ledger.Entry)` and
  `isinstance(ledger, analyst_iv.ledger.Ledger)` are true), not in substance: main supplies the
  fields `id`, `label`, `trust` and the methods `__iter__`, `__len__`. Everything else is slice 2's.
* Cost over the cheapest design (1, own copy, imports nothing from main's ledger): **+5 source lines,
  +11 test lines, one protected attribute (`_entries`) of main's `Ledger`**. Cost over the old plan
  (heavy ledger imported): 11 source and 15 test lines edited, three new files (21 + 150 + 128 lines).
* Design 1 contradicts the owner's decision ("slice 2 uses main's ledger"), so adopting it would need
  the owner's question. Design 2a is the decision carried out, so it needs none.

## 1. How the old sandbox uses the heavy ledger (T00-T17, 1,143 tests run)

Method: a copy of the heavy `ledger.py` that counts every access of an `Entry` or `Fact` field and
every `Ledger` method, with the caller's file and line (frames of `ledger.py` and `dataclasses` are
skipped), over the whole suite including the subprocess tests. `lines` = distinct source lines that
touch it; `hits` = runtime accesses. Script: `tmp-ledger/patch_ledger.py`; raw: `tmp-ledger/probe/all.json`.

| member | src lines / files | src hits | tests lines / files | tests hits |
| --- | --- | --- | --- | --- |
| `Entry.location` | 16 / 6 | 281,659 | 37 / 9 | 25,847 |
| `Entry.text` | 22 / 5 | 26,161 | 25 / 7 | 5,997 |
| `Entry.withheld` | 4 / 3 | 9,258 | 16 / 7 | 5,308 |
| `Entry.unit` | 1 / 1 (`tables.py:358`) | 2,420 | 9 / 6 | 5,798 |
| `Entry.id` | 2 / 2 | 1,388 | 13 / 7 | 5,232 |
| `Entry.file` | 1 / 1 (`diagnose.py` `_too_large`) | 282 | 7 / 4 | 4,845 |
| `Entry.value` | 0 | 0 | 2 direct (`test_computed_table.py:571`, `test_premise.py:449`) | 4 |
| `Entry.trust` | 0 | 0 | 1 direct (`test_premise.py:449`) | 1 |
| `Entry.label` | 0 | 0 | 0 direct | 0 |
| `replace(entry, ...)` / `asdict` of an entry (counted by the probe as a read of all nine fields) | 0 | 0 | 4 lines / 4 files (`test_gate_actions.py:56,66`, `test_gates.py:357`, `test_rank.py:530`) | 4,785 |
| `Fact.location`, `.text` | 2 / 1, 3 / 2 | 64, 96 | 16 / 4, 10 / 4 | 3,519, 158 |
| `Fact.label/file/trust/value/unit` | 0 | 0 | 4, 3, 3, 3, 5 lines | about 50-125 each |
| `Ledger.__iter__` | 12 / 8 | 2,365 | 32 / 9 | 165 |
| `Ledger.extended` | 4 / 2 | 295 | 16 / 7 | 82 |
| `Ledger.withhold` | 1 / 1 (`diagnose.py:156`) | 55 | 8 / 6 | 56 |
| `Ledger.render` | 4 / 3 | 67 | 5 / 3 | 6 |
| `Ledger.to_json` | 1 / 1 (`report.py:373`) | 57 | 2 / 1 | 3 |
| `Ledger.__len__`, `.entries` | 1 / 1, 0 | 7 | 5 / 2, 4 / 2 | 13, 7 |
| `build_ledger` | 1 / 1 (`inputs.py:135`) | 71 | 3 / 3 | 5 |
| `Ledger.get`, `Ledger.__contains__` | **0** | 0 | **0** | 0 |

The probe also records 294 hits per field from one `python -c` subprocess (`<string>:4`; I did not trace which
test starts it); it is not in the table. The totals of direct entry reads in src are
`location` 281,659, `text` 26,161, `withheld` 9,258, `unit` 2,420, `id` 1,388, `file` 282 = 321,168.

Static, by grep: constructors `Ledger(entries)` in src 1 (`report.py:214`, `Ledger().extended`), tests 15
in 8 files (the edit helpers `with_states`, `with_range`, `recipes.apply` build `Ledger(replace(entry, ...))`);
`Fact(` src 2 (`computed_table.py:141`, `header.py:235`), tests 1; `Entry(` tests 1 (`recipes.py:288`);
`dataclasses.replace` on entries at `test_gate_actions.py:56,66`, `test_gates.py:357`, `test_rank.py:530`,
`recipes.py:282,304`; `InputRecord(` src 1, tests 3. Import lines of the heavy
ledger/vocab: **11 in src (10 files), 11 in tests (11 files)**.

Never used in T00-T17: `is_entry_id`, `ENTRY_ID`, `MAX_FACTS`, `place`, `short_label`, `sentences`,
`Ledger.get`, `in ledger`. They arrive with T18+ (heavy `verify_evidence.py:50,75,95,122`,
`verify_claims.py:543,649`, `report.py:341-352,751-770` read `get`, `in`, `.trust`, `.withheld`, `.location`,
`.label`, `.text`, `.id`: about 25 more reading lines, estimated by grep of the heavy files, not
measured on slice 2 code). `one_line` is used by the heavy `problems.py:30,48` (`Problem.line`,
`Question.line`), which main lacks and slice 2 must build.

Pinned by tests: `None` for value and unit of a words entry and `("", None, None)` for text, value, unit
of a blank one (`test_computed_table.py:571`, `test_premise.py:449`, `test_header.py:155`); the JSON key order `id label text value unit file
location trust withheld` (`test_report.py:527`, also `:374`, `:664`); family start ids E1, E21, E41, E51,
E61, E65, last E118 (`test_ratio_pipeline.py:668-693`).

## 2. What main has (59 lines, `analyst-iv/src/analyst_iv/ledger.py`)

`Entry(id, key, label, value: int|float|str|bool, unit: str, source, trust)`; `Ledger` is mutable:
`add(...)` builds `Entry(...)` by name (line 34) and appends to the private `_entries`; `get` and `by_key`
scan the list; `rows()` is `asdict` of each entry. No `text`, `file`, `location`, `withheld`, no
`__contains__`, no immutable growth, no `render`, no `to_json`, no constructor from entries, no `None`
value or unit, no `Fact`. It imports only the standard library: `import analyst_iv.ledger` and
`analyst_iv.proposers` load with `referee`, `numpy`, `scipy`, `yaml`, `anthropic` set to `None` in
`sys.modules` (run). Main's prompt table (`draft.py:75-77`) prints `id | key | label | value | unit |
trust`: no text, no file, no location, no line-break guard, so it cannot carry the contract's line
`E12 [parsed] label: text (file, location)`.

## 3. Designs, measured

Prototypes: `tmp-ledger/protoD1`, `protoD2` (full old suite), `final/` (real import form).

| | 1 own copy | **2a subclass main's Entry and Ledger** | 3 side table | 4 mirror |
| --- | --- | --- | --- | --- |
| what it is | trimmed copy of the heavy ledger; main's ledger not imported | `Entry(MainEntry)` adds `text`, `file`, `location`, `withheld`; `key` = location, `source` = file; `Ledger(MainLedger)` adds the rest | main's `Entry` holds `id key label value unit source trust`; `text`, `file`, `location`, `withheld` (and the `None`s) in a dict by id | design 1 plus a main `Ledger` filled by `add()` in step |
| new source lines | 145 + `vocab` 21 | 150 + `vocab` 21 | about 100 (wrapper, estimate) + `vocab` 21 | design 1 + about 25 (estimate) |
| new test lines | about 117 (2a's file less the 11-line mirror case; not written) | 128 (12 cases, run) | about 128 | about 128 |
| slice 2 source lines edited | 11 | 11 | **52 in 10 files** (40 read a side field, 12 import/construct; only `text` and `withheld`, 25 lines, need a real lookup, `location`->`key` and `file`->`source` are renames) | 11 |
| slice 2 test lines edited | 15 | 15 | **85 in 13 files** (62 + 27, overlapping; 34 of the 62 need a lookup) | 15 |
| old suite | 1,143 pass (run) | 1,143 pass, 1,155 with the new tests (run) | not prototyped; count above | not run |
| verifier reads of text, file, location, withheld | unchanged names and meaning | unchanged | each becomes `ledger.extra(entry.id).x`; `value is None` (a words entry) cannot live in main's `Value` | unchanged, but nothing reads the mirror |
| report JSON (`to_json`) | same code, same bytes | same bytes **only because `to_json` projects 9 keys**; inherited `rows()` has 11 keys (`key`, `source` added), `test_report.py:527` would fail | composed from `rows()` plus the dict, renamed back | same as 1 |
| prompt (`render`) | same | same (slice 2's own in every design) | same, reads the dict | same |
| independence rule | imports nothing of main's ledger; `IMPORTED` loses `ledger`, `vocab` | imports `analyst_iv.ledger` (stdlib only); the three scans of `test_independence.py` pass on the module and its test (run): lab not named, no referee/numpy/scipy/yaml import, no assignment to slice 1 | as 2a | as 1 |
| what main's code does for slice 2 | nothing | `id/label/trust` fields, `__iter__`, `__len__` | `id`, `label`, `trust`, numbering | numbering, read by nobody |
| fit to the owner's decision | **contradicts** | **carries it out** | carries it out, but main's entry becomes a shadow of 3 fields | contradicts in substance |

Design 2b (wrap main's `Ledger` instead of extending it) is not better: main's `add` builds
`Entry(...)` by name, so holding a subclass entry in a main `Ledger` needs `_entries` either way.

Design 4 fails the repository's own test: nothing would break without the mirror (0 readers).

### Traps found in 2a (all run)

1. `"E1" in main_ledger` is **False** while `main_ledger.get("E1")` is found: main has no `__contains__`, so
   `in` falls back to comparing a string with entries. The heavy files that T18+ copy read `i in ledger` and `cite in readout.ledger`
   (`verify_evidence.py:75`, `report.py:1008`). `Ledger.__contains__` is slice 2's, and a test kills its removal.
2. An unclosed inherited `add` puts a main `Entry` (no `text`) into a diagnosis ledger; the next
   `entry.text` or `to_json()` raises `AttributeError`. `add` is closed (`TypeError`); this is a
   substitution-principle break, accepted because the ledger is immutable in use.
3. `rows()` and `to_json()` give two shapes (11 and 9 keys); only `to_json` may be called.
4. `value: float | None` and `unit: Unit | None` narrow-and-widen main's `Value` and `str`: a type checker
   would object. None is configured in main's `pyproject.toml` and none is installed in the baseline venv
   (only `pytest`, `ruff`). Not checked.
5. Drift: I changed a copy of main's ledger three ways (renamed `_entries`; a new required `Entry`
   field; a required `Ledger()` argument). Each stopped slice 2's suite at collection. So no separate
   drift test is needed: a change in slice 1 is loud.

## 4. Numbering on main's `add`

Main: `id = f"E{len(self._entries) + 1}"` (line 35). Heavy `extended`: `E{n}` from `len + 1`. Both are the
position, so ids are the same for the same facts in the same order.

| slice 2 step | where | fit |
| --- | --- | --- |
| parsed facts, then header or premise facts | `inputs.py:135`, `diagnose.py:105` | fits |
| computed families in `FAMILY_ORDER` (18) | `computed_table.facts` (`:234`); pinned E1/E21/E41/E51/E61/E65/E118, E64, E73 | fits; the pinned test passes on 1 and 2a |
| gate entries appended | `diagnose.py:158` | fits |
| withheld entries keep their ids | `diagnose.py:156` | **does not fit as is**: main can only append, and its list is private; the id-order check lives in slice 2's `Ledger(entries)` |
| earlier ledger stays valid while a later one grows | `diagnose.py:105-162`; module-scoped fixtures edit copies | **does not fit as is**: `add` mutates; `extended` copies, `add` is closed |
| throwaway ledger for the parameters table | `report.py:214` `Ledger().extended(written)` | fits (ids E1.. of its own) |

## 5. Tests the ledger needs once main's ledger is not the one slice 1 tests

Under the old plan these lived in slice 1's `test_ledger.py` (185 lines). Evidence that slice 2 must carry
them: I mutated the candidate module 27 ways (`tmp-ledger/mutate_suite.out`). The existing T00-T17
suite kills **7 of 27**; the 12 cases of `final/test_ledger.py` kill **27 of 27**
(`tmp-ledger/mutate_ledger.py`). Unguarded without them: withhold keeping the value, the unit or an
unknown id, ids out of order, `get`, `in`, `add` open, `key`/`source` not mirrored, seven render
mutants (WITHHELD showing the text; a line break kept in label, text, file or location; `splitlines`
cut to `\n`; the label colon), the four fact validations. The one case whose only purpose is the owner's decision is
`test_the_entries_are_analyst_ivs_with_a_key_and_a_source` (11 lines); drop it if the owner drops 2a.

## 6. Proposed layout and interface (design 2a)

Files ready to quote whole, ruff-clean (E,F,I,B,UP, line length 100), in `tmp-ledger/final/`:
`vocab.py` (21 lines), `ledger.py` (150), `test_ledger.py` (128; passes against main's real `ledger.py`).
A task before T02 (layer 1) writes them. The 10 importing source files (`gates`, `diagnose`, `report`, `hypotheses`, `inputs`, `tables`,
`computed_table` (two lines), `header`, `draft`, `premise`) and the 11 importing test files (`recipes` and
10 `test_*`) change one import line each (`grep "from analyst_iv.ledger\|from analyst_iv.vocab"`).

```python
# src/analyst_iv_diagnose/vocab.py   (Unit is also imported by T19 figures.py)
Trust = Literal["read-from-image", "parsed", "computed"]
TRUSTS: tuple[Trust, ...]
Unit = Literal["percent", "fraction", "pp", "money", "percentile", "basis_points"]
UNITS: tuple[Unit, ...]                      # percent, fraction, pp, money

# src/analyst_iv_diagnose/ledger.py
from analyst_iv.ledger import Entry as _Entry, Ledger as _Ledger     # the only import from slice 1's ledger

@dataclass(frozen=True, kw_only=True)
class Fact:
    label: str; text: str; file: str; location: str; trust: Trust
    value: float | None = None; unit: Unit | None = None
    def __post_init__(self) -> None: ...     # ValueError: unknown trust / unknown unit / unit without a
                                             # value / value not finite

@dataclass(frozen=True, kw_only=True)
class Entry(_Entry):                          # inherits id, label, trust
    value: float | None; unit: Unit | None
    text: str; file: str; location: str
    withheld: bool = False
    key: str = field(init=False)              # == location
    source: str = field(init=False)           # == file

@dataclass(frozen=True, kw_only=True)
class InputRecord:
    file: str; sha256: str; bytes: int; kind: Literal["csv", "docx", "text", "image"]

class Ledger(_Ledger):                        # inherits __iter__, __len__
    def __init__(self, entries: Iterable[Entry] = ()) -> None    # ValueError unless ids are E1, E2, ... in order
    def add(self, **_: Any) -> Entry                              # always TypeError
    def __contains__(self, entry_id: object) -> bool
    def get(self, entry_id: str) -> Entry | None
    def extended(self, facts: Iterable[Fact]) -> Ledger
    def withhold(self, ids: Iterable[str]) -> Ledger              # ValueError for an unknown id
    def render(self) -> str                                       # E12 [parsed] label: text (file, location)
    def to_json(self) -> list[dict[str, Any]]                     # the 9 keys, in the contract's order

def build_ledger(facts: Iterable[Fact]) -> Ledger
def one_line(text: str) -> str                # used by the Problem and Question lines (problems.py, to build)
```

Left out on purpose (nothing in T00-T17 needs them; add with the task that does): `is_entry_id`, `ENTRY_ID`
(T18, `verify_evidence.py`); `place`, `sentences` (T24 report, if the model sections print entries);
`MAX_FACTS`, `short_label` (the brief and header readers that main lacks: heavy `readers/text.py` 92 lines,
`readers/docx.py` 678 lines; they must build **this** `Fact`). `Ledger.entries` is dropped (0 uses in src;
4 test lines become `list(ledger)`).

## 7. What stays unverified

* T18-T38 are not built: their reads are forecast from the heavy files (about 25 lines), all of fields that 2a has.
* The full suite ran on 2a with main's `ledger.py` loaded by path under another module name (the heavy
  `analyst_iv` is on the path for `errors`, `fence`, `problems`, `repair`, `readers.*`, which main lacks); the
  real import form was run only for `final/test_ledger.py` and the three independence scans.
* Mutations are 27 hand-picked ones, not `tools/mutation`.
* `test_copy_drift.py` (2 tests) was deselected in every run: it reads `../analyst-iv/...`, absent in my tree. It
  names no ledger definition. Baseline in place: `work/oldcheck/oldcheck.out` says 1,145 passed.
* Dynamic counts cover only lines the T00-T17 suite executes.
* No type checker was run (none configured).

## 8. Evidence log

* `pytest` on the unmodified copy: 1,143 passed, 2 deselected. With the counting ledger: 1,143 passed.
* Design 1 (final form): 1,143 passed; src diff 11 lines, tests 15 lines.
* Design 2a (final form): 1,155 passed (1,143 + 12); same diffs; `isinstance` of `Entry` and `Ledger` both True.
* `ruff check` and `ruff format --check` on `final/` in a `src/`+`tests/` layout: clean.
* Mutations of main's ledger (`mut/m1_rename.py`, `m2_field.py`, `m3_ctor.py`): suite interrupted by 1 collection error each.
* Process: I ran `git -C analyst-iv log -1 --format=%h` once in `base2` (read-only, printed `41b3afd`),
  against the rule that no git runs there. It wrote nothing. The `__pycache__` files in `work/oldcheck`
  are from 09:52, the time of `oldcheck.out`, not from my runs.
