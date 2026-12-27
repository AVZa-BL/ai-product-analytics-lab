# Re-base rules for Analyst's IV slice 2 (package `analyst_iv_diagnose`)

Binding on every writer who re-bases T00 to T17 onto main's slice 1 and builds T18 to T38. Written by
the architect of the re-base and corrected by the lead after two adversarial reviews (`review-imports.md`,
`review-designs.md`; every correction below is marked "(lead)"). The ledger decision (b1) is written for
option A and stays open as an owner question until the owner answers; no file below depends on it except
the four named in b1. Read it whole before touching a section. Where this file and an older
section disagree, this file wins; where this file and the committed design or contract disagree,
`REV8.md` (next to this file) is the amendment and the design and contract are changed to match it
before the plan is committed.

Paths, used below as written:

- `P` = `/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2`
- `R` = `P/rebase/reference` (the reference: tree, scripts, patch; see 0.2)
- main's slice 1, read only: `P/base2/analyst-iv` (source in `src/analyst_iv`)
- the heavy slice 1, the frozen oracle, read only: `P/base/analyst-iv` (source in `src/analyst_iv`)
- the old slice 2 sandbox, T00 to T17 on the heavy base, read only: `P/sandbox/analyst-iv-diagnose`
- the sections: `P/sections/T00.md` to `T17.md`; the task list: `P/final.json`
- the baseline venv (pytest 8.4.2, ruff 0.17.8, Python 3.12.3): `P/baseline2/venv/bin/python`; call ruff as
  `python -m ruff` (the `ruff` on PATH is another version and sorts imports differently)

Evidence convention: a number or a name below was checked in this work by a command or a file read
(file:line given where it matters). What was not checked is in section (h), nowhere else.

## 0. At a glance

### 0.1 Decisions (each one is argued in the section named)

| # | Decision | Section |
|---|---|---|
| 1 | Slice 2 imports exactly 9 names from `analyst_iv`: `__version__` and 8 names of `analyst_iv.proposers`. Nothing else. A gate refuses any other. | a1, f |
| 2 | Slice 2 newly owns 8 modules (`errors`, `vocab`, `ledger`, `readers/text`, `readers/docx`, `problems`, `fence`, `repair`), 619 source lines, plus their tests, 616 lines. | a2 |
| 3 | The ledger is slice 2's own (option A). One owner question (option B) is open; the rules are written for A. | b1 |
| 4 | The model layer is slice 2's own `repair.py` over main's `Proposer`. The stage names are `mapping` and `draft`; feedback is one more content block; there is no usage and no token count anywhere. | b2 |
| 5 | The Word reader is a light one (zip and defusedxml), with two refusals; no python-docx, no lxml. | b3 |
| 6 | No copy marker, no hash, no copy-drift test. A file derived from slice 1's plan tree is quoted whole, with a prose header that a script checks. | c |
| 7 | CI: the T00 patch is re-anchored on main's `ci.yml`; the path filter keeps `analyst-iv/`, so a change to slice 1 reruns slice 2. | d, T00 |

### 0.2 The reference (the answer key for T00 to T17)

`R/tree` is the T17 end state re-based onto main: 75 files (74 Python, `pyproject.toml`). It is not
a section; it is what the 18 sections must add up to. Checked now:

- `python -m pytest -q` in `R/tree`: **1,188 passed** in 37.8 s; `python -m ruff check src tests`: all checks passed.
- `python R/check_imports.py R/tree P/base2/analyst-iv/src/analyst_iv`: 8 import lines, 0 problems, exit 0.
- `python R/check_headers.py` on each of the 14 derived source files against its heavy source: 0 problems each.
- `cd R/tree && sha256sum -c ../SHA256SUMS`: all 75 files match (the sums are regenerated after every edit of the tree).

Scripts in `R`: `check_imports.py` (section f), `check_headers.py` (section c), `repoint.py` (section d0),
`ci.patch` (section d, T00). The lead moves the first two into the plan's tools directory; until then
run them from `R`.

Collected tests per file in the reference (a re-based test file must collect the same number at its last
quote; sum 1,188): breakdown 39, case_files 9, cli 19, computed_table 77, decompose 39,
decompose_ratio 20, diagnose 20, draft 53, fence 6, funnel 20, gate_actions 17, gates 19, header 91,
hypotheses 40, independence 27, inputs 25, ledger 7, locations 181, onset 28, parameters 22, periods 93,
planted_ratio 3, premise 56, quality 40, quotes 10, rank 49, ratio_pipeline 18, reader_docx 15,
reader_table 18, reader_text 6, repair 11, report 58, tables 52.

## (a) The module map after the re-base

### a1. What slice 2 imports from `analyst_iv` (complete; each name exists on main)

Allowed list, and nothing outside it, in `src/` and `tests/`:

| Module | Name | Defined at (main) | First used | Used by | Why it cannot be left out |
|---|---|---|---|---|---|
| `analyst_iv` | `__version__` | `__init__.py:3` | T09 | `report.py` (provenance line `- Analyst's IV <version>`, JSON key `analyst_iv_version`) | Records which slice 1 produced the model calls. Droppable only by changing a pinned report line and a JSON key (`test_report.py:128`, `:432`); the contract does not promise either. |
| `analyst_iv.proposers` | `Proposer` | `proposers.py:38` | T09 | `repair.py`, `diagnose.py`, `premise.py` | The type of the model step. |
| | `ProposerError` | `:20` | T09 | `repair.py`; `cli.py` (exit 4, T25); tests | What a proposer raises when the model, or its replay, fails. |
| | `Request` | `:25` | T09 | `repair.py`, `draft.py` (T16), `premise.py` (T17) | The request. A frozen, keyword-only dataclass (`Request("mapping", ...)` raises `TypeError`); its fields are `stage` (`mapping` or `draft`), `system`, `content`, `schema` (lead). |
| | `Response` | `:33` | T09 | `repair.py`; `test_report.py` | `Response(*, text, model=None)`, a frozen, keyword-only dataclass (`Response("x")` raises `TypeError`, run by the reviewer); there is no `usage` (lead). |
| | `text_block` | `:42` | T09 | `repair.py` (the repair feedback block) | A function that builds one text content block (a plain dict), not a type (lead). |
| | `ReplayProposer` | `:54` | T09 (tests), T25 (`cli.py --replay`) | `test_repair.py`, `test_premise.py`, `cli.py` | Offline model, from a dict of lists or `from_file`. |
| | `AnthropicProposer` | `:83` | T25 | `cli.py` (the live proposer) | The live call; imports `anthropic` lazily, so no test needs the SDK. |
| | `DEFAULT_MODEL` | `:13` | T25 | `cli.py` (`--model` default) | One source for the model name. |

