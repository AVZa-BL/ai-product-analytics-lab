# T18 plan: Check 1 (evidence) and the rule-row harness

Mode note. Plan mode began right after `tests/recipes.py` was written. Since then only read-only
commands ran. Nothing in section 5 onward has been run: every count, hash and message below is a
decision to be measured when execution is allowed, not a result.

SB = scratch/plan2/sandbox/analyst-iv-diagnose (venv `.venv`, Python 3.12); PLAN2 = scratch/plan2;
slice 1 = scratch/plan2/sandbox/analyst-iv (read only). Every bash call repeats
`export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true; cd $SB`.

## 1. Where the work stands

Done:
- `tests/data/rules/evidence.json`: rows #1 to #4 of the 165 (D1 Pass; D1 Fail "D1 cites nothing";
  D1 Fail "D1 text over the cap"; D1c Pass), 20 keys each, one trailing newline.
- `tests/recipes.py`: first draft (6 data recipes, 9 ledger recipes, `apply`). Never run, never linted.
- Scratch: `work/T18/task_text.txt`, `notes_of.txt`, `probe/tier_probe.py`, `probe/case_probe.py`;
  two journal lines in `status/T18.log` (no "tests written" line yet).

Not done: `rules_harness.py`, `test_rules.py`, `test_harness.py`, `test_verify_evidence.py`,
`verify_evidence.py`, red run, green, ruff, mutations, cuts, section, result JSON.

Facts measured before plan mode (keep):
- `prepare(DiagnoseRequest(paths={header, brief, breakdown}), quotes)` on file set B with a
  hand-typed `PremiseQuotes` gives 148 entries: E1 and E2 are the brief's paragraphs 1 and 2
  (`place(E2)` = "brief.md, paragraph 2"), E3 to E20 the header lines, E21 on computed entries,
  E142 to E148 the seven premise entries. `gates.actions` is `('provide_data', 'investigate')`,
  `gate_facts` returns `()`, `Computed` has no `events` attribute, `cli.build_parser()` knows only
  `--header --breakdown --current --base --no-model --out --force`.
- The `tier` recipe (probe) gives, through the real pipeline, `split ... dim="tier" seg="tier=2"
  stat="own_change_pct"` = -3.10 (rank 2) and tier=1 = -8.53.
- `ClosedSets.actions` is only what the gates allow: the harness widens it with
  `dataclasses.replace(closed, actions=gates.ACTIONS)`.
- Slice 1's `verify_evidence.py` has 17 definitions: `_ID_IN_TEXT _PLAIN_ID _AS_E _ids _plain
  _written` (kept), `_cites check_evidence` (adapted), `_WITHHELD_FIGURE _WITHHELD_ESTIMATE
  _UNADJUSTED _ESTIMATE_SECTIONS _TEST_WORDS _trust _adjusted _images _reasons` (dropped).
  `test_copy_drift.py` hashes a definition from its first decorator/def line to `end_lineno`
  (comments above a constant are not part of it) and needs a `same` name byte-identical in the copy.

## 2. Rules that bind (unchanged from the task)

Create/edit only the 7 owned files; run only my tests and ruff on my files (line length 100, rules
E F I B UP); never touch the repository, `plan2/base`, slice 1, other tasks' files; no git in the
sandbox; no section number of design/contract/plan in any src/tests text (rule ids D1, F4 are fine);
no label A1 to G7 printed; every created file ends with exactly one newline; nothing from referee,
numpy, scipy, yaml; no network; case files only in temp folders. Plan section: no process wording
("the sandbox", "the oracle", "the stub", "final.json", ...), no scratch paths, no PYTEST_ADDOPTS in
it, "contract N.M" only with committed numbers (8.1, 7.1, 7.2, 8.3, 3.4, 9.5), Step 6 block without
attribution trailers. CLAUDE.md: every test must guard a boundary, reference value, security
property or output format; prefer one parametrized test; show evidence for each cut; say what is
unverified; rename the chat to `✅ [done] <original title>` only when everything is done and verified.

## 3. Design decisions

### 3.1 `src/analyst_iv_diagnose/verify_evidence.py` (check 1, code `D1`)

Header (4 lines, ruff line length 100 forces two `same` lines):
`# copy: analyst-iv/src/analyst_iv/verify_evidence.py`, two `# same:` lines for
`_ID_IN_TEXT _PLAIN_ID _AS_E _ids _plain _written`, one `# adapted:` line (`_cites check_evidence`
and any other slice-1 definition I change). hash8 values are computed with `definitions`/`digest`
imported from `tests/test_copy_drift.py` against slice 1's file, never typed.

