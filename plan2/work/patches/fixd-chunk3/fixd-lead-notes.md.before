# What earlier fix groups changed (the lead keeps this current; read it first)

State after chunk 2 (groups F1 to F7), gate PASS, whole suite 4,365 tests, ruff clean, assemble exit 0. The first part
below is chunk 1; the section 'Chunk 2' after it lists what F4 to F7 changed.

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
