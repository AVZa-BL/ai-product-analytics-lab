# What earlier fix groups changed (the lead keeps this current; read it first)

State after chunk 7 (all groups F1 to F24 and FD), whole suite 4,481 tests (chunk 6 added no test), ruff clean,
assemble exit 0 (gate results are in the handover). The first part below is chunk 1; the section 'Chunk 2' lists what F4 to F7
changed, 'Chunk 3' what F8 to F11 changed, 'Chunk 4' what F12 to F15 changed, 'Chunk 5' what F16 to F18 changed and 'Chunk 6'
what F19 to F23 and FD changed and 'Chunk 7' what F24 changed.

## Code and test files (sandbox2/analyst-iv-diagnose)

- Deleted (F1): `periods.weekday_counts`, `periods.earlier_windows`, `hypotheses.FIT_STATES`, `verify_binding.KIND_RULES` (and its
  `Kind` import), `verify_claims._empty` (cut only at T36, the last quote), `events.evidence_level` (the printed level is
  `tables._evidence_level`), `gates.CONDITION_TEXTS`, and the unread `windows` parameter of `computed_table.label_of`.
  `recipes.apply(ledger, recipe, *, windows)` keeps its unread keyword on purpose.
- Deleted (F2): `tests/schemas.py` (no checker of the API schema subset is kept: each closed schema is compared whole with its
  expected text; that the provider accepts both is checked only by the first call of T38) and `tests/test_gate_seeds_retention.py`
  (its rows are in `tests/test_gate_seeds.py`, one test of 6 rows, made by T29 and changed by T35).
- Added (F2): `tests/test_reader_cap.py` (one test of 5 rows, quoted in T33); `tests/recipes.py` builders `case_computed`,
  `two_weeks`, `event_gate` (quoted whole in T36 with the test files that import them); `LedgerRecipe.headline` (the `ratio` recipe
  now sets the headline to retention, so its gates read `closed: relations are computed for additive headlines`).
- Changed (F3): `verify_reasons.py` (T36 is the last quote): every sentence of action `investigate`, in any section, must read
  `Read the <source> for <segment>: <observation>` (or `Split the change by <dimension>: <observation>`); the order rule counts
  only such sentences; clauses after the first of a free-text action are read for conditions 5 and 6; the installs clause is the
  one the ledger allows (`_installs_allowed`); the name of an event is not scanned for markers. The draft prompt teaches the frame.
  The harness (`rules_harness.py`) now writes a prior investigation as `Read the <source> for <label>: x`.
- Counts: `tests/test_rules.py` has 240 rows (217 before), `tests/data/rules/reasons.json` grew by the new rows.

## Plan text outside the sections (lead's records)

- `contract/CONTRACT.md` section 14 now has item 25 ("Built by the second fix run, for the critique of the whole plan"); the lead
  extends ITS sub-items (a), (b), ... after each chunk from your `contract_changes`. `assembly/parts_close.py` has a matching key
  `fix2` in `AM_KEYS` and `AM_PLAIN` (a count check fails the build when an item of section 14 is not accounted for there: never
  add an item without adding its key).
- `final.json` `spec_refinements` has 18 entries (the new one: "Where the two schemas are checked"); `refinements()` in
  `parts_close.py` has the matching entry (a count check ties them).
- final.json was updated for T04, T15, T16, T17, T22, T26, T27, T28, T33, T35, T36 (names, test files, depends_on, modifies_existing).
- T26, T31, T33, T36 were re-expanded from their templates; T27, T28, T29 (frozen), T30, T32, T34, T35 were patched by hand in their fenced
  bodies. Run `work/section_state.py` again before you touch a section.

## Recorded outputs that earlier groups made false (the lead's final replay re-records them)

T04 Step 4 `184 passed` (now 179), T15 Step 4 `57 passed` (now 56), T19 Step 4 `657 passed` (now 656), whole-suite counts quoted
from T04 on; T02 and T05 `N passed` lines.

## Chunk 2 (F4 to F7): what changed

- F4 (`verify_binding.py`, last quote T36): every trigger word of the binding check is searched with `_found`/`_reads` in the text as check 4
  reads it (white space squeezed, hidden characters read as nothing and as a space, emphasis, look-alike letters, case, dashes folded). A new trigger
  word must go through `_found`, not `pattern.search(sentence.text)`. An age is `D<n>`, `W<n>` or `Wk<n>` in any case and any decimal digits
  (`_AGE`; an ISO week is no age); segment names are found by `_name` (any case from four letters or with a lower-case letter, as written for short
  capitals); the declared segment written as its complement is refused (`_complement`); the noun of `S is the only <noun>` must be the dimension.
  `binding.json` (T22) is unchanged; the new rows are in `tests/data/rules/retention_words.json`.