Not imported, on purpose: `analyst_iv.documents` (its Word reader returns one flat text with table
cells joined by tabs, no paragraph or cell identity, no refusal of tracked changes or hidden text, no
byte cap: `documents.py:42-68`; slice 2 needs located paragraphs and cells, so it owns a reader, b3),
`analyst_iv.ledger` (b1), and `draft`, `verify`, `report` (they load with Referee, numpy, scipy and yaml blocked,
measured by the reviewer, but slice 2 owns modules of the same names with another shape and content, so there is
nothing to import them for), and `mapping`, `readout`, `cli`, `referee_bridge` (yaml or Referee stay out of
slice 2) (lead). `analyst_iv.proposers` itself imports
`analyst_iv.documents`, which imports `defusedxml`; slice 1 declares it, and slice 2 declares it too because its own
Word reader imports it (d, T00). Main's `pyproject.toml` declares no dependency on Referee (`dependencies =
["pyyaml>=6,<7", "defusedxml>=0.7,<1"]`, extra `llm = ["anthropic>=1.12,<2"]`), so `pip install -e "../analyst-iv[llm]"`
needs no Referee, and `analyst_iv/__init__.py` imports nothing.

Rule: no `import analyst_iv`, no `import analyst_iv.x`, no `from analyst_iv import x` for a submodule
`x`, no star import, no assignment to an attribute of an `analyst_iv` module (the existing guard in
`test_independence.py` keeps that). A symbol is added to the list only by changing this file and
`check_imports.py` together, with the evidence that something would break without it.

### a2. What slice 2 newly owns

Creation order (a module comes after every module it imports; the order also makes ruff classify
`analyst_iv_diagnose.<name>` as first-party, which the import sort needs):

| # | Module (in `src/analyst_iv_diagnose/`) | Heavy source (`P/base/analyst-iv/src/analyst_iv/`) | Kept | Lines (own / heavy) | Task | Its test file (lines, collected) |
|---|---|---|---|---|---|---|
| 1 | `errors.py` | `errors.py` | whole | 19 / 17 | T02 | none of its own (every reader test raises it) |
| 2 | `vocab.py` | `vocab.py` | whole | 24 / 22 | T02 | none of its own (`Unit` is read by `computed_table`, `ledger`) |
| 3 | `ledger.py` | `ledger.py` | trimmed | 167 / 199 | T02 | `tests/test_ledger.py` (185, 7); the heavy file's rows travel, imports re-pointed |
| 4 | `readers/text.py` | `readers/text.py` | adapted | 74 / 92 | T02 | `tests/test_reader_text.py` (78, 6; heavy 102) |
| 5 | `readers/docx.py` | none (new, light reader) | new | 86 / 678 | T02 | `tests/test_reader_docx.py` (97, 15; heavy 1,278) and the helper `tests/word.py` (21) |
| 6 | `problems.py` | `problems.py` | trimmed | 50 / 59 | T04 | none of its own; `Problem.line` and `Question.line` are pinned by 2 parametrized rows of `test_repair.py` (T09) |
| 7 | `fence.py` | `fence.py` | whole | 56 / 54 | T09 | `tests/test_fence.py` (92, 6; heavy 104) |
| 8 | `repair.py` | `repair.py`, rewritten | adapted | 143 / 144 | T09 | `tests/test_repair.py` (143, 11; heavy 282) |

Totals: 619 source lines, 616 test lines including `tests/word.py`. T10 to T38 create no further
module of this kind.

Trims, with the evidence that nothing is missed (grep of the heavy sources of T18 to T25 for each name):

- `ledger.py` drops `MAX_FACTS`, `_LABEL_EDGE`, `_LABEL_CHARS`, `place`, `short_label`, `_SENTENCE_END`,
  `sentences`. `ENTRY_ID`, `is_entry_id`, `one_line`, `Entry`, `Fact`, `InputRecord`, `Ledger`,
  `build_ledger` stay. No heavy source of T18 to T25 names a dropped one.
- `problems.py` drops `Registered` (nothing of slice 2 reads it).
- `readers/text.py`: `read_text` no longer types a paragraph with `figures.read_figure`, nor counts
  `MAX_FACTS` (the reviewer ran the consequence, h-13: the heavy reader refused a brief of more than 3,000 facts at read
  time; now 400,000 one-letter paragraphs, 1.2 MB, build a 250 MB ledger and a 19-million-character render before the only
  remaining bound, `LEDGER_CHARACTERS = 400_000`, is looked at, and the door cap is 20 MB per file; a normal brief is
  unaffected) (lead). Consequence, stated as such: a brief paragraph that is only a number in a format the
  reader does not read (for example `1,5`) is no longer refused at the door, and a lone number has
  `value=None`. The premise reads figures from the quotation itself (contract 4.10), so the loss is the
  early refusal, not a wrong figure. Not run against the D2 rows (h-5).
- `readers/docx.py`: see b3.

Dependency graph (checked by grep of the imports in the reference): `ledger` imports `vocab`;
`problems` imports `ledger`; `readers/text` imports `errors`, `ledger`; `readers/docx` imports `errors`,
`ledger`, `readers/text`; `repair` imports `fence`, `problems`. `errors`, `vocab`, `fence` import no
module of the package. Slice 2's other modules (`inputs`, `header`, `diagnose`, ...) import these
exactly as they imported `analyst_iv.<name>` before; `d0` rewrites that.

## (b) Three decisions

### b1. The ledger: slice 2 owns it (option A)

Decision: `analyst_iv_diagnose/ledger.py`, the heavy file trimmed, imports nothing from main's ledger.

Reason, one sentence: slice 2 needs entries with `text`, `file`, `location`, `withheld`, a `Fact` and
`build_ledger` numbering `E<n>`, which main's `Entry(id, key, label, value, unit, source, trust)` and
mutable `Ledger` do not have, and a subclass would have to reach the private `_entries`, a closed `add`,
dummy `key` and `source`, and two row shapes (`rows()` with 11 keys against `to_json` with 9), while
nothing in slice 2 tests type identity with main's `Entry`.

The alternative (option B, the ledger analyst's design 2a: slice 2 subclasses main's `Entry` and
`Ledger`; files `P/rebase/tmp-ledger/final/{ledger,vocab,test_ledger}.py`, 150 lines, 12 tests, 27 of 27
mutants killed) is the literal reading of "use main's ledger". It is an owner choice (see
`owner_questions`). **If the owner picks B, more than four things change (lead; the first version of this
paragraph said "exactly four" and was wrong: the reviewer swapped the analyst's files into a copy of the reference tree
and the suite gave 4 failed, 1,189 passed).** The analyst's `Ledger` has no public `entries` tuple (read by
`tests/test_diagnose.py:97,101` and `tests/test_inputs.py:324,358`), and its `ledger.py` lacks `ENTRY_ID` and
`is_entry_id` (T18's `verify_evidence.py` imports both). So B needs, in addition to the analyst's three files
(`ledger.py`, `vocab.py`, `tests/test_ledger.py`): a public `entries` property and the two missing names in B's `ledger.py`;
`ALLOWED` in `check_imports.py` (adds `analyst_iv.ledger`: `Entry`, `Ledger`); `IMPORTED` in `test_independence.py`
(gains `"ledger"`); the collected counts (the ledger file has 12 tests, not 7, so 1,188 becomes 1,193); the
T37 README import list; and REV8 items 5, 7, 8, 16, 34, 43. The 18 sections change only where they quote those files.
The swap has to be re-run and its number quoted before B is adopted.

### b2. The model layer: slice 2 owns the repair loop over main's `Proposer`

Decision: `repair.py` is slice 2's (proposer analyst's rewrite of the heavy file); `Request.stage` is
`mapping` for the premise (T17) and `draft` for the draft (T16); the repair feedback is one extra content
block, `text_block(feedback_block(previous, lines))` appended to the request's `content` (`repair._with_feedback`);
there is no `usage`, no token count, no `subject` (and no cost anywhere: the console limit is the ceiling, see e T38); replay files use main's format (an object of lists,
one per stage) read by `ReplayProposer.from_file`; the exit statuses 0 to 5 stay slice 2's own
(`cli.py`: `EXIT_OK`, `EXIT_TRIMMED`, `EXIT_BAD_INPUT`, `EXIT_INTERNAL`, `EXIT_MODEL`, `EXIT_NEEDS_ANSWERS`).

Reason, one sentence: main's `Proposer.propose(request)` takes one `Request` with no feedback and returns a
`Response` with no usage, so the loop that repairs an answer, and the log of its attempts, can only be
slice 2's.

Shape (in `R/tree/src/analyst_iv_diagnose/repair.py`): `Attempt(number, response, problems, feedback_sent)`,
`AttemptLog(stage, attempts)`, `RepairResult[T]`, `AnswerError`, `DEFAULT_MAX_REPAIRS = 2`,
`MAX_FEEDBACK_LINES = 40`, `run_with_repairs(request, proposer, *, parse, check, max_repairs, on_attempt)`
(same signature as the heavy function, so `verify.run_draft` at T25 changes only its imports).
Report consequences (T09): the attempt line is `<stage> attempt <n>: <outcome>` (for example
`mapping attempt 1: 1 problem(s) to repair`), `diagnosis.json` `attempts[]` holds `stage` and `attempts`,
and an attempt holds `number`, `model`, `answer`, `problems`, `feedback_sent`.

### b3. The Word reader: light, with two refusals

Decision: `readers/docx.py` reads `word/document.xml` with `zipfile` and `defusedxml`; one fact per
paragraph and per table cell; `MAX_PART = 20_000_000` bytes read through `archive.open(...).read(MAX_PART + 1)`;
it refuses a file with tracked changes (`w:ins`, `w:del`, `w:moveFrom`, `w:moveTo`: "has tracked changes;
accept or reject them and save again") and a file with hidden text (`w:vanish` unless its `w:val` is `0`,
`false` or `off`: "has hidden text; show or delete it and save again"), and keeps the refusals "not a
Word file" and "has no text". It does not read text boxes, headers, footers, comments, equations or
pictures; that goes into the module docstring and the T37 README limits. Slice 2 declares
`defusedxml>=0.7,<1` and nothing for Word; tests build Word files with `tests/word.py`.

Reason, one sentence: the heavy reader is 678 lines that need python-docx and lxml (absent from main's
dependencies and from the baseline venv), and slice 2 needs only located text with two refusals that make
the text depend on the viewer.

## (c) How a file derived from slice 1's plan tree is quoted

Applies to every file that slice 2 takes from the heavy tree (`P/base/analyst-iv`): 14 files of `src/`
and 4 support files of `tests/`.

1. **A whole file block.** `<!-- file: PATH -->` and the whole text. Never a diff, never `<!-- patch: -->`
   for source, never `<!-- copy: ... -->`. A file that later tasks change is quoted whole again in each
   task, with the same header every time (the names listed in the header exist in the earliest quote:
   checked for `report.py` at T09, T12, T14 and `tables.py` at T08, T12, T14). `final.json` `copies[]`
   is `[]` for every task; `grep -c '^<!-- copy:' sections/T*.md` prints 0 for every file.
2. **The first lines of a `src/` file name the origin and say what is kept.** `#` lines, then the
   docstring. Grammar, exactly as `check_headers.py` reads it (items separated by commas, a list may wrap
   onto the next `#` line, a trailing prose parenthesis is allowed):

   ```
   # Origin: slice 1's <path under src/analyst_iv> as its plan tree wrote it (commit d9a6907; not on main).
   # Kept whole.
   ```
   or any of
   ```
   # Kept as written there: a, b, c.                 (each: a top-level name whose text is the heavy text)
   # Kept as written there: every other definition.  (all the names no other list names are the heavy text)
   # Adapted here: d, e (why), f (was _old_name).    (defined here; the heavy file defines d, e and _old_name)
   # Left out here: g, h (why).                      (defined in the heavy file, not here)
   # New here: i.                                    (defined here, not in the heavy file; optional)
   ```
   `commit d9a6907` is the commit that design line 35 names for the tree the counts came from (not
   checked against git, h-2). There is no hash and no `# copy:` / `# same:` / `# adapted:` line.
