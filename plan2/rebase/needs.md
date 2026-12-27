# Needs: what T18 to T38 take from the heavy slice 1 that main lacks

Analyst: needs. Base: main (analyst-iv 12 modules, 1,100 source lines, 101 tests, all pass in
`baseline2/venv`). Heavy: the 70-module tree the plan was written against.
Paths: `P` = `.../scratchpad/plan2`, `H` = `P/base/analyst-iv/src/analyst_iv` (heavy),
`M` = `P/base2/analyst-iv/src/analyst_iv` (main), `S` = `P/sandbox/analyst-iv-diagnose` (T00 to T17 on heavy),
`T` = `P/rebase/tmp-needs` (my experiment files).

Evidence rule: "measured" means a command I ran in this session (wc, diff, a subprocess import, a reader
run). "final.json" means a figure taken from `P/final.json` from the earlier build; T18 to T38 are not built,
so those figures were NOT re-measured. "Not checked" says what I did not run.

## 0. Corrections to the task statement

- T00 (not T37) patches `.github/workflows/ci.yml` (`modifies_existing` of T00). T37 patches the root `README.md`
  (3 places). Main's README has the three anchors (analyst-iv row line 13, sentence line 17, first bullet line 21);
  T37's exact context lines are not in final.json and are not checked.
- Among T18 to T38 only T19's three items use `copy` (final.json); the other heavy-derived items are already
  `file` (whole quote). The marker problem is therefore 3 files in T18 to T38, plus 3 built ones (T00
  conftest, T09 `tests/blanks.py`, T16 `tests/schemas.py`). The bigger problem is not the marker but that the
  imported modules do not exist (section 1, last table).

## 1. What T18 to T38 copy or derive from the heavy tree

Replay tool (read, `P/tools/replay_plan.py`): `copy` does `copyfile(root/SRC, root/DEST)` then `git apply`
(lines 235 to 246). It raises "copy source ... does not exist at this point of the plan" when SRC is missing and
"patch for the copy ... does not apply" when SRC exists with other content. On main, SRC is missing for every heavy-only
file and different for every same-name file.

Heavy sizes: `wc -l` now. Main diff: changed lines (`diff | grep -c '^[<>]'`) now. "none" = main has no file of that name.

| Task | Heavy file (lines) | Form now | Kept / adapted / dropped (final.json) | Tests that travel (heavy lines) | Main same-name file (diff) |
|---|---|---|---|---|---|
| T18 | `verify_evidence.py` (181) | file | 6 kept, 3 adapted, 8 dropped, 1 new; header 4; ~150 lines after | `test_verify_evidence.py` (513): 32 stay, 4 adapt, 21 go; ~700 test lines | none (V1, V2 live inside main `verify.py` 184) |
| T19 | `figures.py` (694) | copy | 94 definitions same, 3 adapted, 1 new; ~723 after; diff 68; header 25 | `test_figures.py` (1,080): 435 rows unchanged, 8 adapted; ~1,086; diff 70 | none |
| T19 | `verify_figures.py` (347) | file | 13 kept, 4 adapted; header 6 | `test_verify_figures.py` (1,079): copy, ~878 after, diff 293 (0.33) | none |
| T20 | `verify_claims.py` (800) | file | 30 kept (engine), 13 adapted, 19 dropped, 1 new of 62; 17 new word classes (~55 lines each); ~650 lines after | `test_verify_claims.py` (1,850 lines; "596" in final.json is a case count): 264 stay, 97 adapt, 235 go; ~1,500 | none |
| T21, T30, T32, T36 | `verify_claims.py` re-quoted whole (T21 adds ~430 lines) | file | (inherits T20) | their own tests | none |
| T24 | `report.py` (1,193), re-quoted whole; final-text check and `missing_blockers` are "slice 1's mechanism adapted"; `tables.py` takes `figures.is_blank` | file | core kept (escaping, entry cuts, provenance, attempts, atomic write, V8 final-text check) | `test_report.py` (2,445) | `report.py` 72 (1,245 changed) |
| T25 | `verify.py` (87) | file | `drop_failed` same; `DraftOutcome`, `run_draft`, `verify` adapted; header 3 | `test_verify.py` (608): ~185 lines, 8 tests | `verify.py` 184 (245 changed); `test_verify.py` 211 (747 changed) |
| T25 | `cli.py` (172) gains `--brief`, `--replay`, `--model` | file (built in T10, patched in T25) | the proposer factory "is slice 1's" | `test_cli.py` (498) | `cli.py` 56 (194 changed); imports yaml and referee |
| T25 | replays `clean.json`, `blockers.json`; T36 `retention.json` | file | "slice 1's ReplayProposer format": `{format: analyst-iv-replay/1, origin: hand-written, calls: [{task: map\|draft, text}]}` | `test_proposers.py` (558) | main `ReplayProposer` reads `{"mapping": [...], "draft": [...]}`: different |
| T33 | `readers/retention.py` refuses with `analyst_iv.errors.InputError` | file | (new, uses heavy `errors`) | | `errors.py` none (main raises `ReadError(ValueError)` in `documents.py`) |
| T00 (built) | `tests/conftest.py` (38) | copy, empty diff | byte-identical | | main `conftest.py` 15, 45 changed lines |
| T00 (built) | `tests/test_independence.py` (154) | file | 93 of 174 lines differ | | main 20 lines, 162 changed |
| T09, T16 (built) | `tests/blanks.py` (29), `tests/schemas.py` (49) | copy, empty diff | byte-identical | | none |