- F5 (`figures.py`, `verify_figures.py`): `up`/`down` read the figure before them (not before `to`/`by`); a dotted date (`30.11.2026`) is a date
  (`figures.scan_dates`, `_DOTTED`); the D2 message for a fall written without its sign says which of three it is. `verify_claims` still defers every
  direction word beside an unsigned figure to D2.
- F6 (`verify_claims.py`): a sentence that holds a blank character is refused `D14 hidden character (U+XXXX)` outside premise quotations; only the
  closed-world words of the declared event's own text are the event's own words (`_own_text` and the `own` parameters are gone); look-alike letters
  folded more widely. Origin header of `verify_claims.py` changed (`_LOOK_ALIKES` is 'Adapted here').
- F7 (`verify_claims.py`): the stem `distinguish` stands only inside the two registered phrases; `n't` is read as ` not`; a denial with a listed
  negator in the three words before is refused; range phrases on a retention series take the declared age; the word `look(s)` stands only inside
  `K of M looks exceeded`.
- Test counts: 4,365 (4,222 + 43 F4 + 25 F5 + 38 F6 + 37 F7). `test_completeness.py` pins 91 Pass / 172 Fail rule rows; `retention_words.json` has 70 rows.
- T36 was re-expanded after each group (its red run `T36.red.txt` re-recorded by the procedure in F4's notes: git archive 6b94fa9 of
  `work/partial-i/root`, copy the Step 1 files, run the Step 2 command). T19, T20, T30 (F5) and T34 (F6) were patched by hand. Do not run
  `ruff format` over the whole tree: it reformats `tests/test_parameters.py` (T03) and `tests/test_reasons_step5.py` (T29); only `ruff check` is clean.
- `check_deps.py` now reports 40 (the 40th is `T22 verify_binding.py: imports verify_claims`, the same kind as the `readers.changelog` one: the last
  quote is T36). Record text in `final.json` and `status/*.result.json` must not hold words the not-verified part refuses (such as 'the lead' or
  'sandbox'); a CURATED key in `parts_close.py` is tied to the hash of the T36 `unverified` item 13: a later edit of any item of T36 `unverified`
  must keep the hashes in step (`tidy_item` raises on a stale hash).
- Contract: item 25 of section 14 now has sub-items (g) to (k) for chunk 2; items 24 (a), (g), (h) carry pointers. Open for the owner (to be written as
  owner questions after Q39): the labels of the D16 frame (F3); the names of events that hold a listed word of another class (F6); the reading of
  `W0`/`W1` as ages in a retention sentence and the D5 complement rule (F4).
- Recorded outputs that chunk 2 made false (the final replay re-records them): T19 Step 4 `656 passed` is now 674 and its `tests/test_rules.py`
  run `20 passed` is now 27; T20 Step 4 test_rules run; whole-suite counts quoted from T04 on (4,365 now).

## Chunk 3 (F8 to F11): what changed

- F8 (XT-01, plan text only, no sandbox change): T30's quote of `verify_claims.py` no longer holds the lifecycle block (`retention_lifecycle` is
  `_empty("D19")` again until T32); T32's quote is the T30-to-T32 diff of exactly that block (the 15 forms, the faults `lifecycle` and `churn`, their two
  patterns, `_lifecycle` and its call). T30 patched by hand (only the fenced body of its `verify_claims.py` block), T32 prose edited in `.md` and
  `.tpl.md`. A later change of the lifecycle words edits T32's quote (T32-era text) and T36's, the last quote. T30 and T32 stay unsafe.
