# Review of the re-base rules, imports lens

Reviewer scope: every `analyst_iv` symbol the old sandbox uses, every symbol T18-T38 need from slice 1,
the import closure of each heavy file the rules name, and each allowed import against main.
P = `/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2`.
R = `P/rebase`. Interpreter: `P/baseline2/venv/bin/python` (3.12.3). Scratch: `R/tmp-imports/` only. No git run.
Nothing outside `R/` changed. "Not checked" means what it says.

## Verdict in one paragraph

The 9-name allow-list is the right size: all 28 (module, name) pairs that the old sandbox imports from `analyst_iv`
have a home, and the 8 owned modules close over themselves (no forgotten heavy module). Seven things in the
rules are wrong or unproven, none of them fatal, all of them traps for a writer:

1. (e) T20 says `TABLE_NOT_SHOWN` exists in `gates.py` and "the old notes already replace" the other three
   names. The name has a different type (str in heavy, a Mapping in own), and no note anywhere replaces `REASONS`,
   `shown_codes`, `table_not_shown`.
2. The recipe (c)7 "heavy file, then `repoint.py`" leaves `analyst_iv.draft`, `figures`, `gates`, `verify_*` in
   every T18-T25 file (about 37 imports); the gate catches it, but the recipe is not complete.
3. `Response(text, model=None)` and `Response(text, model="replay")` are written positionally in the rules;
   main's `Response` is `kw_only`, so those lines raise `TypeError`.
4. After replay, nothing committed enforces the 9-name list; "a gate refuses any other" holds only in the plan's tools.
5. `check_imports.py` does not do what its docstring says for relative and dynamic imports.
6. The T18-T25 test files import more heavy things than the rules list.
7. Own `Sentence` lacks fields the heavy `verify_evidence` and its tests read (56 failures when tried).

## 1. Method and commands

All commands in the baseline venv; scripts in `R/tmp-imports/` (`scan.py`, `file_imports.py`, `defs.py`,
`closure.py`, `resolve_own.py`).

### 1.1 What the old sandbox imports (AST scan, `scan.py`)

`P/sandbox/analyst-iv-diagnose/{src,tests}`: 71 import statements, 101 name uses, 28 distinct pairs:

```
analyst_iv:           __version__
errors:               InputError
fence:                DATA_HANDLING, fence
ledger:               Entry, Fact, InputRecord, Ledger, build_ledger
problems:             Problem, Question, QuestionKind
proposers:            Proposer, ProposerError, ProposerResponse, ReplayCall, ReplayProposer, Request
readers.docx:         read_docx
readers.text:         clean_text, decode_text, read_text
repair:               AnswerError, Attempt, AttemptLog, DEFAULT_MAX_REPAIRS, run_with_repairs
vocab:                Unit
```

`check_imports.py` on the old sandbox, to prove the scan and the gate agree:

```
$ python R/reference/check_imports.py P/sandbox/analyst-iv-diagnose P/base2/analyst-iv/src/analyst_iv
71 imports, 94 problems          (exit 1)
```

The 94 are ledger.Ledger 17, errors.InputError 14, repair.DEFAULT_MAX_REPAIRS 8, problems.Question 7, ... and one each
`proposers.ReplayCall` and `proposers.ProposerResponse`. Same 71 imports as my scan.

### 1.2 Home of each pair

| Old pair | Home | Evidence |
|---|---|---|
| `__version__`, `Proposer`, `ProposerError`, `ReplayProposer`, `Request` | main | line numbers in 1.3 |
| `ProposerResponse` | main `Response` (renamed) | `proposers.py:33` |
| `ReplayCall` | gone: main's `ReplayProposer` takes an object of lists | `proposers.py:54-80`; absent in `R/reference/tree` (grep: 0 hits) |
| the other 21 pairs | owned module of the 8 | present in `R/reference/tree/src/analyst_iv_diagnose/` |

27 of 28 resolve; the 28th (`ReplayCall`) is dropped on purpose by the rules. HOLDS.

### 1.3 Allowed names on main (a1 table)

Every line number in the a1 table matches `P/base2/analyst-iv/src/analyst_iv/`: `__init__.py:3` `__version__ = "0.1.0"`;
`proposers.py`: `DEFAULT_MODEL:13`, `ProposerError:20`, `Request:25`, `Response:33`, `Proposer:38`, `text_block:42`,
`ReplayProposer:54`, `AnthropicProposer:83`. HOLDS (name and line; signatures are only name-checked).

