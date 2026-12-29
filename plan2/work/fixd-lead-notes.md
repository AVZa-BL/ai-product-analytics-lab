# What earlier fix groups changed (the lead keeps this current; read it first)

State after chunk 1 (groups F1, F2, F3), gate PASS, whole suite 4,222 tests, ruff clean, assemble exit 0.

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