The modules the heavy files import, which main lacks (measured with grep of the imports of each file):

| Imported by | Heavy module (lines) | On main |
|---|---|---|
| verify_evidence, verify_figures, verify_claims, verify | `draft.py` (444): MAX_CITES, MAX_PROBLEM_LINES, DraftReport, Sentence, first_lines | main `draft.py` 133, other content; slice 2's own `draft.py` exists since T16 |
| verify_evidence, verify_figures, verify_claims, verify | `problems.py` (59): `Problem(code, where, message, repairable)`, `Question` | none; main has `verify.Problem(index, rule, message)` |
| all four | `ledger.py` (199): `Entry` with text, file, location, withheld; `ENTRY_ID`, `is_entry_id`, `Fact`, `build_ledger`, `MAX_FACTS` | main `ledger.py` 59: `Entry(id,key,label,value,unit,source,trust)`, no text, file, location, withheld, no `ENTRY_ID` |
| verify_figures, figures | `vocab.py` (22): `Unit` | none |
| verify_claims, verify | `gates.py`: REASONS, Gates, shown_codes, table_not_shown | none (heavy-only); T20 replaces the lists that read it |
| verify | `repair.py` (144): `run_with_repairs`, `Attempt`, `AttemptLog`, `DEFAULT_MAX_REPAIRS`, `AnswerError` | none (main `draft_report` repairs inline, feedback as notes in content) |
| verify, cli | `proposers.py` (273): `propose(request, feedback)`, `ProposerResponse`, `ReplayProposer.from_files` | main 137: `propose(request)`, `Response`, `from_file`; stage literal `mapping` or `draft` |
| readers, inputs, retention | `errors.py` (17) `InputError`, `fence.py` (54), `readers/text.py` (92), `readers/docx.py` (678) | none |

Slice 2's T00 to T17 sources import (measured count in `S/src`): `errors.InputError` 6, `problems.Question` 3,
`fence` 2, `vocab.Unit` 1, `repair.*`, `readers.text.*`, `readers.docx.read_docx`, `ledger.Entry/Ledger/Fact/InputRecord/build_ledger`,
`proposers.Proposer/Request`. Of the nine "imported" modules only `ledger` and `proposers` exist on main, and both differ.

## 2. (a) Which files lose the copy marker, and what the plan grows by

Every `copy` whose SRC is heavy-only fails on main. There is no way to keep a marker without putting the heavy
file into main (forbidden: slice 1 is not edited).

| Block | Whole quote (lines) | Marker block now (lines) | Growth | Source |
|---|---|---|---|---|
| T19 `figures.py` | ~723 | ~100 (diff 68 plus context) | +620 | final.json, not re-measured |
| T19 `tests/test_figures.py` | ~1,086 | ~100 (diff 70) | +985 | final.json, not re-measured |
| T19 `tests/test_verify_figures.py` | ~878 | ~330 (diff 293) | +550 | final.json, not re-measured |
| **T18 to T38 total** | | | **about +2,150 (range 2,000 to 2,300)** | |
| T00 `conftest.py` | 38 | ~3 | +35 | measured (heavy 38 lines) |
| T09 `tests/blanks.py` | 29 | ~3 | +26 | measured |
| T16 `tests/schemas.py` | 49 | ~3 | +46 | measured |
| built tasks total | | | about +110 | |