### 1.4 Load test, with the four libraries blocked

`sys.modules[x] = None` for referee, numpy, scipy, yaml, anthropic, docx, lxml, then
`from analyst_iv import __version__` and the 8 names: loads `analyst_iv`, `analyst_iv.documents`,
`analyst_iv.proposers`, `defusedxml*` and nothing else. `analyst_iv/__init__.py` has no import. Main's
`pyproject.toml` has `dependencies = ["pyyaml>=6,<7", "defusedxml>=0.7,<1"]`, no Referee. HOLDS (RULES 76-84).

Main modules under the same block: `documents`, `draft`, `ledger`, `proposers`, `report`, `verify` load;
`__main__`, `cli`, `mapping`, `readout` fail on yaml; `referee_bridge` fails on referee.

### 1.5 Reference tree

`python R/reference/check_imports.py R/reference/tree P/base2/analyst-iv/src/analyst_iv`:
`8 imports, 0 problems`, exit 0 (the exit through a pipe printed 0 once; I re-ran without the pipe).
`resolve_own.py` over the 75 files: 271 own-module imports, 0 unresolved, no relative import, no import of
referee, numpy, scipy, yaml, docx, lxml or analytics_lab. The only non-stdlib import in `src/` besides
`analyst_iv` is `defusedxml` (`readers/docx.py`). HOLDS.

Owned-module edges (a2 graph) found: `ledger` to `vocab`; `problems` to `ledger`; `readers/text` to `errors`,
`ledger`; `readers/docx` to `errors`, `ledger`, `readers.text`; `repair` to `fence`, `problems`; `errors`, `vocab`,
`fence` import nothing of the package. Same as the rules. HOLDS.

Full suite on a copy (`exp2`, `PYTHONPATH=src:.`): 1,188 collected, all passed. HOLDS.

### 1.6 Closure of every heavy file the rules name (`closure.py`, over `P/base/analyst-iv/src/analyst_iv`)

| Heavy file | Closure inside `analyst_iv` |
|---|---|
| `errors`, `vocab`, `fence` | empty |
| `ledger` | `vocab` |
| `problems` | `ledger`, `vocab` |
| `repair` | `problems`, `proposers`, `fence`, `ledger`, `vocab` |
| `readers/text`, `readers/docx`, `readers/csv` | reach `figures` (via `read_figure`, `MAX_FACTS`, `short_label`); the rules trim them, and own `readers/text.py` has no `figures`, `read_figure`, `MAX_FACTS` |
| `figures` | `vocab` only |
| `draft`, `verify_evidence`, `verify_figures`, `verify_claims`, `verify` | reach `gates`, then `referee_bridge` (heavy `gates`); own `gates.py` has no `referee_bridge` |
| `cli`, `report`, `mapping`, `inputs` | many heavy modules; these are the already-built derived files, resolved in `R/reference/tree` |

No owned module needs a heavy module the rules forgot. HOLDS. (The trim of `readers/text`, `readers/docx`
works only because own `table.py`/`read_text` were cut; checked in own `readers/text.py`.)

### 1.7 Direct heavy imports of the T18-T25 source files against the own homes

- `verify_evidence`: `draft{MAX_CITES, MAX_PROBLEM_LINES, DraftReport, Sentence, first_lines}`, `ledger{ENTRY_ID, Ledger,
  is_entry_id}`, `problems.Problem`: all exist in the own tree (`MAX_CITES` is imported into `draft.py:45` from
  `parameters.py:257`, value 16; heavy `draft.py:45` had 12).
- `figures`: `vocab.Unit`.
- `verify_figures`: `draft{MAX_PROBLEM_LINES, DraftReport, more_lines}`, `figures{...}`, `ledger`, `problems`, `vocab`.
- `verify_claims`: `draft`, `figures{is_blank, readings, unescaped}`, `gates{REASONS, TABLE_NOT_SHOWN, Gates, shown_codes,
  table_not_shown}`, `ledger`, `problems`.
- `verify`: `draft{DraftReport, Dropped, build_request, check_sizes, parse_report}`, `gates.Gates`, `ledger`, `problems`,
  `proposers.Proposer`, `repair{...}`, `verify_*`.

Everything exists in the own tree except the three `gates` names below.

## 2. Claims checked

### HOLDS