3. **The test support files** (`conftest.py`, `blanks.py`, `schemas.py` kept whole; `test_independence.py`
   adapted) carry the same first line and one sentence (`# Kept whole.` or what is kept). They are not
   machine-checked. **A test file of a derived module carries no header**; its task section says
   how many rows stay, adapt and go (the old sentences "N stay, M adapt, K go" stay, re-counted where the
   re-base changes them).
4. **A new file** (`readers/docx.py`, `tests/word.py`, everything not derived) has no origin line.
5. **No copy marker unless the source is on main in a compatible form.** None is: main's `ledger.py`,
   `proposers.py`, `documents.py` do not hold the text of any file above (b1, b2, b3). So none.
6. **The check.** `python R/check_headers.py HEAVY SLICE2` per pair (section f). It refuses: no header; a
   `Kept` name that is missing or whose text differs; an `Adapted` name not defined here or whose original is
   not in the heavy file; a `Left out` name that is not in the heavy file or is defined here; a `New` name not
   defined here or defined in the heavy file. Tested on mutants: a header naming a missing definition, an edited
   kept definition, a left-out name that is still defined, a renamed original: each refused.
7. **How a heavy-derived file is produced (T18 to T38):** take the heavy file, apply the old section's `copy`
   diff if the old task had one (T19), then `repoint.py` (d0), then add the header, then run the check.
   (lead) `repoint.py` re-points the eight modules of (a2) and, with `--siblings`, every other module name of the
   package that the file imports in the form `from analyst_iv.<m> import` or `from analyst_iv import <m>, ...` for a
   `<m>` that exists in the scratch tree's `src/analyst_iv_diagnose/` (draft, figures, gates, parameters, verify_*, ...);
   whatever is then left for `analyst_iv` is refused by `check_imports.py`. The heavy file may also need an
   adaptation that no re-pointing gives (a name that slice 2's module lacks or defines differently): the task rows of
   (e) say which, and the check is the suite.

The 14 pairs (slice 2 file : heavy file under `src/analyst_iv/`), all 0 problems at T17:
`cli.py:cli.py`, `draft.py:draft.py`, `inputs.py:inputs.py`, `quotes.py:mapping.py`,
`readers/table.py:readers/csv.py`, `report.py:report.py`, `tables.py:report.py`, `errors.py:errors.py`,
`vocab.py:vocab.py`, `fence.py:fence.py`, `ledger.py:ledger.py`, `problems.py:problems.py`,
`readers/text.py:readers/text.py`, `repair.py:repair.py`.
Three names in two headers (`cli.py`, `tables.py`) were the heavy names of definitions that slice 2 renamed
(`_EXIT` is now `OUTPUT_EXIT`, `_readout` is `_diagnose`, `_code` is `code_span`); they now read
`(was <old>)`, as the old hashed headers could not say. `R/tree` already has this.

## (d) T00 to T17: what each task changes

### d0. The mechanical part (all tasks)

Every quote of a file in a section is changed by `python R/repoint.py FILE...`, run inside a scratch
tree that already holds the owned modules (seed it from `R/tree/src`, so ruff sees
`analyst_iv_diagnose.errors` and the rest as first-party). It rewrites
`from analyst_iv.(errors|ledger|problems|repair|fence|vocab|readers.text|readers.docx) import` into
`from analyst_iv_diagnose.<same> import` and then runs `python -m ruff check --select I --fix`.
Imports from `analyst_iv.proposers` and `from analyst_iv import __version__` are not touched.

Checked: applying `repoint.py` to the sandbox files reproduces `R/tree` byte for byte for 19 files
(`computed_table`, `diagnose`, `gates`, `header`, `hypotheses`, `quality`, `readers/breakdown`, and the
tests `test_breakdown`, `test_cli`, `test_computed_table`, `test_decompose_ratio`, `test_funnel`,
`test_gate_actions`, `test_gates`, `test_header`, `test_hypotheses`, `test_rank`, `test_ratio_pipeline`,
`test_tables`), and leaves 23 files unchanged. The other files need the hand edits below.

Hand edits, one list for all tasks (the task lines that follow say where each applies). Everything
not named here is `repoint.py` only:

| File | Hand edit (symbols) | Verified against the sandbox |
|---|---|---|
| `report.py` | header replaces the `# copy / # same / # adapted` lines; `_attempt_line` drops `usage`/`sent` and uses `log.stage`; `_attempts_json` writes `"stage": log.stage`, no `"subject"`, no `"usage"` | the only diff beyond imports and header |
| `draft.py` | header; `build_request`: `task="draft"` becomes `stage="draft"` | idem (1 line) |
| `premise.py` | `task="map"` becomes `stage="mapping"`; the docstring says stage `mapping` | idem (2 lines) |
| `inputs.py` | header; imports; the docstring of `read_inputs` says `InputError (exit 2)` | idem |
| `cli.py`, `tables.py`, `quotes.py`, `readers/table.py` | header only (plus imports) | idem |
| `tests/test_report.py` | helpers `attempt(...)` build `Attempt(..., response=Response(text=text, model="replay"))` (`Response` is keyword-only) and `log(stage, *attempts)`; expectations `mapping`/`draft`; the JSON key sets are `"stage attempts"` and `"number model answer problems feedback_sent"` (`test_report.py:160`, `:523-524`); no `usage`, no `subject` | see the diff in `R/tree` |
| `tests/test_premise.py` | `request.stage == "mapping"`; `ReplayProposer({"mapping": list(texts)})` (2 sites); `log.stage`; no `ReplayCall` | idem |
| `tests/test_draft.py` | `assert request.stage == "draft"` | idem (1 line) |
| `tests/test_inputs.py`, `tests/test_diagnose.py` | no `python-docx`: `from tests.word import word`; the `PICTURE` constant, `import io` and the local `word` helper go; the picture case is `word("DAU fell 8% week over week.", pictures=1)` | idem |
| `tests/test_reader_table.py`, `tests/test_inputs.py` | the comment that says "the copy-drift test holds to slice 1's" says "one constant" / is cut | idem |

The reference text of every one of these is in `R/tree`; where a section's last quote of a file equals the
sandbox file (checked: the last quote of each file in T00 to T17 is byte-identical to the sandbox file),
`R/tree` is the same file plus these edits.

### d1. Per task

Prose lines are given as `T<nn>:<line>` of today's `P/sections/T<nn>.md`; each says what the sentence must
say after the re-base. Where a task's section lists its files, its "Creates", its commands (`git add`,
`pytest ...`, `ruff check ...`) or its commit message, add and remove the same files there.

