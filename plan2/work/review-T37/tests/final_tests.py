import json
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/"
S = P + "sandbox2/analyst-iv-diagnose/"
W = P + "work/review-T37/tests/"
out = {
 "lens": "tests",
 "findings": [
  {
   "id": "R3-01", "severity": "minor", "task": "T36",
   "file": P + "sections/T36.md",
   "claim": "T36 deletes tests/case/case_numbers.py because 'the pipeline tests assert every figure it printed'. That is false: six figures it printed are in no test.",
   "evidence": "I extracted the script from T01 (375 lines), generated the case data and ran it: 36 report lines, 45 two-decimal figures. 9 of the 45 appear as text in no tests/**/*.py or tests/data json. Three (-1.72, -4.23, 0.80) are held unrounded (-0.017171, -0.042337, 0.007980) in tests/test_retention_pipeline.py, so they are covered. Six are in no test in any form: country=US and country=ROW weekly-change min/max (-2.40 / +4.28 and -1.50 / +4.04) and the contribution_pp of the crossed cells iOS;US and iOS;ROW (-5.08, -3.51); tests/test_decompose.py pins the crossed rows with six fields, not contribution. The deletion itself is safe: `! grep -rn case_numbers src tests --include='*.py'` gives rc 0 and only T01 creates the file. Sentence at T36.md line 9961.",
   "fix": "Reword to 'every figure that a test asserts is also asserted without the script', or pin the six figures in the test that holds the case's crossed rows and the country weekly changes, then keep the sentence."
  },
  {
   "id": "R3-02", "severity": "minor", "task": "T34",
   "file": S + "tests/test_retention_pipeline.py",
   "claim": "T34 and the docstring and comments of tests/test_retention_pipeline.py say the case figures are counted again 'with the formulas written out (a Wilson interval, Newcombe's hybrid interval, sums over days), never read from the code'. The file has no formula.",
   "evidence": "`grep -nEi 'NormalDist|sqrt|wilson|newcombe' tests/test_retention_pipeline.py` gives only the docstring line 5, the comment line 114, the column names at lines 126-127 and a table header at line 670: no interval is computed in the file. CELLS, CONTRASTS and SEGMENTS are literal numbers plus a pooled() helper that sums days. The formulas are in P/work/T34/ref.py, outside the project and outside the section's Files list. The same claim stands in the section at lines 3, 13 and 48-50 ('the Wilson and Newcombe formulas ... written out in the test'). CELLS also repeats the cell figures of COUNTS in tests/test_cohorts.py.",
   "fix": "Reword the docstring, the comment and the section to 'literals computed once with a script that is not in the repository (the interval formulas are pinned by tests/test_cohorts.py)', or put the reference formulas into the test."
  },
  {
   "id": "R3-03", "severity": "minor", "task": "T34",
   "file": S + "src/analyst_iv_diagnose/diagnose.py",
   "claim": "Three user-reachable branches added by T34 in diagnose.py are executed by no test of the 65 test files (lines 168, 221-222 and 461-464), and the writer's Limits do not list them.",
   "evidence": "Line coverage with a sys.monitoring plugin over 65 test files (only test_independence and test_case_files were not run, they do not call diagnose). Reachability probes on a patched copy with HIT markers: (a) a retention file whose header has no retention keys gives needs_answers [('missing','header.retention.metric','the header has no retention keys; give retention.metric and what a retained install is...')] and HIT 168; (b) a retention headline with `as_of: 2026-11-24` gives ('data','retention','the retention at D1 cannot be taken: the denominator of 2026-11-23..2026-11-29 is 0, so no...') with HIT 463 and HIT 222 (the same branch ends at lines 461-464 and the question at 221-222).",
   "fix": "One parametrized test in tests/test_retention_pipeline.py with two rows (header without retention keys; as_of that leaves a zero denominator) that asserts the returned question, or delete the branches if the owner does not want them."
  },
  {
   "id": "R3-04", "severity": "minor", "task": "T35",
   "file": S + "src/analyst_iv_diagnose/hypotheses.py",
   "claim": "The `scope == 'all'` branch of `_read_segment_rate` (hypotheses.py line 672) is reachable and executed by no test.",
   "evidence": "Coverage over 65 test files: line 672 uncovered. Probe in a patched copy: `fit(ledger, 'rate_moves_with_movement', scope='all', event=None, headline_kind='additive')` on set B returns 'same sign, size not read ... all D1 retention -2.08 pp, 95% interval -3.92 to -0.24 pp' and prints HIT hyp672.",
   "fix": "One row in tests/test_hypotheses.py (or tests/test_gate_states_retention.py) for the all-scope rate fit with that sentence, or remove the branch."
  },
  {
   "id": "R3-05", "severity": "nit", "task": "T34",
   "file": S + "src/analyst_iv_diagnose/quality.py",
   "claim": "quality.py line 244 (`_cells_complete` with `table is None`) is dead from the pipeline and is executed by no test.",
   "evidence": "Coverage: line 244 uncovered. A retention headline with no retention file raises `InputError: headline: retention needs --retention FILE` before run_checks is called, so the branch cannot be reached through the CLI. Nothing else calls `_cells_complete`.",
   "fix": "Delete the branch (or the `table is None` parameter handling) and keep the InputError as the only guard."
  },
  {
   "id": "R3-06", "severity": "minor", "task": "T36",
   "file": S + "tests/data/rules/retention_words.json",
   "claim": "Rows 15 (D13 FAIL, fixture weekcohorts) and 40 (D13-clause FAIL, fixture case) repeat the matrix cells [weekcohorts-none] and [case-daily] of test_retention_words.py::test_the_installs_clause_is_the_one_that_the_ledger_allows. They guard nothing the matrix does not.",
   "evidence": "idrows.py compares the two rows with the matrix cells: same text, fixture, ok and why; they differ only in `cites`. Cut proof on a copy (copy5, rows 15 and 40 deleted, 44 rows left): mutation T36-23 (any of the three installs clauses stands whatever the ledger holds) was caught by 9 tests in the sandbox and by 7 in the copy (the 7 matrix rows); T36-24 (1), T36-25 (3) and T36-26 (2) failed the same counts as in the full tree. No other mutation of the 44 fails either row. test_rules.py still passes on the other rows and test_completeness fails only on `rows` 207 != 209 and `fail` 133 != 135 (the other keys, including every contract example, are identical). The writers' own Step 5 cut the same repetition from test_event_frames.",
   "fix": "Delete rows 15 and 40 from tests/data/rules/retention_words.json and set rows 207 and fail 133 in tests/test_completeness.py (and the counts in the T36 section prose: 209 to 207 rows, 135 to 133 fail). Rows 12 and 13 equal the diagonal matrix cells too but are contract example sentences: keep them."
  },
  {
   "id": "R3-07", "severity": "nit", "task": "T36",
   "file": S + "tests/test_completeness.py",
   "claim": "test_completeness pins `rows: 209` as well as `pass: 74` and `fail: 135`; rows is their sum.",
   "evidence": "In a copy I deleted one row of tests/data/rules/contrast.json: the test failed on both `rows` (208) and `fail` (134). With the `rows` key removed from both dicts in the copy, the test still failed on `fail`. A second key breaks together with the first and guards nothing more.",
   "fix": "Drop the `rows` key (lines 30) from the expected and the counted dict."
  },
  {
   "id": "R3-08", "severity": "nit", "task": "T34",
   "file": S + "tests/test_retention_pipeline.py",
   "claim": "In test_the_retention_installs_and_contrast_tables_print_the_entries_of_the_ledger the first two assertions (retention_tables and installs_table of the case against RETENTION_B and INSTALLS_B + NULL_RATES) repeat the Retention and Installs lines of test_the_report_has_a_retention_section_and_an_installs_section_between_where_and_the_log. Only the contrast_table assertion (six-week table) is unique.",
   "evidence": "Both tests assert the same two constants for the same case(): the report test through section(markdown, 'Retention') / section(markdown, 'Installs'), the other by calling tables.* directly (render_markdown calls those functions). In a copy (copy6) I deleted the two assertions and `diagnosis = case()`: mutations T33-8, T33-9, T33-10, T33-11, T33-12, T34-d1, T34-t1 and T34-t3 are still caught (4, 4, 4, 4, 2, 5, 1 and 1 failures; the print test still fails on T33-8..11 through its contrast assertion). In the full matrix the print test is never the only failing test of the pipeline file under any of the 80 + 42 mutations. Unverified: a bug that only the direct call sees, not the render, which I could not make by a one-line change.",
   "fix": "Delete lines 715-716 (the two assertions) and the `diagnosis = case()` line of that test, and rename it to say it prints the contrast table of the six-week table."
  },
  {
   "id": "R3-09", "severity": "nit", "task": "T33",
   "file": S + "tests/test_cohorts.py",
   "claim": "Row [before-the-table-or-near-its-ends] of test_an_event_without_a_whole_week_on_each_side_has_no_contrast is never the one that catches anything, and its event ids are asserted again at pipeline level.",
   "evidence": "Under the 80 T33 mutations plus one of mine (the before side widened by a week, caught only by [exactly-one-week-before]) this node never fails; 97 of 98 T33 nodes fail under some mutation. Deselecting it gives the same line coverage for tests/test_cohorts.py over cohorts.py (315 lines hit, lost none) and readers/retention.py (99 lines hit, lost none). The guard it exercises (`if days < CONTRAST_MIN_DAYS: return None`) is needed (removing it fails 40 tests), but the other rows of the test and the pipeline tests (T34 test_the_six_week_table_gives_the_contrast_of_the_two_events_with_a_week_a_side: 'the other four events have no 7 days'; T35 test_each_event_of_the_six_week_table_reads_its_own_contrast: ev1 and ev2 'too few') assert ev1, ev2, ev3 and ev6 of set C. Unverified: a hand-made change that only this row would catch; I did not find one.",
   "fix": "Delete the row, or keep it and say in the section why (it names the ends of the table at unit level). Weak cut: no mutation was found that makes it the sole catcher."
  },
  {
   "id": "R3-10", "severity": "nit", "task": "T37",
   "file": S + "README.md",
   "claim": "README.md line 259-260 says the package 'owns eight modules that slice 1 does not have (`errors`, `vocab`, `ledger`, ...)', but slice 1 on main has a `ledger.py`.",
   "evidence": "`find sandbox2 -name ledger.py` gives sandbox2/analyst-iv/src/analyst_iv/ledger.py (slice 1 on main; modules there: __init__, __main__, cli, documents, draft, ledger, mapping, proposers, readout, referee_bridge, report, verify) and src/analyst_iv_diagnose/ledger.py, whose header says 'slice 1's ledger.py as its plan tree wrote it (commit d9a6907; not on main)'. The same README says 'Not imported: slice 1's ledger', so the paragraph contradicts itself unless 'slice 1' means the plan tree.",
   "fix": "Write 'owns its own `ledger`' or move `ledger` out of the list of modules that slice 1 does not have, e.g. 'seven modules that slice 1 does not have and its own `ledger`'."
  },
 ],
 "checked_ok": [
  "Counts: collect-only row counts for every test file and for the whole suite (4136, as README and T37 say); every test named in the Test tables of T33, T34, T35 and T36 exists with the stated row counts.",
  "Files lists vs file blocks of T33-T37 are the same; every `<!-- file: -->` block equals the sandbox file, except blocks of an earlier task that a later task replaces (T34 gates.py, test_report_sections, test_verify_claims by T35/T36; T35 contrast.json by T36), and the last block in order equals the sandbox in every case.",
  "Recorded outputs: T34 Step 4 '488 passed' = 40+69+48+176+155; T35 Step 4 101 = 54+47, 3, 158 = 137+21; T36 Step 4 27 = 24+2+1, 706 = 210+496, 643 = 176+59+110+16+200+82. Step 2 red runs: T34 42 FAILED lines = '42 failed', T35 51 = '51 failed', T36 59 = '59 failed' (13 test_each_form, 2 test_retention_replay, 20 test_retention_words, 24 test_rules).",
  "Data files: contrast.json 21 rows (6 Pass/15 Fail) in the T35 block and 27 rows (8/19) in the T36 block; rules rows 209 (74 Pass/135 Fail), retention_words 46 (19/27), retention_figures 7, reasons 23, as test_completeness and README say.",
  "Ruff commands recorded in Step 4 of T33-T36 and `ruff check src tests` pass now. No later-task imports in T33-T35 tests from T36-modified files (checked with ast against work/T36/pre); T33 imports are all defined by T01/T04/T13/T14.",
  "T36 deletion of tests/case/case_numbers.py is safe: file absent, `! grep -rn case_numbers src tests --include='*.py'` rc 0, the quoted grep -lF counts (30, 5, 3, 3, 1, 1, 7) match exactly now, only T01 creates the file so `rm -f` in order is safe. The T36 edits of five earlier test files are as described (test_event_frames, test_verify_claims, test_verify_binding, test_harness, test_table_72; test_log_pipeline docstring only).",
  "Part 3, 12 hand-made changes (3 per task) each applied to a copy and refused by the record's named test: T33-47 (test_a_cell_the_file_lacks_is_read_in_the_unit_of_the_ages_other_rows, 1 failed), T33-54 (test_a_header_without_retention_keys_reads_the_defaults, 1), T33-75 ([a-percent-only-export-names-the-first-missing-column], 1), T34-t2 (test_tables.py::test_the_movement_table_prints_the_entries_of_the_case, 5), T34-r1 (test_report.py::test_the_tables_of_the_case_come_under_their_headings_in_the_order_of_the_report, 3), T34-c7 (test_the_brief_is_read_against_the_retention_change_and_names_one_segment, 1), T35-12 (test_the_six_gate_states...[B], 5), T35-22 ([a-scope-with-no-column], 1), T35-24 ([B] and [C], 2), T36-15 (test_verify_binding.py::test_a_hypothesis_cites_the_entries_its_prediction_reads, 6), T36-30 (test_retention_replay.py::test_the_two_week_table_keeps_every_sentence_and_prints_what_code_writes, 1, the only catcher), T36-41 (test_harness.py::test_a_recipe_puts_replaces_and_removes_and_an_empty_remove_is_an_error, 1).",
  "Mutation records: T33 80 of 80 caught, T36 44 of 44 caught; T34 42 with exactly the recorded uncaught ones (d6, d8, d9, g4, t4 give 0 failures on the pipeline file; t2 and r1 are caught only by earlier-task files); T35 28 of 31 read by my loader, all caught as recorded. Of the 98 T33 nodes, 97 fail under some mutation.",
  "No test repeats another one beyond R3-06, R3-08 and R3-09; no test only matches prose or a constant imported from the code under test (the only constants imported from src in the eight files are DEFAULT_MAX_REPAIRS in test_retention_pipeline and test_retention_replay, each used once or twice as a limit). No unreferenced module-level name in cohorts.py, readers/retention.py, the new tests, rules_harness or recipes; every dataclass field is read somewhere; every key of a rule row is read by the harness.",
  "Formula mutants of the intervals (T33-8..12, T33-35/36) fail 4/4/4/4/3/2/2 tests of test_retention_pipeline as well: overlap with the unit tests of T33, but the pipeline tests also guard the wiring, so not reported. Retained: test_the_prompt_teaches_the_age_the_definition_and_the_two_effects (sole catcher of T36-43) and test_completeness (earns its place by pinning the contract examples).",
  "T36 retention_words rows 12 and 13 equal diagonal cells of the installs matrix but are contract example sentences (test_completeness needs them), so kept. Row 32 (D10 shares FAIL) is the fixture the three matrix rows of test_each_word_of_a_shift_in_the_mix_needs_the_two_shares_of_its_segment read by its `why`: kept.",
  "T37: check 1 '9 names imported in src, 9 listed in README.md', check 2 '15 of 15 methods named', check 3 '3 of 3 places' all print as recorded now. README claims verified: 4,136 tests, 21 header keys, 17 word classes, 20 parameters, 30 events, 20 MB cap, exit codes, replay files, the named-not-computed list = contract 9.6 (15 items), counts 209/74/135/487/9. 'builds on analyst-iv only' holds (no referee, tracewright, specwright, numpy, scipy or yaml import; pyproject depends on defusedxml only).",
  "T37 root README patch: `patch -R` then forward on a copy of sandbox2/README.md reproduces it exactly; hunk context matches. The README offline demo (make_files.py then `analyst-iv-diagnose diagnose ... --no-model --out`) runs: 'status: ok; wrote diagnosis.md, diagnosis.json'. T37 mutation record: 24 mutations, the 3 uncaught are prose, as stated.",
  "Line coverage over 65 test files: cohorts.py and readers/retention.py have 0 uncovered executable lines under the retention tests; the uncovered added lines are diagnose.py 168, 221-222, 415 (d6, recorded), 461-464, hypotheses.py 672, quality.py 244 and 277, verify_binding.py 690 and 692 (see R3-03 to R3-05; 415 recorded by the T34 writer).",
  "All copies used for mutation (copy2, copy2_b, copy2_c, copy2_d, copy4) are identical to the sandbox src and tests (`diff -rq -x __pycache__`); copy5 and copy6 differ only in the intended data/test file. Nothing under the sandbox, sections, contract, final.json, status or partial dirs was touched."
 ],
 "not_checked": [
  "Whether T34, T35 and T36 Step 2 'red' recordings reproduce on the pre-task trees: only the counts were cross-checked for consistency (FAILED lines vs summary), the red runs were not replayed.",
  "The catch matrix uses only the writers' hand-made changes (T34 run on the pipeline file only, T35 on test_gate_states_retention and test_gate_seeds_retention only). Rows that never fail under them are not proven removable: the T34 pipeline nodes test_the_case_gives_the_cells_of_each_row_at_the_declared_age_and_lists_no_other_age, both rows of test_the_retention_movement_and_its_split_by_platform_are_the_same_in_either_headline, test_a_cell_that_cannot_be_observed_yet_is_not_a_hole_and_age_7_is_not_read, [every-cell-observable] and [no-installs]; the T35 rows [down-containing-zero], [a-table-with-no-comparable-days], [the-total], the six move-floor installs rows, gate_line[no-days] and new_players_blocker [no-retention-table]; the T36 installs-matrix cells [case-statement], [weekcohorts-daily] and the 24 rule rows that pass at red (many are contract examples that test_completeness requires).",
  "The three seed rows of test_gate_seeds_retention (44, 1, 2) never fail under the 28 T35 mutations (no seed-dependent mutation exists; the writer recorded the seeds as a limit). A break of condition 7 (`if not discharged:` to `if False:` in verify_reasons._order) fails them together with 11 rows of test_rules, so they are not the sole guard of that rule; whether any seed-dependent defect exists was not tested.",
  "The sign line of hypotheses._read_installs (`'fits' if percent * Fraction(net.text) > 0 else 'does_not_fit'`) is in no writer mutation; the T35 rows [up-against-a-fall] and [down-against-a-rise] may be its sole guards. I did not run my own sign mutation, so those rows are not reported as removable.",
  "T36 row 32 removal proof (breaking `if len(mine) < 2:` in verify_binding._shares and checking the matrix rows still fail) was not run.",
  "Reachability of quality.py line 277 (week-grain `_cohorts`) and verify_binding.py lines 690 and 692 (the 'overall change' and 'reversal entry' missing-list messages) was not probed; they are uncovered by the 65 test files.",
  "The six unpinned case_numbers.py figures of R3-01: whether any consumer needs them was not checked.",
  "A real model or live run, and a real retention export: none exists (known item). test_independence and test_case_files were not run under coverage (they do not call diagnose); test_tamper and test_fence were run and add no coverage over these tasks.",
  "Wilson/Newcombe values are compared with the formulas in P/work/T34/ref.py only through the tests that pass; I did not recompute them independently."
 ]
}
json.dump(out, open(W.rstrip('/') + '/../tests.json', 'w'), indent=1)
print(len(out['findings']), len(out['checked_ok']), len(out['not_checked']))