- a1: 9 names, each at the stated line on main; load clean with the four libraries blocked (1.3, 1.4).
- Old-sandbox imports are all covered (1.1, 1.2); `ReplayCall` dropped, `ProposerResponse` renamed `Response`.
- Reference tree: `check_imports.py` 8 imports, 0 problems; 271 own imports resolve; no forbidden import (1.5).
- a2 dependency graph (1.5) and the "no forgotten heavy module" closure (1.6).
- Header (d0) claim "19 files byte for byte": replaying `repoint.py` on the sandbox files, 33 files had eligible imports;
  19 became identical to `R/reference/tree`; 14 differ. 13 of the 14 are exactly the hand-edit files of the d0 table;
  the 14th is `tests/recipes.py` (T18 residue, not in `R/reference/tree`). The import-line diffs in the hand-edited files
  are only the declared ones (`tests.word`, `ReplayCall` dropped, `ProposerResponse` to `Response`). "23 unchanged":
  not checked.
- T18 row: `MAX_CITES` 16 vs 12, `draft.py:45`, `parameters.py:257`, rows `test_verify_evidence.py:291` and `:295`
  (12 and 13 cites). `gates.py:128` is `TABLE_NOT_SHOWN` and `:278` is `Gates`. HOLDS.
- T24 note: `tables.py` has `_IGNORABLE` (155) and `_is_blank` (174); heavy `figures.is_blank` exists (276).
- T25: `cli.py` has `EXIT_OK`..`EXIT_NEEDS_ANSWERS` 0-5; `max_repairs=DEFAULT_MAX_REPAIRS` at `cli.py:143` (own `repair`).
- Residual heavy-only `Request`/`Response` API (`task=`, `.usage`, `.subject`, `ReplayCall`): in the old sandbox at
  `report.py:219-222,323-329`, `draft.py:571`, `premise.py:120`, `tests/test_report.py:150-163,440`,
  `tests/test_premise.py:17,177,409`, `tests/test_draft.py:771`; in `R/reference/tree` grep for
  `max_tokens|image_sha256|.usage|usage=|.subject|subject=|ReplayCall|task=` returns 0 hits. The b2 layer covers them.
- Heavy ledger helpers `place`, `sentences`, `short_label`, `MAX_FACTS` are used only by heavy `report.py:49`,
  `inputs.py:31`, `readers/docx.py:65`; none of the T18-T25 sources uses them (grep of the five sources: 0 hits).
  Own ledger has none of them. No gap.

### WRONG or UNVERIFIED

**W1. (e) T20, RULES.md line 412: "TABLE_NOT_SHOWN (`:128`) only; the other three are heavy-only: do not import them
(the old notes already replace them)". Verdict: wrong.**
- `TABLE_NOT_SHOWN` is the same name with another type. Heavy `gates.py:76` is a sentence (str) and heavy
  `verify_claims.py:615` prints `f". {TABLE_NOT_SHOWN}"`. Own `gates.py:128` is
  `Final[Mapping[BlockerCode, tuple[str, str]]]`. A literal port prints a dict repr; ruff and the import gate do not
  see it. Pytest sees it only if a test asserts that sentence.
- `grep -c "shown_codes\|table_not_shown\|REASONS" final.json` = 0. No T18-T38 note replaces them. The T20 note
  says only `check_claims(report, ledger, closed, gates)`. The heavy code uses `REASONS` (127), `shown_codes` (319),
  `table_not_shown` (312) to word `_why` and `_left_out`.
- Own use of the table: `gates.py:420` `text, clearing = TABLE_NOT_SHOWN[code]` (a template with placeholders and
  the input that clears the blocker); `gates.py:238` says the same.
- Fix: say that T20 must not import `TABLE_NOT_SHOWN` as a string; name the own table (indexed by blocker code, gives
  `(text template, clearing input)`) and say what replaces `REASONS`, `shown_codes`, `table_not_shown` in `_why`
  and `_left_out`; add the heavy test rows that fail with the heavy `Gates`
  (`GateVerdict`, `SHIP_BLOCKERS`, `CAUSAL_BLOCKERS`, `ACTIONS`) to the T20 list.

**W2. (c)7 and (d0), RULES.md lines 227-228 and 243-247: "heavy file, then `repoint.py`". Verdict: wrong as a recipe.**
- `repoint.py` has `OWNED = errors|ledger|problems|repair|fence|vocab|readers\.text|readers\.docx` and the pattern
  `^(\s*)from analyst_iv\.(OWNED) import`. On the heavy `verify_evidence`, `figures`, `verify_figures`,
  `verify_claims`, `verify` and their tests, the 8 owned modules are re-pointed, but `analyst_iv.draft`, `.figures`,
  `.gates`, `.verify_*` and `from analyst_iv import figures, verify_figures` stay. `check_imports.py` then reports about
  37 problems.