Not marker-driven, but forced by the same cause (main lacks the modules the quoted files import). Heavy sizes, measured:

| Added to slice 2 | Heavy lines | Needed because |
|---|---|---|
| `errors`, `vocab`, `fence`, `problems`, `repair`, `readers/text` | 17 + 22 + 54 + 59 + 144 + 92 = 388 | imported by T02 to T25 files; main has none of them |
| light Word reader | about 100 (measured 102 for the version with two refusals) | main `documents.py` is text only (section 5) |
| ledger shape (text, file, location, withheld, `Fact`, `build_ledger`) | heavy `ledger.py` 199, not sized for slice 2 | main `Entry` has none of these (owned by the ledger analyst) |
| **source subtotal** | **about +490 (plus ledger)** | |
| tests of these | 150 to 490, depending on how much of `test_repair` (282), `test_fence` (104), `test_reader_text` (102) earns its place | CLAUDE.md cut rule |

Total: about +2,150 (T18 to T38) + 110 (built) + 490 source + 150 to 490 tests = about 2,900 to 3,250 lines more in the
finished plan than with the markers and heavy base. Only the first term is in T18 to T38.

The `file`-form items (verify_evidence, verify_figures, verify_claims, verify, their tests) are already whole
quotes: no growth. What changes is only provenance: their `# copy:`/`# same:`/`# adapted:` header hashes (8 hex
digits) can no longer be checked against a tree that is not in the repository.

Consequence for the copy-drift test (`S/tests/test_copy_drift.py`, 120 lines, read now): it reads
`ROOT/<origin>` of each `# copy:` header and hashes definitions. After the rebase the only origin that exists is main.
Of the seven files with a `# copy:` header (cli, draft, inputs, quotes, report, tables, readers/table), none
copies from a main file except possibly definitions in main's `verify.py` (`numbers_in`, `_supported`, `APPROXIMATE`, `_CAUSAL`:
the figure and word scanners are heavy-derived and do not use them; not checked whether T18 to T25 reuse any).
The second test of that file (a test support module that main's `tests/` also has is byte-identical) would compare
`conftest.py` with main's 15-line file and fail by construction. Under CLAUDE.md both go: nothing breaks without
them once nothing is copied from a living tree. Provenance becomes a prose line "derived from heavy tree commit d9a6907".

## 3. (b) What main's three files say that T00 must be built on

### `tests/conftest.py` (main, 15 lines, read now)
Only two fixtures (`fixture_dir`, `spec_path`) pointing into `referee/tests/data/hybrid_offer_page_5000` and
`referee/examples/offer-page-results.yaml`. It has NO autouse isolation: no credential scrub, no `HOME` redirect,
no socket guard. T00 says "copy, empty diff, byte-identical"; that is false and would also drag in two Referee fixtures that
slice 2 must never read. So:
- slice 2's `conftest.py` is a `file` block (the 38-line heavy guard: delete `ANTHROPIC_*` and `*_proxy`, set `HOME`,
  `USERPROFILE`, `XDG_CONFIG_HOME` to tmp, `socket.connect/connect_ex/sendto/getaddrinfo` raise `pytest.fail`);
- main gives nothing to be "in step" with, so the byte-identical test is deleted;
- the guard is slice 2's property: it needs its own test (heavy test_independence has a fresh-pytest-run half; keep one).

### `tests/test_independence.py` (main, 20 lines, read now)
One test `test_project_never_mentions_the_lab`: scans `pyproject.toml`, `src/**/*.py`, `tests/**/*.py` for
`"analytics" + "_lab"` and `"analytics" + "-lab"`. There is no `imports()` helper, no numpy, scipy, yaml ban, no
referee ban, no assignment scan, no guard test, no nine-imports test. Slice 2's version (260 lines in `S`, 93 of 174
differing from heavy) must therefore be a `file` block with its own helpers, and it changes in four places:

| Part of the slice 2 test | Built on heavy | Must now be |
|---|---|---|
| "Nine imports" (`IMPORTED` = vocab, errors, ledger, fence, problems, proposers, repair, readers.text, readers.docx; subprocess with `referee, numpy, scipy, yaml, anthropic` set to None) | nine modules | the modules slice 2 really takes from `analyst_iv`. Measured with `-I` and `sys.modules[x] = None` for referee, numpy, scipy, yaml, anthropic: `ledger`, `proposers`, `documents`, `verify`, `draft`, `report` IMPORT OK; `readout`, `mapping`, `cli`, `referee_bridge` FAIL ("import of yaml halted"). So the list is two (ledger, proposers) or at most six, never the nine; `analyst_iv.cli` must not be imported or wrapped |
| Needle test (scan rows that must find their needle, so the scan is not vacuous; `assigns` + 9 rows: no assignment to an `analyst_iv` attribute) | heavy helpers | same rows, helpers quoted in slice 2's file; the row for `readers.*` goes (nothing imported from there) |
| Credential/network guard test | copied from heavy | slice 2's own file, built on its own conftest |
| Names slice 2 must not mention | `analytics_lab`, `referee`, `numpy`, `scipy`, `yaml` | unchanged. Note main's `documents.py` imports defusedxml; `mapping`, `readout`, `cli`, `referee_bridge` import yaml and referee, so "never imports yaml" holds only while those four stay unimported |

### `.github/workflows/ci.yml` (main, 201 lines, read now)
`grep -i analyst` finds nothing: no analyst-iv job, no `analyst_iv` output, no filter. Heavy base had them at
lines 35, 46, 48, 53, 60 to 61, 68 and a job at 207 to 220 (diff of the two files, run now). So T00's patch has no "slice 1 job" to
sit after, and its context lines (the first line of the filter, the all-true lines) do not exist.
It must be re-anchored on main's text:

| Place on main | Line(s) | T00 change |
|---|---|---|
| `changes.outputs` | 31 to 34 (lab, referee, tracewright, specwright) | add `analyst_iv_diagnose` after specwright |
| initial flags | 45: `lab=false; referee=false; tracewright=false; specwright=false` | append `; analyst_iv_diagnose=false` |
| all-true lines | 47 and 51 to 53 | append `; analyst_iv_diagnose=true` |
| per-folder `if` lines | 54 to 58 (specwright's: `'^\(specwright\|referee\|tracewright\)/'`) | add `if echo "$files" \| grep -q '^\(analyst-iv-diagnose\|analyst-iv\)/'; then analyst_iv_diagnose=true; fi` |
| echo block | 60 to 65 | add `echo "analyst_iv_diagnose=$analyst_iv_diagnose"` |
| new job | after specwright (184 to 201) | `analyst-iv-diagnose-quality-gate`; install `python -m pip install uv && uv pip install --system -e '../analyst-iv[llm]' -e '.[dev]'`; `ruff check src tests`; `python -m pytest -q`; working-directory `analyst-iv-diagnose`; Python 3.12 |

Template: specwright's job (sibling installs first, `-e ../referee -e ../tracewright -e '.[dev]'`). No `../referee` install is
needed because slice 2 imports only `ledger`/`proposers` (and, if kept, `documents`), none of which import referee
(measured above). A change to slice 1 on main triggers no CI job today, so the design's sentence "CI runs slice 2's job on any change under analyst-iv/" is a new
trigger, not a reuse. Top-of-file comment lines 14 to 15 differ between heavy and main; irrelevant to the patch.

## 4. (c) Facts the design, contract and task list assume that are false on main

Design = `D/2026-12-02-analyst-iv-diagnose-design.md`, contract = `D/...-contract.md` (line numbers read now).

| Where to amend | Sentence now | On main |
|---|---|---|
| Design, header line 3 | "Depends on the merge of slice 1 (T00 to T24 merged, T25's outcome recorded or stated open)" | slice 1 on main is 12 modules; no T-numbers; T25 is not a concept there. Replace by "depends on main at 07c17df" |
| Design 2, row 6 (line 25) | "about 3,600 source and 7,900 test lines (31% of slice 1)" | slice 1 is 1,100 source lines; the percentage and the "18 lines added, 13 removed in three slice 1 files" (not taken) have no object |
| Design 3, line 35 | "Today `analyst-iv/` holds `docs/` only"; counts "from a tree rebuilt from slice 1's plan at commit d9a6907, under Python 3.13" | main's `analyst-iv/` holds code; main pins `>=3.12,<3.13`; the tree is the heavy one |
| Design 3, line 37, "Imported" | the nine modules; "load in 0.1 to 0.15 s, add only docx, lxml and typing_extensions"; "the two readers also load `analyst_iv.figures`" | seven of the nine do not exist; `documents`/`ledger`/`proposers` load without docx or lxml (they are not installed in main's venv: measured `importlib.metadata`); the readers' import of `figures` is heavy-only |
| Design 3, line 37 | "`--model` defaults to slice 1's `DEFAULT_MODEL`" | name exists (`proposers.py:13`, value `claude-opus-5-5`, same as heavy), main's `cli.py:28` hard-codes the literal and has no proposer factory |
| Design 3, "Copied (eleven)" table | draft 444, verify 87, verify_evidence 181, verify_figures 347, figures 694, verify_claims 800, report 1,193, inputs 237, readers/csv 257, mapping 1,320, cli 172 | none of the 11 exists on main with the heavy content; main has same-name `draft`, `verify`, `report`, `mapping`, `cli` of 133, 184, 72, 215, 56 lines. "About 4,300 source and 9,000 test lines copied" is now "derived from a tree outside the repo" |
| Design 3, line 54 | "`conftest.py` (network and environment guard) and `schemas.py`" copied | main's conftest is a 15-line Referee-fixture file; `schemas.py` does not exist on main |
| Design 3, line 55 and design 11, line 160 | "Kept in step by hand ... One parametrized test hashes the source of the definitions each copy kept" ("Copy drift") | nothing to hash against; drop the test (section 2) |
| Design 3, line 56 | CI job "in the commit with the first code and after slice 1's job" | main has no slice 1 job (section 3) |
| Design 9, line 137 | "The proposer interface (`propose(request, feedback)`) is slice 1's, imported; its `Task` literal (image, map, draft)" | main: `propose(request)`, `Request.stage: Literal["mapping","draft"]`, no feedback, no image stage; feedback must travel inside the request content (as main `draft_report` does with notes) |
| Design 10, line 144 | "Exit statuses as in slice 1: 0 ok, 1 ..., 2 ..., 3 internal, 4 the model, 5 questions" | main `readout.EXIT` = ok 0, partial 1, needs_answers 2, error 3; a model error is 3; there is no 4 or 5 |
| Design 11, line 161 | "slice 1's network and environment guard with one test" | main has no guard (section 3) |
| Design 12, line 172 | "Slice 1 merged (T00 to T24) ...; the copies name the merge commit" | replace by "main at 07c17df" |
| Design 13 (lines 186 to 197) | "slice 1's measured modules (11,598 source lines, 3,138 collected tests, 25,427 test lines, 26 task sections)"; "eleven copies (4,290 at slice 1's size)" | main: 1,100 source lines, 101 tests (baseline output: "101 passed", ruff clean); the size table must be re-derived |
| Design 15, line 210 | "Slice 1 is not proven live (T25); the copies inherit its untried behaviour" | main's slice 1 has no T25; the claim "never run live" stands, the inheritance does not |
| Contract 1, line 7 | "D1, D2 and D4 are slice 1's V1, V2 and V6" | main has V1 to V8 in one 184-line `verify.py`, but D1, D2, D4 are implemented in slice 2's `verify_evidence`/`verify_figures`/`verify_claims`, which are heavy-derived; say "heavy slice 1's" or drop the crosswalk |
| Contract 3.2, line 104 | "An entry is slice 1's `Entry`: `id`, `label`, `text`, `value`, `unit`, `file`, `location`, `trust`, `withheld`" | main `Entry` = `id, key, label, value, unit, source, trust`; no text, file, location, withheld |
| Contract 3.2, line 112 | `pp`: "slice 1's convention: -0.085859 is quoted as -8.59 pp" | main has no `pp` anywhere (grep of `M/*.py`: no hit); the convention is in heavy `figures.py` (lines 25, 29, 76), i.e. slice 2's own copy |
| Contract line 30 | "a copy of slice 1's figure scanner with the diff of design section 3 applied" | the scanner is a whole quote, not a copy |
| Contract line 314 | "as slice 1's `check_sizes`" | not on main |
| Contract line 385 | "`N-day` forms exempt from the figure scan, as in slice 1" | `figures.py` is heavy-only |
| Contract line 390 | D4 "(slice 1's V6)" | main V6 exists in `verify.py`, but D4's code is `verify_figures` |
| Contract line 424, 448, 454 | "the engine of slice 1 reads each sentence as a person reads it"; "as slice 1 writes its statement from its gates"; "(slice 1's V8 mechanism)" | engine = heavy `verify_claims`; gates = heavy-only; V8 on main is "blocker X never mentioned" (`verify.py` 176 to 183), a different mechanism |
| Contract 2.1 (Brief rows, line 39) | "a Word brief needs `--header`", "a Word table becomes parsed cell facts, citable in the premise only (D3)", "the door's caps" | needs slice 2's own Word reader giving per-cell facts with locations; main's `read_document` gives text only (section 5) |
| Task list T00 | "`conftest.py` copy, empty diff, byte-identical" | false (section 3) |
| Task list T00 | `pyproject.toml` `dependencies = []`, `llm` via `../analyst-iv[llm]` | main's package already declares `pyyaml>=6,<7`, `defusedxml>=0.7,<1`, `anthropic>=1.12,<2` (extra `llm`); slice 2 must declare `defusedxml>=0.7,<1` itself if its reader imports it, and `python-docx>=1.2,<2` in dev if its tests build Word files (section 5) |
| Task list T18 | `analyst_iv.problems.Problem(code, where, message, repairable)` | main `verify.Problem(index, rule, message)`; slice 2 owns `problems` |
| Task list T25 | `run_draft` "over analyst_iv.repair", replays with `format: analyst-iv-replay/1` and tasks `map`/`draft`, `ReplayProposer.from_files` | no `repair`; replay is `{"mapping": [...], "draft": [...]}`, `ReplayProposer.from_file` (singular, object of lists) |
| Task list T33, T36 | `InputError`, `proposers.ReplayProposer` with the heavy format | `ReadError` on main; slice 2 owns `errors` |
| Task list T37 | README import list "of the nine modules" | the count changes with section 3 |

Not false on main: Python 3.12 (main pins `>=3.12,<3.13`), ruff E,F,I,B,UP at 100 (main's config used by me on `light_docx.py`: pass),
`DEFAULT_MODEL` as a name, `[llm]` extra.
Not checked: the Python version of the 3.13 tree counts; whether T01 to T17 text outside the quoted blocks says "slice 1's"
(owned by the seams analyst); the contract lines that say "slice 1" in prose without naming a module.

## 5. (d) The size of the Word reader

Heavy `readers/docx.py` is 678 lines and needs python-docx, lxml, heavy `figures.read_figure`, heavy `ledger` (`Fact`, `MAX_FACTS`,
`short_label`) and `errors.InputError`. It has 20 test functions in `test_reader_docx.py` (1,278 lines) plus `docx_builder.py` (232).
Main's `documents._docx_text` (93-line module) is private, text only, with no locations, picture count or part cap.

### What slice 2's tests pin about Word input (read in `S/tests`)
| Test | Behaviour pinned |
|---|---|
| `test_inputs.py` BRIEFS "word" row (about lines 293 to 311) | facts `("Installs fell on iOS after the 5.2 release.", "paragraph 1")`, `("The onboarding changed in 5.2.", "paragraph 2")`, `("iOS", "table 1, row 1, column 1")`, `("1,021", "table 1, row 1, column 2")`; compared as `(text, file, location, trust)` with trust "parsed"; kind "docx"; text of the role is ""; note `("brief.docx: 2 picture(s) not read",)` |
| `test_inputs.py` line 375 to 377 | a one-paragraph Word brief: 1 fact, 1 entry, no notes |
| `test_inputs.py` lines 204 to 207 | bytes `b"not a word file"`: exact message "brief.docx: is not a Word (.docx) file: it does not start with the ZIP signature 'PK'; open the original in Word and save it as .docx" |
| `test_diagnose.py` lines 375 to 384 | Word brief with one picture: `diagnosis.notes == ("brief.docx: 1 picture(s) not read",)` |
| door-level, not the reader | `big.docx` limit message (line 172 to 174), `header.docx` unsupported for the header role (line 123) |

No test asserts `Fact.value` or `unit`, a tracked change, hidden text, header, footer or comment text. T18 to T38 add no Word test (only T25's
`--brief` wiring and T37's README list). Not checked: whether the contract needs a typed `value` on parsed brief entries
(`verify_figures.py:196` reads `entry.value`/`unit` of entries; a brief paragraph is quoted text in the premise only, D3).

### Prototype and measurement
`T/light_docx.py`: 102 lines, stdlib zipfile + defusedxml, `ruff check` clean with main's config (rules and line length 100). 98 lines
read the body (`w:p` numbered including empty ones, `w:tbl` with gridSpan-aware column numbers, nbsp to space, control characters
stripped, pictures counted as `a:blip` + `v:imagedata` outside `mc:Fallback`, 20,000,000-byte part cap, the PK/OLE2 refusals); the 4 extra
lines refuse tracked changes and direct hidden text (a first version of those 4 lines was wrong: `any()` over a generator of iterators is always true, caught
because all five good fixtures were refused; fixed and re-run).

Heavy reader run in the old sandbox venv (python-docx 1.2.0, lxml 6.2.1), light reader in main's venv, on generated fixtures:

| Fixture (`T/fix`, `T/fix2`) | Heavy | Light (with 2 refusals) |
|---|---|---|
| `old_test.docx` (2 paragraphs, 1-row table, 2 pictures), `one.docx`, `pic1.docx`, `notword.docx`, `rich.docx` (empty paragraph, merged cells, nbsp, tab, table between paragraphs) | facts, pictures, messages | IDENTICAL for all five (facts, pictures, error text). Only the exception class differs (`WordError` vs `InputError`) |
| `bomb.docx` (30 MB part) | refuses | refuses (same cap) |
| `entity.docx` | refuses | refuses (defusedxml EntitiesForbidden) |
| `pictures_only.docx` | refuses "has no text" | refuses "has no text" |
| `tracked.docx` | refuses | refuses (with the 2 lines; reads "kept inserted" silently without them) |
| `hidden.docx` (direct formatting) | refuses | refuses (with the 2 lines; reads the hidden words without them) |
| `equation.docx` | refuses | reads "before equation" (equation text dropped, no refusal) |
| `header.docx` | reads body and "text in the header" | reads body only |
| `comment.docx` | reads body and "a comment text" | reads body only |

### Verdict
The 678-line reader is not needed. A reader of about 100 lines keeps every behaviour that any slice 2 test pins (facts, locations,
column numbers, picture count, the `PK` refusal, the part cap and zip bomb). The five identical fixtures are the evidence; the 4 extra lines
buy the two silent-misreading cases of the table (about +4 source lines, one parametrized test of 2 rows, about 15 test lines). What a light reader loses and no
slice 2 test or contract line pins: refusal of equations, objects, charts, text boxes, header/footer/comment tables; headers, footers and
comments as facts; refusal of style-based hidden text (not run: the light reader does not parse styles); text-loss accounting; the crowd caps
(runs 10,000, blocks 20,000, cells 20,000) and `MAX_FACTS` 3,000; typed `value`/`unit` of a lone number. Design and contract contain no promise of
those: grep for tracked, hidden text, footnote, text box, header/footer, picture in both files hits only design line 49 ("images and the picture phase dropped").
Not checked: real Word-authored files (all fixtures are python-docx 1.2.0 or hand-built XML); the heavy reader's 20 tests one by one against the light reader (I tested 13 files, not the 20 functions).

Test fixtures: old tests use `from docx import Document` (python-docx) in `test_inputs.py:21` and `test_diagnose.py:17`. python-docx is not in
main's venv (measured). Option A: `python-docx>=1.2,<2` in slice 2's `dev` extra only (the two built test files stay as they are; real Word library makes the files). Option B: a
zip-based `word()` helper of about 15 to 25 lines (`a:blip` needs no media). Recommended A.

## 6. Decisions for T18 to T38 (what I recommend the plan does)

1. Quote T19's three copy items whole (+2,150 lines, final.json figures) and convert T00/T09/T16 markers the same way.
2. Replace the nine-imports test by a test over what slice 2 actually imports from main; build conftest, guard test and CI job as slice 2's own files.
3. Delete the copy-drift test and the conftest byte-identity test; state provenance in prose.
4. Write the light Word reader (about 100 lines) with tracked-change and direct hidden-text refusal; python-docx in `dev` only; `defusedxml` declared by slice 2.
5. Give slice 2 its own `errors`, `vocab`, `fence`, `problems`, `repair`, `readers/text` (388 heavy lines, cut by the CLAUDE.md rule where nothing breaks), or fold them into fewer modules.
6. Change the replay files and the proposer calls to main's format (stage `mapping`/`draft`, object of lists, `from_file`); carry the repair feedback inside the request content.
7. Amend the design and contract at the places of section 4 (the committed copies in `base2` still speak of the heavy tree).