Public: `check_evidence(report: DraftReport, ledger: Ledger) -> tuple[Problem, ...]`, one
`Problem(code="D1", where=sentence.id, message=...)` per fault, sentences in order, within a sentence
in the order cites, written ids, text cap, conclusions. Every problem is repairable (default).
Messages start with the phrase that a Fail row of the contract uses (the harness asserts
`f"{p.code} {p.message}".startswith(row.why)`):

| Fault | Message starts / reads |
| --- | --- |
| no cites | `cites nothing; every sentence cites at least one entry` |
| repeat | `cites repeats E1, E3; list each entry once` (slice 1's words, `_ids` caps the list) |
| more than 16 distinct | `too many cites: the sentence cites 17 entries; at most 16 are allowed: cite the entries that the claim rests on, or split it into sentences` (said alone, as in slice 1) |
| not an id / unknown | `cite not in the ledger: 'e3' is not a ledger id; write ids as the ledger does (E12)` / `cite not in the ledger: E99 is no entry of it` |
| withheld | `withheld: E5 has no text or value in this run; cite an entry that is not withheld` (never the text, value or sentence) |
| id written, not cited | `E6 is written in the text but is not in cites; cite it or remove it` (slice 1's words; look-alike spellings via `_plain`) |
| text cap | `text over the cap: the text has 439 characters and at most 400 are allowed here; say it in fewer words or split it into sentences` |
| conclusions | `conclusions cite E27, E30, which no sentence of what_moved, range, where or coincides cites; cite only what those sections cite` |

Caps (from `parameters`): 650 when `action` is `run_check` or `product_action`; 500 when
`kind == "coincides"` and the text matches `\bis one of \d+ listed events\b` (frame F4); else 400.
Conclusions rule: for a `conclusions` sentence, each of its `cites` as written that no sentence of
sections `what_moved, range, where, coincides` of the same draft cites (read as written, not
`distinct_cites`). Imports: `re unicodedata Counter`; `ENTRY_ID Ledger is_entry_id` and `Problem` of
slice 1; `MAX_PROBLEM_LINES DraftReport Sentence first_lines` of `draft`; `MAX_CITES TEXT_CHARS
TEXT_CHARS_F4 TEXT_CHARS_ACTION` of `parameters`. Docstring: no section numbers.

Counts to report truthfully (the task entry guessed 6 kept / 3 adapted / 8 dropped / 1 new; mine
will be about 6 / 2 or 3 / 9 or 8 / 3 or 4).

### 3.2 `tests/recipes.py` (fixes to the draft, then keep)

- Lines over 100 characters (`_TIER_TWO`, `_noretention`, `PAUSE`, `_no_installs_below`): split;
  build the tier totals with a small `_days(first, totals)` helper.
- Remove the unused `say()` and `Any`; type `Put.unit` as `Unit | None` and build new entries
  through `Fact(...)` (so unit/value/trust are validated) then `Entry(id="", **asdict(fact))`.
- `Put.add: bool = False`. `apply`: a put at an existing location replaces in place (label, file,
  trust, position kept; text, value, unit set; `withheld` cleared); at a missing location it raises
  `FixtureError` unless `add=True` (then it appends with trust `computed`, file `FILE`, label from
  `label_of`). A `remove` that matches nothing raises. `gate`-family entries are dropped before and
  ids renumbered E1.. after (a `Ledger` refuses non-contiguous ids by itself). Only `rise` uses
  `add=True` (`first_day_above_base`, `days_above_base`); `installs_up`, `installs_small`, `rise`,
  `weekcohorts`, `ratio` therefore raise until the installs/relation families exist, as the task says.
- `class FixtureError(ValueError)` (the one error of this module); `remove: tuple[Where, ...] = ()`.
- Data recipes: `partial_failed` (header + `data_through: 2026-11-29 14:00`), `noretention` (B minus
  retention and players), `tier` (third column, digit-only name 2, only here), `daypair` (day-pair
  header, flags 2026-11-29 / 2026-11-22, needs players), `retention6w` (B with file set C's six-week
  table, needs retention), `campaign_logged` (ev7 row appended, needs changelog). `Data.needs` names
  the roles that the command must read for the fixture to mean what it says.
- Ledger recipes: texts/values are those recorded for the 15 fixtures (oracle export, copied as
  literals); `ratio` = base `retention6w` minus the `relation` and `candidates` families.

### 3.3 `tests/rules_harness.py` (helper, no test inside)

- `RULES = tests/data/rules`; `KEYS` (the 20); `CHECKS = (evidence, figures, binding, claims, gates,
  reasons)`; argument table per check (`evidence: ledger`; `figures, binding: ledger closed`;
  `claims, reasons: ledger closed gates`; `gates: ledger gates`).
- `class RowError(ValueError)`; `Row(file, number, record)` with `.name` = `file:number:id`.
  `load_rows(folder=RULES)`: every `*.json` in name order, each a list of records.
- `CASE_QUOTES`: the five quotes of the case's brief, all in paragraph 2 (hand-typed `PremiseQuotes`).
- `Fixture(ledger, closed, gates, header, windows, events)` and `fixture(name)` (cached):
  `case` = prepare on file set B roles `header, brief, breakdown` always, plus `changelog, players,
  retention` only when the command has the flag (`takes(parser, role)`: `parse_known_args(["diagnose",
  "--out", "x", f"--{role}", "x"])` sets the attribute); a data recipe = the same on its files, with
  its `current`/`base`; a role in `Data.needs` that the command lacks raises `RowError` naming the
  flag; a run that stops with questions raises; a ledger recipe = `recipes.apply` on the base
  fixture's ledger, then `compute_gates(ledger, header=..., events=getattr(computed, "events", ()),
  has_brief=True)`, then `ledger.extended(gate_facts(gates))`, then `closed_sets(...)` with actions
  widened to `ACTIONS`. Unknown name raises `RowError` listing the 16 names.
- `resolve(cite, ledger)`: the one entry whose `location` equals the cite or whose `place(entry)`
  does (`brief.md, paragraph 2`); zero or several raise `RowError`.
- `typed(row, fixture) -> (DraftReport, row_sentence_id)`: JSON with all 14 keys (`none` for unused,
  `expect` all `none` when null), built in the order `prior` (recommendations, kind hypothesis, or
  describes for `split_by`; a fifth element `dropped` is not typed), `others` (one `what_moved`
  `describes` sentence with those cites), then the row's sentence; `parse_report`; an `AnswerError`
  becomes `RowError` with the violations (a value outside the closed sets is an error, not a pass).
- `existing(find=importlib.util.find_spec) -> tuple[str, ...]` (names in the order of `CHECKS` whose
  module `analyst_iv_diagnose.verify_<name>` exists); `available()` imports them.
- `run(row, checks=None) -> tuple[Problem, ...]`: no check at all raises `RowError` (a row nothing
  judged must not pass); each existing check is called in order with its arguments; only problems
  whose `where` is the row's sentence id are kept.
- `mismatch(row, problems) -> str` ("" when the verdict holds): Pass with any problem, or Fail with
  no problem whose `f"{code} {message}"` starts with `why`, gives a sentence naming it.

### 3.4 Test files

`tests/test_rules.py`: (a) one parametrized test over `load_rows()` (ids `file:number:label`)
asserting `mismatch(row, run(row)) == ""`; (b) one test per data file asserting every record has
the 20 keys (a battery row has `battery` as a 21st).

`tests/test_harness.py` (each guards a behaviour of the list; merge or cut while re-reading):
1. a value outside the closed sets (segment, event, age, metric, check, action...) raises `RowError`
   naming the field; a row with an action the gates do not allow still types (widened actions).
2. a cite resolves by location (reference value: the change_pct entry reads -7.99), by place
   (`brief.md, paragraph 2`), and an unknown cite raises.
3. `prior` (one `dropped` not typed), `others` and the row's sentence come out in that order with
   ids S1.. and the right sections; the row's sentence is last.
4. only the problems of the row's own sentence count (fake check returning problems for two ids).
5. `run` with no check raises; `existing` with a fake finder returns exactly the modules found, in
   the order of the contract; `run` calls each with its own arguments (fakes with the real
   signatures, call order recorded).
6. `mismatch`: Pass with a problem; Fail phrase equal to `code message` start; phrase without the
   code; phrase beyond the message; Fail row with no problem.
7. ledger recipe mechanics on the real case ledger with synthetic recipes (replace in place keeps id,
   label, file, trust and clears `withheld`; `add` appends a computed entry; a missing target raises;
   a remove that matches nothing raises; a remove deletes and the ids stay contiguous).
8. the four ledger fixtures that exist now (`short tiny within lean`) hold what their recipes put;
   `within` gives gates that allow `monitor` and not `investigate` where the case allows
   `investigate` and not `monitor` (gates are recomputed from the edited ledger).
9. each of the six data recipes edits the files as the contract says (file-level, no pipeline);
   `tier` and `partial_failed` through the pipeline: the tier entry (-3.10) exists only in `tier`;
   `partial_window` fails and the W1 movement entries are withheld, `data_through` reads 14:00.
10. roles follow the command's flags with injected parsers (a fake parser with `--changelog` passes
    the changelog; without it the role is dropped; a `needs` role without a flag raises).
No test pins today's missing flags or families.

`tests/test_verify_evidence.py` (adapted from slice 1's 513 lines; hand-made 20-entry ledger of
parsed cells, hand-built `Sentence` with the 14 fields): stay with the new messages and code `D1`:
unknown id, malformed ids, id written in the text and not cited (+ the nine look-alike spellings,
the two "written and cited" rows, prose tokens), repeats (three rows), the 5,000-id list, the
"19, 20, 21, 40 ids" line cap, the honest-sentence pass, sentence-order/repairable test. Adapted:
16 allowed / 17 too many; withheld without the figure (one row, generic message). New: cap
boundaries 400/401 (describes), 500/501 (coincides with F4, and the same text as `describes` is
refused at 400), 650/651 (`run_check`, `product_action`; `monitor` stays 400), message names count
and cap but not the text; conclusions rule (cited by where/range/what_moved/coincides passes; cited
only by premise, reasons, recommendations, another conclusions sentence, or nobody is refused;
oracle difference 17); a stranger list is capped like the others. Gone (21 rows/tests): the
adjusted-twin rows and tests, V3 (images), V4 (reasons), the `test` field rows.

## 4. Order of work (journal lines in status/T18.log after each)

0. First action: `T18.result.json` (absent) and any mutation backup in `work/T18/orig/` (restore it).
1. Fix `recipes.py` per 3.2; write `rules_harness.py`, `test_rules.py`, `test_harness.py`,
   `test_verify_evidence.py`. Journal: tests written.
2. `.venv/bin/python -m pytest tests/test_rules.py tests/test_harness.py tests/test_verify_evidence.py
   -q 2>&1 | tee $PLAN2/sections/T18.red.txt`. Expected: one collection error, `No module named
   'analyst_iv_diagnose.verify_evidence'` (the run stops at collection). Also run once with
   `--continue-on-collection-errors` (not saved) to see the four rows fail with "no check module
   exists" and the harness tests pass or fail for their own reasons; fix typos in the tests, not in
   the claim. Journal: red run saved.
3. Write `verify_evidence.py` (hashes by script); run the three files to green; `ruff check` on the
   six files; also run `tests/test_copy_drift.py` and `tests/test_independence.py` (read-only
   guards of this file). Journal: code written, green.
4. Mutations by script `work/T18/mutate.py`: backup the file byte-exact to `work/T18/orig/`, write
   the mutated text, run the owning tests with `-x -q`, record the first failing test, restore in a
   `finally`, compare sha256. Write `work/T18/mutations.json` ({change, caught_by, caught}).
   Planned changes (about 35): evidence: `>` to `>=` at 16 and at each cap; cap by `len(sentence.cites)`;
   repeats dropped; withheld dropped; withheld message leaking the text; malformed/unknown branches;
   no-cites branch; run_check or product_action dropped from the 650 rule; F4 cap for any kind /
   any text; conclusions set gaining `reasons`, built from all sentences, applied to every section;
   `_AS_E` without the Greek epsilon; `_plain` without NFKC; `_ID_IN_TEXT` without `\b`; code D1 to
   D2; `where` to "answer"; rules grouped instead of by sentence; `first_lines` dropped; the phrases
   "cites nothing" and "text over the cap" renamed. Harness: `mismatch` on the message only; a Pass
   row with problems accepted; `run` unfiltered; `run` silent with no check; `existing` unordered /
   ignoring the finder; `resolve` returning an unknown cite / ignoring the place; row sentence first;
   `dropped` typed; actions not widened; `takes` always true; `needs` ignored; recipes: put appends,
   keeps `withheld`, remove no-match silent, `Where` ignoring seg, gates not recomputed. A change that
   nothing refuses is fixed (test or dead line) or recorded `caught: false` with a one-sentence why.
5. Re-read the tests for duplicates; cut rows another row covers; re-run the mutations that those rows
   caught to show they are still refused; keep the evidence for the Step 5 cut paragraph.
6. Section: write `sections/T18.tpl.md` (model: T17.tpl.md) and expand with
   `PLAN_PROJECT=analyst-iv-diagnose python3 plan2/tools/embed.py ... > sections/T18.md`, then
   `check_sections.py` until 0 problems. Structure: heading `## Task T18 — Check 1 (evidence) and the
   rule-row harness`; Why; Files (create 7, copy none: the source is quoted by FILE with its header);
   Depends on T10, T16, T17; Step 1 table (Test | Guards | Missed without it) and a FILE per test
   file and for `evidence.json`; Step 2 CMD expect-fail on the three files, INCLUDE of the red text,
   one sentence; Step 3 two or three sentences, FILE for `verify_evidence.py`; Step 4 RUN pytest on
   the three files, RUN `pytest tests/test_rules.py -q -rA` (the four rows by id), RUN ruff on the six
   files, then the exact CMD `python -m pytest -q && ruff check src tests`; Step 5 `@@MUTATIONS@@`
   plus one paragraph of kinds (and a short cut paragraph); Step 6 subshell commit block
   `feat(analyst-iv-diagnose): check 1 and the rule-row harness`, no trailers; Limits.
7. Write `status/T18.result.json`; call StructuredOutput once; then, only if everything is green and
   the title tool exists, `get_session` and `set_session_title` to `✅ [done] <title>` (no stacking),
   else one line telling the user to run `/rename ✅ [done] <original title>`.

## 5. Expected result fields

`examples_passing` 4; `collected_tests` = what pytest collects in the three files (measure);
`mutations` from `mutations.json`; `contract_changes` none expected (the stub's signature is kept;
messages are new text, not a name change); `deviations_from_task` the real kept/adapted/dropped/new
counts, the `D1c`/oracle label note, `Put.add` and `FixtureError`, any test count that differs from
"4 or 5 tests of the harness"; `notes_for_later_tasks`: later tasks add data files only; a row's
fixture must exist (ledger recipes raise until their families exist); a Pass row must pass every
existing check, so T19 onward re-run rows #1 to #4; `rules_harness.existing()` finds checks by
module name; `Fixture.events` is read with `getattr` until T27; the harness does not edit
`cli`; messages of check 1 listed above (phrases other rows may use).

## 6. Limits and unverified (to state in the section and the result)

No model or network call; ledger recipes `installs_*`, `rise`, `weekcohorts`, `ratio` and data
recipes `daypair`, `retention6w`, `campaign_logged` are not run through the pipeline here (their
inputs or families do not exist yet; only their file edits are checked); recipe texts are the
recorded ones, not compared with later computed entries; rows #5 and later need families of later
tasks; the case fixture costs about 12 s once per process; 17-cite and conclusions behaviour with a
dropped sentence (re-run on the kept set) belongs to T25.

## 7. Risks to watch

- `functools.cache` on `fixture` holds across tests: no test may mutate a fixture (all frozen).
- Importing `tests.test_copy_drift` in the hash script runs nothing heavy (read-only).
- `parse_known_args` with a flag that is a prefix of another (`--ret`) could mis-detect: compare the
  attribute value, not just its presence.
- If `check_evidence` problems for rows #1 to #4 appear in a later task's checks (T19+), the Pass rows
  must pass those too; nothing here pre-judges them.

## 8. Facts confirmed by reading in plan mode (files read, no command run)

- `analyst_iv_diagnose.parameters`: `MAX_CITES = 16`, `TEXT_CHARS = 400`, `TEXT_CHARS_F4 = 500`,
  `TEXT_CHARS_ACTION = 650`. `analyst_iv_diagnose.draft`: `MAX_PROBLEM_LINES = 20`,
  `first_lines(lines)`, `parse_report(text, closed)`, `closed_sets(ledger, header, gates, *,
  has_brief)`, `Sentence.distinct_cites` (once each, at most 16), `DraftReport.in_section(section)`.
  Sections in order: premise, what_moved, range, where, coincides, reasons, conclusions,
  recommendations. A conclusions sentence may cite any family (`may_cite=None`): the rule that it
  cites only what the four sections what_moved, range, where, coincides cite lives in check 1.
- `gates.compute_gates(ledger, *, header, events, has_brief)`; `gates.gate_facts(gates)` returns `()`
  today; `gates.ACTIONS` is the full action tuple.
- `analyst_iv.ledger`: `Fact` (fields label, text, file, location, trust, value, unit; refuses an
  unknown trust or unit, a unit without a value, a non-finite value), `Entry` (the same plus `id` and
  `withheld`), `Ledger.extended(facts)` builds `Entry(id=..., **asdict(fact))`, and `Ledger(entries)`
  refuses ids that are not E1, E2, ... in order. `Unit` is in `analyst_iv.vocab`.
- Slice 1's `verify_evidence.py` has 17 top-level definitions: kept as they are `_ID_IN_TEXT
  _PLAIN_ID _AS_E _ids _plain _written` (6); adapted `_cites check_evidence` (2); dropped
  `_WITHHELD_FIGURE _WITHHELD_ESTIMATE _UNADJUSTED _ESTIMATE_SECTIONS _TEST_WORDS _trust _adjusted
  _images _reasons` (9). The task entry says 6 / 3 / 8: report the difference in the result.
  Slice 1 returns `[*found, too-many message]` unchanged by `first_lines` on the over-16 path and
  `first_lines(found + ...)` otherwise: keep both.
- Copy-drift test: header lines count only among the first 30 lines; `readers/table.py` puts them on
  lines 1 to 4, before the module docstring (`# copy:`, two `# same:`, `# adapted:`); several `same`
  lines are read as one list. `definitions(path)` and `digest(source)` can be imported from
  `tests/test_copy_drift.py` to get the hash8 values.
- `tests/recipes.py` as written is unlinted and untested: E501 on four lines, unused `say` and `Any`,
  a `type: ignore` on `unit`, no `add` flag, `RecipeError` to rename (see 3.2).