- The gate is loud, so this is not silent; but a writer who follows (c)7 literally has a red gate on every T18-T25
  task. T19-T25 are exactly the files that import their sibling modules.
- Fix: extend `OWNED` and the pattern with the sibling modules of slice 2 (`draft|figures|gates|verify_evidence|
  verify_figures|verify_claims|verify|parameters|...`) and the `from analyst_iv import x, y` form, or add a step
  "re-point the sibling modules" to (c)7 and to T18-T25.

**W3. (a1) RULES.md line 70 `Response(text, model=None)` and (d0) line 266 `Response(text, model="replay")`. Verdict: wrong.**
- Main: `@dataclass(frozen=True, kw_only=True)` on `Response` (`proposers.py:33`) and `Request` (`:25`).
- `Response('x', model='replay')`: `TypeError: Response.__init__() takes 1 positional argument but 2 were given`;
  `Request('mapping','s',(),{})`: same `TypeError`. `R/reference/tree` writes the keyword form (`tests/test_report.py:151`
  `Response(text=text, model="replay")`).
- Fix: write `Response(*, text, model=None)` and `Response(text=..., model=...)`.

**W4. "A gate refuses any other" (RULES line 29) and REV8 line 126 "a script lists every `analyst_iv` import of `src/` and
`tests/`". Verdict: holds in the plan, unproven in the committed repository.**
- RULES (g)0 moves `check_imports.py` and `check_headers.py` to the plan's tools directory, and T37's shell checks are
  "not committed". After replay, the only committed guards are `tests/test_independence.py`: the direct-import AST scan
  (referee, numpy, scipy, yaml), the `assigns` scan, and a subprocess load test with `IMPORTED = ("proposers",)`
  (lines 157-172).
- Mutation in a copy (`exp3`): added `from analyst_iv.readout import EXIT` to `report.py`. `test_independence.py`:
  27 passed (not caught). `check_imports.py`: caught (`analyst_iv.readout.EXIT is not in the allowed list`). With
  yaml and referee blocked, `import analyst_iv_diagnose.report` raises `ModuleNotFoundError: import of yaml halted`; with
  nothing blocked (the baseline venv, which has both) it loads and pulls in both. CI installs only
  `../analyst-iv[llm]` and the project (`ci.patch`), so a path that is run in CI would fail loudly, but only a path
  that a test runs.
- Fix: either commit the check (a small test of `test_independence.py` that applies the allow-list to `src/` and
  `tests/`), or widen the committed subprocess test to import every `analyst_iv_diagnose` module with the libraries
  blocked, or say in (a1) that the list is enforced only while the plan is built.

**W5. `check_imports.py` docstring versus behaviour. Verdict: wrong for relative and dynamic forms.**
Mutations in `R/tmp-imports/mut/`:
- Caught (exit 1): `from analyst_iv.draft import Request` inside a function; the same under `TYPE_CHECKING`;
  `from analyst_iv import proposers`.
- Not detected (exit 0): `importlib.import_module("analyst_iv.ledger")`, `__import__("analyst_iv.draft")`,
  `exec("from analyst_iv.mapping import x")`, a string that holds an import, and a relative import `from .. import x`.
  `imports()` records only `ast.ImportFrom` with `node.level == 0` and `ast.Import`; the docstring says "a relative
  import that reaches out of the package" is refused.