**T00 Scaffold.**
- `pyproject.toml` block: the text of `R/tree/pyproject.toml`: `dependencies = ["defusedxml>=0.7,<1"]` (it
  was `[]`); the comment says the SDK comes with slice 1's `llm` extra and that python-docx and lxml are not used.
  Prose T00:16 and the comment at T00:31 say the same.
- `.github/workflows/ci.yml` patch block: the text of `R/ci.patch` (anchored on main's `ci.yml`; checked:
  `git apply --check` and `git apply` on a copy of main's file give the intended file and it parses as YAML).
  It adds the output `analyst_iv_diagnose`, the filter `^\(analyst-iv-diagnose\|analyst-iv\)/` with a comment, and
  the job `analyst-iv-diagnose-quality-gate` (install `uv pip install --system -e "../analyst-iv[llm]" -e '.[dev]'`,
  `ruff check src tests`, `python -m pytest -q`, `working-directory: analyst-iv-diagnose`, Python 3.12).
  Prose T00:77 ("The CI job is slice 1's ..." and "appends the job ... after slice 1's") says instead that
  the job is written for this project in the manner of main's other jobs, installs slice 1 with its `llm`
  extra and then this project, and is appended after the last job of main's `ci.yml` (main has no
  `analyst-iv` job).
- `tests/conftest.py`: the `copy` marker becomes a whole file block (`R/tree/tests/conftest.py`, 40 lines,
  header `# Kept whole.`). Prose T00:7 and T00:180 ("unchanged, quoted as a copy" goes).
- `tests/test_independence.py`: the text of `R/tree/tests/test_independence.py` (251 lines): `IMPORTED = ("proposers",)`;
  the comment says "Slice 1 reaches Referee, and Referee brings numpy and scipy; slice 1 itself installs yaml";
  the load test says "one", not "the nine". Prose T00:173 to T00:176 (the rows), T00:180, and the guarded
  behaviour "the nine slice 1 imports load with referee, numpy, ..." in `final.json` become "the module this
  project imports from slice 1 (`analyst_iv.proposers`, and the package root) loads with Referee, numpy, scipy,
  yaml and the SDK blocked". The test count stays 27.