- F9 (SIGNAL-04, DEF-02; `gates.py`, `tests/test_gate_states.py`): an onset that is `none` closes condition 4 with its own words,
  `no onset was found: the series does not move in the headline's direction on any day of the pair` (`gates._NO_ONSET`, the only copy of the words);
  `not_located` keeps `the onset is not located`; the blocker `onset_not_located` is raised for `not_located` only. T35 now quotes
  `tests/test_gate_states.py` whole after `test_report_sections.py` (its last quote; T28's quote is an earlier era). `spec_refinements` has 19 then 20
  entries; `refinements()` in `parts_close.py` has both. T35 patched by hand in `.md` and `.tpl.md`; T35 stays unsafe.
- F10 (SIGNAL-01, SIGNAL-03; `quality.py`, `cohorts.py`): `rows_complete` fails a table that does not hold every day (week) of the current or the base
  window (earliest missing day and its side, whatever `data_through` says; the window before the base is not required); a retention cohort with no row
  is an unknown size, never 0 installs (`cohorts.installs` leaves its row out, cell sizes are `None`, `RetentionCell.absent_row`, `parts_sum_to_total`
  says `no row for <cohort> D<age> <row>`, the retention headline reads it as a cell not yet observable). T34 now quotes `tests/test_quality.py` and
  `tests/test_diagnose.py` whole (the latest quotes; T05 and T10 are earlier eras). T33 re-expanded (safe), T34 rebuilt against an era tree (unsafe, red run
  re-recorded). `decompose` still divides by the days of the window (no raise: it turns a failed check into an InputError). Refinements entry 20.
- F11 (RG-01, RG-04, RG-05; `readers/retention.py`, `readers/players.py`, `quality.py`): `read_players` refuses an empty `player_id`; `read_retention` refuses a
  single segment column that holds `all` in no row (before the limit on segment values); `rows_complete` fails a retention column or segment value that
  differs from the breakdown only in letter case (a failed check withholds every figure). T31 and T33 re-expanded (safe); T34 patched by hand (unsafe),
  `T34.red.txt` re-recorded (era-33 tree: 61 failed, 7 passed, 137 deselected).
- Test counts: 4,402 (4,365 + 2 F9 + 28 F10 + 7 F11); F8 adds none. Per file: test_cohorts +9, test_diagnose +2, test_gate_states +2, test_players +1,
  test_quality +13, test_retention_pipeline +8, test_retention_reader +2.
- `final.json`: `modifies_existing` of T34 gained `tests/test_quality.py` and `tests/test_diagnose.py`, of T35 `tests/test_gate_states.py` (lead edit);
  `check_deps.py` still reports 40. Record text must not hold the words the not-verified part refuses.
- Contract: item 25 of section 14 has sub-items (l) to (n) for chunk 3 (the words of an onset that is `none`; the reach of a window and the cohort with no
  row; the empty player id, the segment column without `all`, the case-only spelling check).
- Open owner-question candidates from chunk 3 (to write in R4c, after Q39 and the three of chunk 2): whether a table that holds a window only in part is
  valued on the days it holds (F10); whether a one-letter spelling mismatch between the retention and breakdown files is a failed check or a note
  (F11, the plan's choice); the players question and the retention-reader question could name the new refusals (F11 left their wording as it was).
- Recorded outputs that chunk 3 made false (the final replay re-records them): T34 Step 4 (584 passed for the Step 4 test run, the rules run 144 passed),
  T35 `test_rules.py` run (158 passed, now 264), whole-suite counts quoted from T04 on (4,402 now); T34 mutation text says 79 hand-made changes (74
  refused, 5 not), older T34 unverified item 6 (53 made, 48 refused) was left as F10 found it.
- T35 Step 2 red run does not run `tests/test_gate_states.py`; the red evidence for the new rows is in the fixer's journal only.

## Chunk 4 (F12 to F15): what changed

- F12 (RG-02, RG-06, SAFE-03, DER-07; `readers/docx.py`, `tests/test_reader_docx.py`, `tests/test_reader_table.py`, `tests/test_ledger.py`): `words()` reads only the
  children of a run (`w:t` as text; `w:tab`, `w:ptab`, `w:br`, `w:cr` as one space; `w:noBreakHyphen` as `-`; the tab stops of a paragraph's properties are no
  tab); `_through()` looks through content controls (`w:sdt`/`w:sdtContent`) of the body, of a table and of a row, at any depth. `_HIDDEN` (`w:vanish`,
  `w:specVanish`, `w:webHidden`, on a run or a paragraph mark, switched off by `0`, `false`, `off`) is refused. Every statement is narrowed: text hidden through a
  style, white or tiny text and text-box text inside a paragraph are not looked for and may be read (README, reader docstring, T02 Limits, Amendment 8 `word`
  in `parts_close.py`, the not-verified bullet and the Why of the owner question `reader_limits`; one wording in all of them). The seven guards of
  `test_t02_guard.py` are tests of the project now: 24 of the 31 uncaught T02 changes stay recorded. T02 patched by hand (plain Markdown), T37 re-expanded
  (only the README block differs). A table of contents that Word writes is believed to mark its page numbers `w:webHidden` (so a brief with one is refused as
  hidden text): from the format as the fixer knows it, no file written by Word was read.
- F13 (COV-02, MIN-01; `tables.py`, `report.py`, `tests/test_rank.py`): `tables.header_values(header)` is the one header-value function (`mapping_block` loops over
  it, `report._mapping_json` calls it; `report._header_values` and the `HEADER_KEYS` import of `report.py` are gone; typed `dict[str, str]`, keys that hold a
  value, in `HEADER_KEYS` order). `tables._HEADLINE_RATE` carries the four no-change rates (`not located 0.00% and 0.16%, onset_days above 7 in 0.01% and
  6.69%`), typed by `ONSET_RATES` in the T27 rank test. T27, T28, T29, T32 and T34 patched by hand (all unsafe; the constant only in T28, T29, T32); T14 and T24
  keep the old text with the old test. A mutant that returns the keys in the dictionary's own order is refused by no test (the orders agree for every key).
- F14 (COV-01, CIT-06; `parameters.py`, `verify_evidence.py`, `draft.py`, `tests/test_draft.py`, `tests/test_parameters.py`, `tests/test_verify_evidence.py`): the
  500 characters go to every `coincides` sentence, whatever its frame (the owner's default stands; the committed contract 7.1 says `with the frame F4`). Every
  statement says so; the prompt reads `500 for a coincides sentence` (T36 re-expanded; T16 and T29 carry the one-line change, T03 and T18 patched by hand, T03
  records edited only to rename a test). `spec_refinements` has 21 entries; `refinements()` in `parts_close.py` has the 21st (the contract's reading, the plan's
  default, the way to restrict it). No test added.
- F15 (GAPS-07; `tests/test_log_pipeline.py`, test only): `test_a_rate_that_fell_beyond_all_its_earlier_changes_still_has_no_relation_or_candidates` (rows `a-ratio` and
  `a-funnel`; the funnel row is the fixer's addition: a mutant that reads a funnel as additive in `_with_log` survived the whole suite with the ratio row only).
  `ratio_run(tmp_path, table=D1, header=RATIO_HEADER)` takes a table and a header; constants `DAYS`, `CURRENT`, `RATIO_DAYS`, `FUNNEL_DAYS`. The plan's reason for the gap
  (about 20 weeks of a rate) is replaced by the real one (no test joined a daily ratio series with a log). T27 prose and mutation record edited by hand, T36
  re-expanded.
- Test counts: 4,429 (4,402 + F12 25 + F15 2; F13 and F14 add none). Per file: test_reader_docx +22, test_reader_table +2, test_ledger +1, test_log_pipeline +2.
- `final.json` (lead edits, before-copy `work/patches/fixd-chunk4/final.json.before`): `modifies_existing` of T21 gained `tests/test_verify_claims.py` and of T24
  `tests/test_tables.py` (both sections quote the file whole after the task that made it; found by comparing the quotes of every section with the lists, not
  caused by this chunk); `spec_refinements` is 21 (F14 wrote it). `check_deps.py` still reports 40.
- Contract: item 8 of section 14 is narrowed in place (the start of the item, which the assembler matches, is unchanged); item 25 has sub-items (o) and (p) for chunk 4
  (the Word reader; the 500 characters for every `coincides` sentence).
- Open owner-question candidates from chunk 4 (to write in R4c): whether text hidden through a style, white text or tiny text should be refused as well (F12 only
  narrowed the statement); whether the 500 characters go to every `coincides` sentence or to the frame F4 only (F14, the plan's default stays, the restricted
  reading is refinement 21).
- Recorded outputs that chunk 4 made false (the final replay re-records them): T02 Step 4 (`72 passed`; its five files collect 96), whole-suite counts quoted from T04
  on (4,429 now), the README line `4,136 tests pass` (F19 removes it).

## Chunk 5 (F16 to F18): what changed

- F16 (COV-01, DER-03, DER-04; `tests/test_independence.py`, README, T00, T37): the test now collects every name imported from `analyst_iv` by every `.py` file of
  `src` and `tests` (`ast.walk`: a lazy import, a star import and `import analyst_iv.x` count) as `module.name` and refuses any that is not one of the nine
  (`SLICE_1_NAMES`; a task that imports another name changes `SLICE_1_NAMES`, and `IMPORTED` if it loads another module, in the same step). The lab's name is a
  case-insensitive pattern (`analytics`, one of space, underscore or hyphen or nothing, `lab`) and is searched in every file under `tests/` except `__pycache__`
  (`files_under`; the compiled files hold the checkout path). Reach stated in T00, the file docstring, the README and the not-verified bullet: static imports and
  text only; `importlib`, `__import__` and names built from strings are not seen; `import anthropic` in the package's own modules is refused by no scan. T37 check 1
  is unchanged (it reads `src` only because the test covers `src` and `tests`; its Guards cell, Why paragraph and Limits bullet are corrected). The origin-header
  script of the design cannot be delivered (the origin tree is not in the repository), so refinement 22 records it (`final.json` `spec_refinements` has 22 entries;
  `refinements()` in `parts_close.py` has the 22nd); the owner box (`_base_paragraph`), the not-verified bullet and the gate text say that source headers are
  checked by a tool of the plan while the plan is built, the test headers by no tool. T00 patched by hand (plain Markdown), T37 re-expanded (safe).
- F17 (DER-02; tests only, `tests/test_figures.py`, `tests/test_verify_claims.py`, `tests/test_verify_evidence.py`): slice 1's plan changed seven of its test blocks
  after `d9a6907` (checked: every source block is the same at the branch head). Of the 65 rows it added, 45 are carried and 20 are not (report 8 rows and 5 assertions,
  gates 2, counts 9 have no code here; one figures row is equivalent). The sandbox gains 41 rows: figures +35 (27 `next-to-U+XXXX` rows that each refuse one widening of
  a range of `figures.is_blank`, the old file refused none; 7 more widenings change nothing), verify_claims +4, verify_evidence +2. The rows come from the `unicodedata`
  of Python 3.12. T18, T19, T20, T24, T25 (unsafe) patched by hand in the fenced bodies, prose in both `.md` and `.tpl.md`; T36 re-expanded.
- F18 (NEWC1-03, NEW2-03, NEW2-07, NEW2-08, DER-05, DER-08; headers, `tools/check_headers.py`, T00, T02, T04, T08, T09, T16, T17, T18, T19, T29, T30, T34, T36, front
  glossary, Base paragraph): each of the 22 derived files names the block and the lines of its fenced text in slice 1's plan at `d9a6907` (checked again for all 22 by
  `work/check_origin_lines.py`; the commit is an ancestor of `main-88v6ax` and NOT of `origin/main`, so the branch must keep that history). Glossary row `Plan tree`. The
  tool now also checks that `New here: every other definition` holds no definition of the origin, that an `N other definitions` count is the true number, that a file
  keeping under 90 percent of the origin's definitions has a `Left out here` line, and that `New here: none` means none; that found `draft._FIELDS`, `draft._RULES`,
  `report._CUT`, `tables._withheld` (now Adapted) and three definitions of `ledger.py` left out and unnamed. The Base paragraph counts 19 files with a header and 3 test
  support files, and says about 15 further test files carry none (typed, counted once by the fixer). No test, count or output changed.
- Test counts: 4,481 (4,429 + F16 11 + F17 41; F18 none). Per file: test_independence +11, test_figures +35, test_verify_claims +4, test_verify_evidence +2.
- Contract: item 25 has sub-items (q) the independence of the project and the scripts of the design, (r) slice 1's later guards, (s) the origin headers (the script
  `work/add_item25_chunk5.py`). No section-14 item was added.
- `final.json`: nothing to change by hand (F16 wrote refinement 22); `modifies_existing` vs the quotes of every section compared by `work/check_modifies.py`: 0 problems.
- Open owner-question candidates from chunk 5 (to write in R4c): whether the design's sentences about scripts (lines 37, 56, 162) stay or are reworded to say test and
  plan-only tool (F16, refinement 22 states the plan's default); whether the origin tree of slice 1 should be committed so that the header script can be delivered.
- Recorded outputs that chunk 5 made false (the final replay re-records them): T00 Step 4 (`27 passed`, its 27-dot line; now 38) and the T00 record `unverified[0]`;
  T18 Step 4 (61) and T19 Step 4 (692) were computed by the fixer from row counts, not run on the era trees; whole-suite counts quoted from T04 on (4,481); the README
  line `4,136 tests pass` (F19 removes it).
- Stale items the F16 fixer saw and did not touch (F23 or the final pass may take them): the not-verified bullet still says `add a test that makes the checker of
  tests/schemas.py report a problem` although F2 deleted that file; `status/T00.result.json` `unverified[4]` says the nine modules load (`IMPORTED` lists one).

## Chunk 6 (F19 to F23 and FD): what changed

Only the README of the sandbox, one comment of `parameters.py`, the sections, the records and the assembly changed; no test was added or removed (4,481).
- F19 (README, T37, T38): the package README prints no count of tests, rule rows or forms and has no sections `What the tests guard`, `Decisions` or the table of
  stand-ins (two sentences stay in `Install and run`); `The live run has not happened.` stands once; a paragraph `What is sent`; the fence sentence says untrusted text
  reaches a prompt only inside a fence and that segment and metric names are also enum values of the output schema; inflected and hedged forms of listed words pass
  (28 of 28 tried, added to Q6). T37 lost the mutation of the test count (23 changes, 21 refused, 2 not on purpose; the status change is also not refused).
- F20 (T38): Step 4 prints the sentence text and every stored problem line with `repr`; `run()` refuses a reused name (`test ! -e`); the ledger of the draft call is now
  measured by the assembly (`common.MEASURE_SCHEMA` 3, `measured.json` `ledger_case` {case, six_weeks, limit}; marks `ledger_entries`, `ledger_characters`,
  `ledger_six_characters`): about 360 entries and 70,000 characters, about 85,000 for the six-week input. The owner box stays at its word limit.
- F21 (owner questions): new statuses `closed` (Q1, with the arithmetic of the 165 and 164) and `withdrawn` (Q18, numbering kept), so there are five statuses; marks for
  the sums (`examples_sum_contract`, `examples_sum_tables`, ...) are read from the committed contract line and the build raises if they stop holding; hand-measured
  numbers are typed once in `parts_close._MEASURED_ONCE`. Q5, Q9, Q10, Q11, Q12 and Q25 have corrected premises. T35 Limits bullet on `p_min` rounding is gone (false).
- F22 (citations): `spec_refinements` 22 to 26 (four new entries: cuts of a ratio dimension, `rows_complete` in a ratio or funnel table, the reversal of a ratio
  split, a day with no denominator) and the `parameters` entry rewritten; Amendment 2 counts the modules with `# Origin:` (seven of eight) and raises otherwise;
  T03, T07, T15, T23, T25, T28, T33, T34 cite exact sections. T25's Limit must keep its start `At the cut line the rules <list> have no code, and
  diagnosis.json still lists D1 to D<n> as verified` (`parts_front._cut_gap` reads it).
- F23 (plan text): `final.json` `depends_on` of 23 tasks equals each task's own `Depends on` line; `lint_document` compares the two (check_row) and Step 5 of T00 to T17
  with the Tried on column (check_earlier_base); Base paragraph on branching from `origin/main` and the add/add recovery; glossary rows Mapping, Retention words,
  Reference papers, Writers; T24 Step 5 headline `73 of the 77` is literal (do not re-expand `T24.tpl.md`); front-review has `Quoted twice` marks
  (`superseded_percent`, `superseded_lines`, `quoted_lines`: these move when a section changes; F24 does not type them).
- FD: owner questions Q31 to Q39 (adv, roles, kind, pp, zero, rev, closing, livefail, raw) at the end of `close-questions.md`; `spec_refinements` 27 (twelve generators of
  planted causes); the deferred findings are Limits and unverified items (T14, T20, T29, T32, T35, T36, T37) and a subsection of the not-verified part with three wordings
  of the committed contract. The owner box is at exactly 1,100 words: any word added there must displace one.
- Counts for F24 (read them from the build, do not retype them): 39 entries Q1 to Q39, 38 live (Q18 withdrawn), 1 closed (Q1); the fixer of FD counted 27 open,
  6 defaults, 4 answered, 16 questions where built differs from recommended, 27 refinements, 337 unverified items in the per-task lists.
- Contract: item 25 has sub-item (t) (script `work/add_item25_chunk6.py`), and nine passages of items 2, 11, 20, 22, 23, 24 and the stub of section 10 were corrected in place
  (the missing example, the README counts, the `p_min` print, the 21.5 s, the origin header of `readers/docx.py`, `retention.ages`, D1 to D19, the free-text notice). No section-14 item was added.
- `final.json`: T37 `assertions[1]` reworded, a bracketed note leads `writer_notes` of T37 (the old structure and totals below it are history), `design 4` dropped from T03
  `contract_refs`. Still carrying older numbers (F24 decides): T36 `demo` (`4,136 tests`), T36 `assertions` (209 rows, 74 Pass, 135 Fail) and `behaviours_guarded`, T37 `writer_notes`
  totals paragraph. None of this text is printed in the document (grep of the installed document: 0 hits for 4,136, 209 rows, What the tests guard).
- Recorded outputs that chunk 6 made false: none new; the T24 Step 5 headline is literal. The final replay still re-records T00 Step 4, T18 and T19 Step 4 and the suite counts.
- Open owner-question candidates after Q39 (R4c): the earlier list of chunks 1 to 5, and from chunk 6 whether the design's row `After the merge` (design line 235: the Decisions table
  moves to the README) stays now that the README has no Decisions section; whether to commit slice 1's origin tree. Stale items: `status/T00.result.json` `unverified[4]`.

## Chunk 7 (F24): what changed

Sections, records and the assembly only; the sandbox is byte-identical (4,481 tests).
- Running tallies of example sentences are gone from Step 4 and Limits of T19, T20, T21, T27, T30, T32, T34, T35, T36 (prose only, `.md` and `.tpl.md` alike; these stay UNSAFE
  to re-expand). T36 Limits states the total once (164; all but three are rows by text and verdict). The cut line is 64 and `refinements()` raises unless design step 4 minus two
  equals the cut task's record. The era chain is in the records (`examples_passing` of T18 to T37; `work/fixd-F24/era_count.py`) and not printed.
- Front matter lines 17 and 29 print `164 ... (it states 165, Q1)` and `64 of the 164` from marks (`examples_final`, `examples_contract`, `cut_examples`); the owner box lost 10 words and is at 1,100.
- Q1's answer names the four committed statements of 165 (contract 1; design 11, 12, 15) through `parts_close._count_statements`, which raises if the committed files change.
- Index cells: T02 96 and T09 75 now equal Step 1; the build's `more for 8, fewer for 9` sentence was recounted and agrees. T02 Step 5 says what its 71 counts.
- Not done on purpose: a row flag (rows do not map one to one to records), a lint of Index cells against Step 4 (T00, T04, T15 differ only because the replay will re-record them).
- Recorded outputs that are stale and the final replay must re-record: T02 Step 4 (`72 passed`; its five files collect 96), T09 Step 4 (`58` and `17`; Index 75), T00 (`27` against 38), T04 (184 against 179), T15 (57 against 56); then re-read the Index cells of T00, T02, T04, T09 and T15 against them.
- Unprinted `final.json` fields (assertions, demo, writer_notes of T19 to T37) still carry the tallies and totals of the time each task was built (T36 `demo` 4,136); nothing prints them.
- After F24 the work of R4c is: questions Q40 and later for the candidates listed above, the `AM_PLAIN["fix2"]` text for all groups, the mutation run for the new fixes, then R4d.

## R4c text run (2026-12-30 ~14:30Z): checked by me
- Workflow wf_e50e09ba-778 (7 agents, 0 failed): writer 1 (casespell Q40, event_names Q41, readings, reader_limits), writer 2 (players, ret_reader, reserved, closed_lists, adv, design_stay, Refinement 28, fix2 amendment, glossary/Base paragraph, two limits items), verifier rounds 0 and 1 (problems, repaired), round 2 pass.
- My checks: sandbox, sections, contract, base2, baseline3 unchanged since work/marker-r4c-text-start (find -newer empty); final.json spec_refinements 28; check_final --contract 0/0; check_coverage 0/0; stale_terms 0; assemble x2 exit 0, lint PASS (39 sections, 387 headings, 868 links), sha256 prefix f1ef7565a1de2a26, 6,306,872 bytes, 125,725 lines, identical; after the CONTRACT.md edit (item 25 (v) and the four corrections) the hash is unchanged (CONTRACT.md is not read by the build).
- Counts: 41 questions, 40 live, 29 open, 6 default, 4 answered, 1 closed, 1 withdrawn, 19 built differs, 28 refinements, 25 amendments, owner box 1,099 words.
- Contract corrections made in contract/CONTRACT.md (before-copy work/patches/r4c-contract/CONTRACT.before-v.md): 24(a), 25(l) missing-day half and "nineteenth", 25(n) "fourth", 25(s) history of the branch and the script; sub-item 25 (v) added. The words of _NO_ONSET are NOT yet corrected (R4c-S).
- Verifier's open nits, left: typed counts in Q3 item ranges and Q41 (30 names, 6 refused, 24 passed) are not computed by the build (no tool guards them); Amendment 8 sits in AM_PLAIN (consistent with Q9's wording).
- Suggestion left undone (writer 2): the refinement "When the design and the contract are deleted" quotes only the first half of design row 9; the Decisions table half is stated in the design_stay question only.
- Still to do: R4c-S (sandbox: not-due cohort, _NO_ONSET words, report.py header), then gate L41, counts, assemble x2, backup; the mutation run over the final tree.

## R4c-S run (2026-12-30 ~20:00Z): checked by me
- Workflow wf_34b92635-479 (task w53x547cw): 3 fixers (S1 not-due cohort, S2 _NO_ONSET words, S3 report.py header), verifier round 1 "problems" (T34 record 68 -> 70; tables.py header repeated the false claim), repairer, verifier round 2 "pass" (4 nits left, see below).
- I checked: only cohorts.py, gates.py, report.py (header), tables.py (header), test_cohorts.py (+3 rows), test_gate_states.py (constant), test_retention_pipeline.py (+2 rows) differ from work/r4cs-before; pyproject unchanged; I read the four source diffs.
- Gate L41 (work/gate-L41.out): pytest 4,486 passed in 146.0 s, ruff clean, check_imports 15/0, check_headers 19 pairs 0 problems, copy markers 0, gate PASS.
- Per-file counts (work/old34/counts_new7.txt): only test_cohorts.py 94->97 and test_retention_pipeline.py 61->63; total 4,486 in 67 files.
- section_state (work/section_state-c9.out): no non-SUPERSEDED "differs"; the one "file missing" line is tests/case/case_numbers.py (known, deleted by T36).
- check_sections 150 blocks / 115 superseded / 0 problems; check_final 0/0 (39 tasks, 33 layers); check_coverage 0/0; stale_terms 0; check_modifies 0 (7 note-only); check_deps 40 (known); check_origin_lines 22 ok, 0 bad.
- assemble x2 (work/assemble-c9-1.out, -2.out): exit 0, lint PASS, sha256 5ed310a859b3c1df, 6,314,630 bytes, 125,824 lines. Installed plan: "4,481" 0 hits, "4,486" 6 hits, old no-onset words 0, "which no module here holds" 0.
- CONTRACT.md: 19 (b), 19 (g), 25 (l), 25 (v) last sentence edited; new sub-item 25 (w) = the R4c-S group (before-copy work/patches/r4cs-contract/CONTRACT.before-l-w.md).
- Nits left by the verifier: (1) no test pins a due cohort with no row in the BASE window of an ordinary pair (the mutation run should show it); (2) line `new_players_not_read` names "a retention table" as the remedy for a not-due cohort that has no row although one was supplied; (3) the base report differs from before in exactly two lines (ev1, ev4 line 4: the new `none` words); (4) the "Adapted here" lists of verify_figures, verify_claims._used, test_independence are incomplete, not false.
- Side finding V4 (pre-existing): line 4 of every event reads "the onset is not located" when a data check failed and the onset entry is withheld. Group S4 (wf-r4c-s4.js, generator work/r4cs4/make_wf4.py) fixes it; snapshot work/r4cs4-before, marker work/marker-r4cs4-start.
- Recorded outputs that are stale and the final replay must re-record: T34 Step 4 (580 / 144 passed lines) and every whole-suite count from T33 on (4,481 -> 4,486) in T33..T38 Step 4 and closing commands; T35 Step 5 count typed by hand (check against work/T35/mutations.json).

## R4c-S4 run (2026-12-30 ~20:35Z): checked by me
- Workflow wf_584a997c-dbc (task wd7r74j1y): one fixer, verifier round 0 "pass" (5 nits). Change: gates.py one line (`if onset is None or onset.withheld:` in `_onset_read`), tests/test_gate_states.py one new test (+constant CHECK_FAILED, two imports); Refinement 29 added (final.json spec_refinements 29, parts_close.py list R); T35 records 44 -> 46 mutations; T35 prose and blocks patched by hand (unsafe section).
- I checked: diff against work/r4cs4-before is exactly gates.py and test_gate_states.py (read both hunks); gate L42 (work/gate-L42.out): pytest 4,487 passed in 169.0 s, ruff clean, imports 15/0, 20 "0 problems" lines (19 header pairs + imports), copy markers 0, PASS. Per-file counts (counts_new8.txt): only test_gate_states.py 82 -> 83; total 4,487, 67 files.
- check_sections 150/115/0 problems; check_final 0/0; check_coverage 0/0; stale_terms 0; check_modifies 0; check_deps 40; check_origin_lines 22 ok 0 bad; section_state (work/section_state-c10.out): no non-SUPERSEDED differs, only the known case_numbers.py "file missing".
- assemble x2 (work/assemble-c10-1.out, -2.out): exit 0, lint PASS (869 links), sha256 eb5e5d5a2dec64b1, 6,317,904 bytes, 125,848 lines. Installed plan: "4,487" 6 hits, "4,486" 0, "4,481" 0.
- CONTRACT.md: 25 (l), 25 (w) side finding, section 7.5 line text and row 4 of the line table edited; new sub-item 25 (x) (before-copy work/patches/r4cs-contract/CONTRACT.before-x.md).
- Left (nits, not worse than before): other odd lines of a failed-check report (chance count "no onset date", lag cells n/a beside a withheld onset cell; "Outside the usual range?" all withheld but followed by "2 of 4 looks exceeded"; gate line 2 "FAIL; cannot_be_judged, n 0"); Refinement 29 quotes the same committed sentence as Refinement 19; the reason returned by _onset_read for a withheld onset is unreachable in a run and pinned by no test (mutation of it not caught).
- Stale recorded outputs for the final replay: T35 Step 4 first run (189 passed, now 190; its tests/test_rules.py run 158 passed was already stale), T34 Step 4 (580/144), every whole-suite count from T33 on (-> 4,487).