- Reference tree: no dynamic import of `analyst_iv`; the only `importlib` use is `tests/case_data.py:78-79`
  (the case's own scripts). So no live harm.
- Fix: refuse `node.level > 0` with `node.module is None or` an upward reach, or delete the sentence; say that dynamic
  imports are out of scope (the `assigns` scan of `test_independence` covers attribute writes only).

**W6. T18-T25 test files import more heavy things than the rules list. Verdict: unverified (gaps).**
Heavy test imports, found by the closure script, that RULES (e) does not name:
- `test_verify_evidence.py`: `analyst_iv.computed`, `tests.clean_export`, `tests.referee_runs`.
- `test_verify_figures.py`: `computed`, `referee_bridge`, `tests.referee_runs.clean_run`, `tests.test_draft.renamed` (own
  `tests/test_draft.py` has no `renamed`; heavy has it at `:523`). The rules mention only `computed`, `referee_bridge`.
- `test_verify_claims.py`: heavy `gates.{ACTIONS, CAUSAL_BLOCKERS, SHIP_BLOCKERS, TABLE_NOT_SHOWN, Gates, GateVerdict}` and
  `verify_claims.{CAUSAL_WORDS, SHIP_WORDS, ship_wording, wording_faults}`.
- `test_verify.py`: `computed`, `gates.compute_gates`, `readers.csv`, `referee_bridge`, `Feedback`, `ProposerResponse`,
  `report.{Readout, escape_prose, missing_blockers, render_markdown}`, `tests.clean_export`, `tests.referee_runs`. T25's
  row lists part of this; own `report.py` has no `Readout`.
The gate would catch every one of them (no `analyst_iv.computed` home), so they cost a rework, not a silent error.
Fix: list them in the T18-T25 rows, with what stays or goes for each.

**W7. Own `Sentence` versus heavy `verify_evidence` (T18). Verdict: wrong if T18 is taken as "heavy file plus repoint".**
Experiment `exp/`: heavy `verify_evidence.py` re-pointed (with `MAX_CITES` from `parameters`) plus heavy
`test_verify_evidence.py` with the `computed`/`referee_runs`/`clean_export` imports and the one real-run test cut.
Result: 56 failed, all `TypeError: Sentence.__init__() got an unexpected keyword argument 'from_image'`. Own `Sentence` has no
`from_image`, `label`, `test`, `claim`; the heavy `sentence()` helper builds `Sentence(from_image=...)`; heavy
`verify_evidence._images` reads `sentence.from_image` (the image rule is among the 8 dropped). It is an
adaptation, not a missing module, but the T18 row names only `MAX_CITES` and the 4 imports.
Fix: add to the T18 row: `_images`/the V3 image rule is dropped; the `sentence()` helper of the test builds the own
`Sentence`; list the rows that go.

**W8. (a1) RULES lines 76-80, "draft, mapping, verify, report, readout, referee_bridge (Referee, numpy, scipy and
yaml stay out of slice 2)". Verdict: imprecise.**
Under the four-library block, `draft`, `report` and `verify` of main load (1.4); only `mapping`, `readout`, `cli`,
`__main__` (yaml) and `referee_bridge` (referee) do not. The real reason for not importing `draft`, `report`, `verify`
is that slice 2 owns its own, different modules of the same names. Fix: say that.

**W9. `text_block` (RULES line 71) "The content block type of the SDK". Verdict: nit.** `text_block` is a helper returning a
plain dict (`proposers.py:42`), not a type.

**W10. (e) T20 and the `replay_origin` note in T25. Verdict: unverified.** RULES line 415 says `diagnose` sets
`replay_origin="hand-written"` "when `--replay` is given"; the mechanism is not given. `isinstance(proposer,
ReplayProposer)` adds an import in `diagnose.py`; the names are already allowed. Not checked in the reference
tree beyond that.

## 3. What the rules do not cover (also in the structured result)

- The T18-T25 test-side imports of W6, and `tests.referee_runs`, `tests.clean_export`, `tests.test_draft.renamed`.
- `Sentence` fields of W7.
- `ReplayProposer`: `replay_origin`, and a `ProposerError` of an exhausted replay: signatures and messages are only
  name-checked (h-12 says so).
- Whether T19 should keep `figures.read_figure` and `NumberFormatError`: in the heavy tree their only consumers are
  `readers/csv`, `readers/docx`, `readers/image` (not slice 2 modules), and `tests/test_figures.py`,
  `tests/test_verify_figures.py`. Own readers use neither (grep of `R/reference/tree/src`: 0 hits). Under the project
  rule this is a question for T19, not answered by the rules.

## 4. Not checked

- `check_headers.py` on the 14 pairs.
- `AnthropicProposer` live (no network allowed).
- T26-T38 build details beyond the import names; `ruff` on any T18+ file; the CI job; the "23 files unchanged"
  count; signatures of main's proposers beyond `Request`, `Response` and `AnthropicProposer.__init__(self, *, model=DEFAULT_MODEL,
  effort="high", client=None)`.
- The contract/design text: only the T24 report passage (contract has no passage display; the heavy `report.py`
  `_held`/`_passages` are not in own `report.py`, which is outside the imports lens).

## 5. Files

- Review: `P/rebase/review-imports.md`.
- Scratch: `P/rebase/tmp-imports/` (scripts and experiment copies).