- Prose T00:3, T00:7 ("Copy from slice 1" becomes the files this task writes whole), T00:160 ("python-docx and
  lxml come as its dependencies" goes: the SDK comes as the extra, defusedxml comes with slice 1 and is declared).

**T01.** No change (no `analyst_iv` import in its blocks).

**T02 The door: ledger, readers and inputs.** Title: drop "and the copy-drift scan" (T02:1); the commit
message at T02:1085 and the `git add` at T02:1084 follow.
- New files, whole, from `R/tree`: `errors.py`, `vocab.py`, `ledger.py`, `readers/text.py`, `readers/docx.py`,
  `tests/test_ledger.py`, `tests/test_reader_text.py`, `tests/test_reader_docx.py`, `tests/word.py`. (`readers/__init__.py`
  exists since T00.) Each new test file gets its rows in the section's test table, one row per test or
  parametrized group, as the other tasks do (7, 6 and 15 collected tests).
- Re-quoted: `readers/table.py` (header; imports `errors.InputError`, `readers.text.clean_text`, `decode_text`),
  `inputs.py` (header; imports `errors.InputError`, `ledger.{Fact, InputRecord, Ledger, build_ledger}`,
  `readers.docx.read_docx`, `readers.text.{decode_text, read_text}`; docstring of `read_inputs`),
  `tests/test_reader_table.py` (import; comment at T02:57), `tests/test_inputs.py` (no python-docx; comment at
  T02:286; docstring at T02:187).
- Dropped: `tests/test_copy_drift.py` (T02:571-692) and its two rows (T02:28, T02:29). What it guarded is
  not guarded any more (h-3).
- Prose: T02:7 ("Copy from slice 1" lists what is adapted and what is new), T02:14 (Word files are made by
  `tests/word.py`, a zip of three parts), T02:1091 (the paragraph on limits: the copy-drift scan no
  longer holds the kept definitions; `decode_text`, `clean_text`, `read_text` and `read_docx` now have tests
  of their own in this task).

**T03.** No change.

**T04.** New `problems.py` (whole, from `R/tree`, header). Re-point `header.py` (`InputError`, `Fact`,
`Question`, `clean_text`) and `tests/test_header.py` (`InputError`). Add `problems.py` to the section's
"Creates" and to its `git add`.

**T05.** Re-point only: `readers/breakdown.py` (`InputError`), `quality.py` (`Question`),
`tests/test_breakdown.py` (`InputError`).

**T06.** No change.

**T07.** Re-point only: `computed_table.py` (`Fact`, `Ledger`, `Unit`), `gates.py` (`Entry`, `Fact`, `Ledger`),
`tests/test_computed_table.py` and `tests/test_gates.py` (`Ledger`).

**T08.** `tables.py` (header from `R/tree`, which names `code_span (was _code)`; imports `Entry`, `Ledger`);
`tests/test_tables.py` (`Ledger`). Prose T08:1068 (the sentence that the suite "also runs the copy-drift test"
goes) and T08:1094 (the table of blank characters is a private copy of slice 1's ranges that no test compares:
now said with the header's `Kept as written there` and `check_headers.py` as the check).

**T09 Report.**
- `report.py`: hand edits of d0; imports `ledger.{InputRecord, Ledger}`, `problems.Question`,
  `repair.{Attempt, AttemptLog}`; `from analyst_iv import __version__ as ANALYST_IV_VERSION` stays.
- `tests/test_report.py`: hand edits of d0; imports `ledger`, `problems.{Problem, Question}`, `repair.{Attempt,
  AttemptLog}`, and `analyst_iv.proposers.Response` (it was `ProposerResponse`). Prose T09:25 (the row about the
  attempts: no tokens, `mapping attempt 1: 1 problem(s) to repair`, the JSON keys of d0).
- `tests/blanks.py`: `copy` becomes a whole file block (`R/tree/tests/blanks.py`, 31 lines, `# Kept whole.`);
  T09:978.
- New whole files from `R/tree`: `fence.py`, `repair.py`, `tests/test_fence.py`, `tests/test_repair.py`
  (6 and 11 tests; rows in the section's table). `repair.py` imports `Proposer, ProposerError, Request,
  Response, text_block` from main: the first imports from slice 1 beyond `__version__`.
- T09:1440 (copy-drift sentence goes).

**T10.** `diagnose.py` (imports `errors.InputError`, `ledger.Ledger`, `problems.Question`, `repair.Attempt`;
`analyst_iv.proposers.Proposer` stays), `cli.py` (header; `errors.InputError`, `repair.DEFAULT_MAX_REPAIRS`),
`tests/test_diagnose.py` (hand edit of d0; `errors.InputError`, `problems.Question`, `repair.DEFAULT_MAX_REPAIRS`),
`tests/test_cli.py` (`InputError`, `DEFAULT_MAX_REPAIRS`). Prose T10:1275.

**T11.** Re-point only: `readers/breakdown.py` (`InputError`), `quality.py` (`Question`),
`tests/test_decompose_ratio.py` and `tests/test_funnel.py` (`InputError`).

**T12.** Re-point `computed_table.py`, `tables.py` (+header), `gates.py`, `report.py` (+hand edits of d0),
`diagnose.py` (adds `QuestionKind`), `tests/test_ratio_pipeline.py` (`Question`, `DEFAULT_MAX_REPAIRS`).
Prose T12:3109 (the list of what the tests import).

**T13.** No change.

**T14.** Re-point `diagnose.py`, `computed_table.py`, `tables.py` (+header), `gates.py`, `report.py`
(+hand edits), `tests/test_rank.py` (`Ledger`, `DEFAULT_MAX_REPAIRS`).

**T15.** Re-point `hypotheses.py` (`Entry`, `Ledger`), `gates.py`, `tests/test_hypotheses.py` (`Ledger`),
`tests/test_gate_actions.py` (`Ledger`, `DEFAULT_MAX_REPAIRS`).

**T16.** `draft.py` (header; imports `fence.{DATA_HANDLING, fence}`, `ledger.Ledger`, `problems.Problem`,
`repair.AnswerError`; `analyst_iv.proposers.Request` stays; `stage="draft"`), `tests/test_draft.py`
(`fence.DATA_HANDLING`, `ledger.build_ledger`, `repair.{DEFAULT_MAX_REPAIRS, AnswerError}`; `request.stage`),
`tests/schemas.py` (`copy` becomes a whole block, 51 lines, `# Kept whole.`). Prose T16:7, T16:861, T16:888 (the
header is the prose one of (c), not hashes), T16:1491.

**T17.** `premise.py` (`stage="mapping"`; imports `fence`, `ledger.{Entry, Ledger}`, `repair.{AnswerError,
Attempt, AttemptLog, run_with_repairs}`; `Proposer, Request` from main), `quotes.py` (header only),
`tests/test_premise.py` (hand edits of d0; imports `fence`, `ledger.{Fact, build_ledger}`, `repair`;
`ProposerError`, `ReplayProposer` from main), `computed_table.py`, `diagnose.py` (re-point). Prose T17:20
("the task `map`" becomes "the stage `mapping`"), T17:1937 (copy-drift), T17:1966 (the list of imports from slice 1:
`fence`, `Entry`, `Ledger`, `AnswerError`, `Attempt`, `AttemptLog`, `run_with_repairs` are this package's own;
slice 1 gives `Proposer`, `Request`).

**After all tasks, in `final.json`:** `copies[]` is `[]` for T00, T02, T09, T10, T16, T17; `source_files`
and `test_files` gain the new files of T02, T04 and T09 (above); `est_source_lines` and `est_test_lines`
gain T02 +370 / +381 (less the dropped `test_copy_drift.py`), T04 +50 / 0, T09 +199 / +235 (counts of the
reference); `behaviours_guarded` and `assertions` of T00 and T02 lose the copy-drift item and the "nine
imports" wording. The old step-6 commit commands of T02, T04, T09 list the new files.

## (e) T18 to T38: what the writers must know

General, for every task: the only imports from `analyst_iv` are the 9 of (a1); everything the old list
imported from `analyst_iv.{errors, ledger, problems, repair, fence, vocab, readers.text, readers.docx}`
is `analyst_iv_diagnose.<same>`; a derived file follows (c); `copies[]` is `[]`; "copy drift" lines in
`behaviours_guarded` and the notes of T18, T20 and T24 ("[2] copy drift: verify_evidence.py", "[1] copy
drift: verify_claims.py", "ports what slice 1's report.py has changed (the header of report.py names the
hashes)") are deleted. Each new test file that guards behaviour still earns its rows by the rule of
CLAUDE.md; do not carry over a heavy row that only repeats another.

| Task | What differs from the old list |
|---|---|
| T18 | (lead, from review-imports 7) own `Sentence` has no `from_image`, `label`, `test` or `claim`: the heavy `verify_evidence._images` and the image rule are among the 8 dropped, so drop `_images`, adapt the `sentence()` helper of the tests to own `Sentence`, and cut the heavy test rows that need `tests.referee_runs`, `tests.clean_export`, `computed`, `referee_bridge` (the reviewer tried the plain re-pointing: 56 failed with `TypeError: Sentence.__init__() got an unexpected keyword argument 'from_image'`). `verify_evidence.py` (heavy 181): imports `draft.{MAX_PROBLEM_LINES, DraftReport, Sentence, first_lines}` (own `draft.py` has all four), `ledger.{ENTRY_ID, Ledger, is_entry_id}`, `problems.Problem`. `MAX_CITES`: import it from `analyst_iv_diagnose.parameters` (`parameters.py:257`, value 16; own `draft.py` imports it from there at `draft.py:45`, the heavy `draft.py` defined it as 12), so the heavy rows `twelve-entries-are-allowed` and `the sentence cites 13 entries; at most 12 are allowed` (`test_verify_evidence.py:291`, `:295`) become 16 and 17, with the contract 8.1 wording. `tests/recipes.py` (308 lines, T18 residue in the sandbox): `from analyst_iv.ledger import Entry, Ledger` (line 26) becomes `analyst_iv_diagnose.ledger` and the 4 lines over 100 characters (68, 69, 107, 124 after the re-point) are wrapped (checked: `ruff` reports exactly these 4). `tests/data/rules/evidence.json` (98 lines) is unchanged. The harness `tests/rules_harness.py` is written new and imports nothing from `analyst_iv`. Remove the copy-drift item. |
| T19 | `figures.py`, `tests/test_figures.py`, `tests/test_verify_figures.py` were `copy` blocks and are now **whole file blocks**: heavy file + the old section's diff + `repoint.py` (figures imports only `vocab.Unit`) + header. `figures.py` header: `Kept as written there: every other definition.`, `Adapted here: _EXEMPT, _PARTS, _SPELLED.`, `New here: _COUNTED.` (the old header had 97 names and hashes). The section grows by about 2,150 lines (723 + 1,086 + 878 after adaptation). `test_verify_figures.py` drops what needs `analyst_iv.computed`, `referee_bridge` (the "13 adapt, go" rows were already planned). `verify_figures.py` (file block): `draft.{MAX_PROBLEM_LINES, DraftReport, more_lines}`, `figures`, `ledger.{Entry, Ledger}`, `problems.Problem`, `vocab.Unit`: own modules. The writer note that `tables.py` may keep a copy of `is_blank` with its own copy header is withdrawn: T24 uses `figures.is_blank` (unchanged old note). |
| T20 | `verify_claims.py` (heavy 800) imports `gates.{REASONS, TABLE_NOT_SHOWN, Gates, shown_codes, table_not_shown}`. Slice 2's `gates.py` has `Gates` (`gates.py:278`) and `TABLE_NOT_SHOWN` (`:128`) only, **and own `TABLE_NOT_SHOWN` is not the heavy one** (lead, review-imports 1: heavy `gates.py:76` is a sentence, `verify_claims.py:615` prints `f". {TABLE_NOT_SHOWN}"`; own `gates.py:128` is a `Mapping[BlockerCode, tuple[str, str]]` read at `gates.py:420` as `text, clearing = TABLE_NOT_SHOWN[code]`, so a literal port prints a dict). The other three (`REASONS` at heavy `:127`, `shown_codes` `:319`, `table_not_shown` `:312`) are heavy-only and **no note of `final.json` replaces them**: the T20 writer says in the section what `_why` and `_left_out` use instead, derived from own `gates.py`, and lists the heavy test rows that need heavy `Gates` (`GateVerdict`, `SHIP_BLOCKERS`, `CAUSAL_BLOCKERS`, `ACTIONS`) or `CAUSAL_WORDS`, `SHIP_WORDS`, `ship_wording`, `wording_faults`, with what each becomes or that it goes. Other imports: `draft.{MAX_PROBLEM_LINES, DraftReport, Sentence}`, `figures.{is_blank, readings, unescaped}`, `ledger.Ledger`, `problems.Problem`, all own. No copy-drift item. |
| T21, T22, T23 | No change beyond the general rules. |
| T24 | `tables.py` imports `figures.is_blank` and drops its private `_is_blank` and `_IGNORABLE` (they exist in `R/tree/src/analyst_iv_diagnose/tables.py` today: replace them). The final-text check is written in this task, not "ported from slice 1"; report.py's header is the prose one of (c). Delete "the header of report.py names the hashes". |
| T25 | `verify.py` (heavy 87) imports `repair.{DEFAULT_MAX_REPAIRS, Attempt, AttemptLog, run_with_repairs}` and `analyst_iv.proposers.Proposer`: `run_draft` calls `run_with_repairs(build_request(ledger, gates), proposer, parse=parse_report, check=..., max_repairs=..., on_attempt=...)`, the signature of the own function (b2). `tests/test_verify.py` (8 tests): the heavy file imports `Feedback`, `ProposerResponse`, `computed`, `gates.compute_gates`, `readers.csv`, `referee_bridge`: none of these exists; the 8 kept tests use `Response`, `ReplayProposer({"draft": [...]})` and own modules. `cli.py` gains `--brief`, `--replay`, `--model`: `--model` defaults to `DEFAULT_MODEL`; the live proposer is `AnthropicProposer(model=args.model)`, built only when no `--replay` is given and never in a test; `--replay` is `ReplayProposer.from_file(args.replay)`; `ProposerError` is exit 4 in slice 2's own exit table. The replays `tests/replays/clean.json` and `blockers.json` are objects of lists, `{"mapping": [...], "draft": [...]}` (the stage names `mapping` and `draft`, not `map`); `replay_origin="hand-written"` stays a field of the report that `diagnose` sets when `--replay` is given (main's file format has no origin field; (lead) the label is therefore an assertion of the CLI, not a fact the file carries: a replay recorded from a live run would be labelled hand-written too; h-16). One extra row (lead, from review-designs G5): a replay file's top-level keys are a subset of `{"mapping", "draft"}`, because `ReplayProposer` accepts any key and a misspelt stage fails only when that stage is asked for. The test-side heavy imports that (e) does not list for T25 are listed in review-imports "missing": `tests.referee_runs`, `tests.clean_export`, `tests.test_draft.renamed`, `report.Readout`, `computed`, `referee_bridge`, `readers.csv`, `gates.compute_gates`, `Feedback`, `ProposerResponse`; each heavy test row that needs one is cut or adapted (the T25 writer lists them). `diagnose.py` writer note "replay task `map`" becomes "stage `mapping`". These are the first imports of `AnthropicProposer`, `DEFAULT_MODEL` and `ReplayProposer` in `src/`. |
| T26 to T32, T34, T35 | No change beyond the general rules. T34's "a second copy ... would drift" notes are about code duplication, not copies of slice 1: unchanged. |
| T33 | `readers/retention.py` uses `analyst_iv_diagnose.errors.InputError` (the old note named `analyst_iv.errors.InputError`). |
| T36 | The `retention.json` replay uses main's format: an object of lists `{"mapping": [...], "draft": [...]}`; the test no longer writes `format: analyst-iv-replay/1`, `origin` or `calls`, and runs `main()` with `ReplayProposer.from_file`. |
| T37 | README: the imported-names list is a fenced list read by a shell check; it now holds `analyst_iv` (`__version__`) and `analyst_iv.proposers` with the 8 names of (a1), and nothing else; the README section on reuse says "adapted from slice 1's plan tree with the origin named in each file's first lines", not "copy with the diff stated", and gains the Word limits of b3 and the `read_text` consequence of (a2). Root README patch (a patch block against main's `README.md`): the row of `analyst-iv/` is at line 13 of main's file (checked); the other two places of the old patch are lines 17 and 21 by their first words and were not compared with the old patch (h-9). |
| T38 | There is no token count: main's `Response` carries no usage. The structural bound is at most 6 calls of `propose()` per run (premise: 1 call and at most 2 repairs; draft: 1 and at most 2; each answer at most `MAX_OUTPUT_TOKENS = 32_000` tokens, `proposers.py:15`). (lead, review-designs W3) It is a bound on calls, not on HTTP requests: the SDK's default of 2 retries (`anthropic/_constants.py:11`) lets one call send up to 3 attempts, and the server-side fallback beta can re-run one. The provider console limit is the only ceiling on cost. The owner supplies the key through the environment and a spend limit in the provider console; the cost of the run is read from the console. "A ceiling on requests and tokens" in the old note becomes "the 6-request bound and the console limit". No replayable commit, as before. |

## (f) The gate

A re-based tree passes every command below. Run from `analyst-iv-diagnose/` in the replayed repository
(slice 1 installed first: `pip install -e "../analyst-iv[llm]" -e '.[dev]'`, Python 3.12). `SLICE1` is
`../analyst-iv/src/analyst_iv`; `CHK` is the directory that holds the two scripts (`R` today).

```
python -m pytest -q                                     # whole suite; 1,188 passed at T17
python -m ruff check src tests                          # E,F,I,B,UP at 100 (pyproject), as CI runs it
python -m pytest -q tests/test_independence.py          # 27 passed; also part of the suite
python CHK/check_imports.py . "$SLICE1"                 # exit 0, and no line "problem"
python CHK/check_headers.py HEAVY/<h> src/analyst_iv_diagnose/<s>    # the 14 pairs of (c); each "0 problems"
grep -c '^<!-- copy:' ../sections/T*.md | grep -v ':0$' # must print nothing (run in the plan repository)
```

`ruff format --check` is not part of the gate (the old sandbox had 2 unformatted test files; the
reference has 1).

**The import check (`check_imports.py`)**, specification: `python check_imports.py SLICE2_DIR SLICE1_SRC_DIR`.
It parses every `.py` file of `SLICE2_DIR/src` and `SLICE2_DIR/tests` with `ast` and prints
`file:line module name ...` for each import of `analyst_iv` or `analyst_iv.*`. It reports a problem for
`import analyst_iv...`, a star import, a submodule imported as a name (`from analyst_iv import proposers`),
and any (module, name) outside the allowed list (dynamic imports through `importlib`, `__import__` or `exec`,
and relative imports, are out of scope: the reviewer ran each and the exit was 0; the tree has none except
`tests/case_data.py:78-79`, which loads slice 2's own case files) (lead); and, for the allowed list itself, a name that is not a
top-level definition of that module in `SLICE1_SRC_DIR` (so a rename on main shows up). It exits 1 on any
problem, 0 otherwise. The list is the table of (a1):

```
analyst_iv:            __version__
analyst_iv.proposers:  AnthropicProposer DEFAULT_MODEL Proposer ProposerError ReplayProposer Request Response text_block
```

Evidence it works (run now): on `R/tree`: 8 imports, 0 problems, exit 0; on the old heavy sandbox: 71
imports, many problems, exit 1; on a mutant tree with `import analyst_iv.proposers`, `from analyst_iv import
proposers`, a star import and `ledger.Ledger`: 4 problems, exit 1; with a bogus allowed name `no_such`:
reported as not defined on main. `AnthropicProposer` and `DEFAULT_MODEL` are first used at T25, so
before T25 the check passes with 7 of the 9 names in use (the list is not "names used", it is "names
allowed").

Run the gate at the end of every task. At T17, in addition, the replayed tree equals the reference:

```
diff -rq -x __pycache__ src R/tree/src
diff -rq -x __pycache__ -x .pytest_cache tests R/tree/tests
diff -q pyproject.toml R/tree/pyproject.toml
```
(`R/tree/tests` holds T01's `case/` and `case_data.py` and nothing of T18: no `tests/data/`, no `recipes.py`.)

A difference is allowed only if it is written up as a deviation in the task's report and `R/tree` is
updated with its `SHA256SUMS`. Expected at T17: 1,188 passed.

## (g) Order of work

0. **Lead, once.** Adapt the plan tools so that no section may hold `<!-- copy: -->` and `copies[]` is
   empty (`check_final.py` today errors "copy source does not exist in slice 1" on any `copies[]` entry;
   `replay_plan.py`, `check_sections.py` and `embed.py` keep handling COPY, which no longer occurs). Move
   `check_imports.py` and `check_headers.py` to the plan's tools directory. Seed a scratch tree from `R/tree`.
1. **T00 to T17 re-based in parallel**, one writer per section (18 sections). They are independent: each takes
   its files from `R/tree`, applies d0 and its line of d1, and runs the gate on a scratch tree whose `src/`
   holds `R/tree/src` (the owned modules). T02, T04 and T09 write the new modules byte for byte from `R/tree`;
   no writer may edit an owned module (a needed change is a deviation sent to the lead, who changes `R/tree`).
2. **Lead, barrier.** Replay T00 to T17 from the re-based sections into a fresh repository on main; run the
   gate; `diff -rq` against `R/tree` (f). Zero differences and 1,188 passed, or the section is returned.
3. **T18 to T25** start from the replayed T17 tree. The layers of `final.json` are unchanged; within the layer
   T18, T19 and T20 touch disjoint files and can be written in parallel; T21 after T20; T22 and T23 after
   T18; T24 after T19 to T23; T25 last (it composes the six checks). The cut line stays after T25.
4. **T26 to T37** as before, one layer per run. **T38** is the manual live run and is not replayed.
5. After each layer: the gate (f). After T25 and T32: a partial replay (as the old plan does).

## (h) What is not verified, and how each item is retired

| # | Not verified | Retired by |
|---|---|---|
| 1 | `AnthropicProposer` has not been run (no network, no key), and a repair block sent as an extra content block of the same user turn has not been tried live. | T38 (the live run), or a one-request smoke at T25 with the owner's key. |
| 2 | The commit `d9a6907` in every header comes from design line 35; it was not checked against git. | The lead reads the commit in the repository; if it is wrong, one `sed` on the 18 headers, and the header grammar does not change. |
| 3 | What `test_copy_drift.py` guarded is no longer guarded: a fix to slice 1's engine that never reaches the adapted files, and byte-identity of `conftest.py` with main's. (Main's `conftest.py` is 15 lines with Referee fixtures and no network guard, so identity could not hold anyway.) | Not retired. The file headers name the origin, so a reader can compare by hand. |
| 4 | The light Word reader has been run on 5 hand-built fixtures that matched the heavy reader's output, not on files written by Word. Text boxes, headers, footers, comments, equations and pictures are silently not read; the heavy reader's 20 tests are not carried (the new file has 15 rows). | One real Word-authored brief in the T25 or T36 replay; the limits are in the T37 README. |
| 5 | `read_text` no longer refuses a number-only paragraph in an unread format, and a lone number has `value=None`; the D2 rows were not run on a brief of that kind. | T19: add one row of `test_verify_figures.py` with a brief that holds `1,5` alone. |
| 6 | The mutation check of `readers/docx.py`: one mutant survives (`MAX_PART + 1` replaced by `+ 10_000_000`): the cap test monkeypatches `MAX_PART` to 100, so the mutant is equivalent under it. Four other mutants (the vanish tuple, the tracked-change list, the hidden-text refusal, the part-cap check) were caught. | Not retired; it needs a 20 MB fixture to kill, which the tests avoid on purpose. |
| 7 | T18 to T38 were not built or re-measured on the new base; the line counts, test counts and the figures of `final.json` for those tasks are the old ones. | Each task's own gate; the integration run after T37. |
| 8 | The re-anchored `ci.yml` job has not run on GitHub; only `git apply --check`, `git apply` and a YAML parse were done. | The first push. |
| 9 | The root README patch of T37: only line 13 of main's `README.md` was compared. | T37's writer, with a `git apply --check` on main. |
| 10 | The live false-reject rate of the word lists and the drop rate of drafts (design: "14 of 26 drafts need one repair") come from the heavy rehearsal, not from main's slice 1. | T38. |
| 11 | `ruff format` is not in the gate. | Not retired. |
| 12 | Whether main's `ReplayProposer` and `Request` stay as they are: `check_imports.py` checks that the 9 names exist, not their signatures. | The suite: `test_repair.py` and `test_premise.py` call them. |
| 13 | (lead, review-designs W2) The loss of the fact-count refusal: a text brief of 400,000 one-letter paragraphs (1.2 MB) reads in 1.2 s and builds a ledger of 250 MB peak, 19 M characters of rendered ledger, before `LEDGER_CHARACTERS = 400_000` is tested; the door cap is 20 MB per file, so about 6.6 M facts fit. No wrong answer; a long wait and a big allocation for an absurd brief. | Not retired; listed in the T37 README limits. One constant and one test in `inputs.py` would retire it. |
| 14 | (lead, review-designs G1) A transport error in the middle of a stream (`httpx.ReadError`) escapes `AnthropicProposer.propose` as itself, so `cli.py` reports exit 3 ("a bug") instead of 4. Not tested against a real connection. | T38. |
| 15 | (lead, review-designs G3) Dead vocabulary is kept whole: `vocab.Trust` holds `read-from-image`, `InputRecord.kind` includes `image`, `QuestionKind` has `image_only`, `Problem.code` lists IMAGE, and `tests/test_ledger.py` uses them (lines 117, 146, 179). Whether T18 to T24 read them after their trims was not checked. | The T18 to T24 writers: each cut that nothing reads, with the suite as evidence. |
| 16 | (lead, review-designs G2) `replay_origin="hand-written"` is asserted by the CLI for every `--replay`, since main's file has no origin field. | Not retired. |
| 17 | (lead, review-designs G4) `Ledger` is documented immutable but `ledger.entries = ()` is assignable (inherited from the heavy file; nothing assigns it). | Not retired. |
| 18 | (lead, review-imports 4) After the replay nothing in the delivered repository enforces the 9-name list of names: `test_independence.py` keeps the guard on submodules, `check_imports.py` lives in the plan's tools. | Not retired (one line in the T37 README). |
| 19 | (lead, review-designs G6, G7) The origin headers are checked by tools that are not in the delivered repository; the `__version__` import and the report line `Analyst's IV <version>` are an extra that nothing would miss (RULES a1). Candidates for a cut under CLAUDE.md; kept because T09's tests pin the line and a JSON key. | The owner may cut: one import, one line, one key. |
