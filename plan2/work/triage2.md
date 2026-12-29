# FIX GROUPS

## F1 [minor] Delete the definitions and tests that nothing in src reads
tasks: ['T04', 'T07', 'T15', 'T20', 'T22', 'T26', 'T28']
findings: ['MIN-02', 'MIN-04', 'minimalism-b/MIN-01', 'minimalism-b/MIN-02', 'MIN-10', 'NEW2-09']

INSTRUCTIONS:
Cuts only, so no new test; the evidence for each cut is the pair 'grep shows no reader in src, only the named tests' and 'the suite passes minus the deleted rows'. Delete: periods.weekday_counts and periods.earlier_windows with test_weekday_counts_start_on_monday (3 rows) and test_earlier_windows_step_back_a_week_each_newest_first (2 rows) and their two rows of the Guards table (DateRange.shifted stays, tested through build_windows; change the sentence that says 'and earlier_windows'); hypotheses.FIT_STATES with the 'fit-states' row (the FitState Literal stays); verify_binding.KIND_RULES and its comment (Q12 option 1, if the owner ever picks it, adds it back); verify_claims._empty and its stale comment if the final tree still has no reader (check grep first); events.evidence_level, its import and assert block in test_events.py and the 4-row test, plus the matching row of the T26 mutation record (mutant 33); gates.CONDITION_TEXTS, its import, the len(...)==7 assert, and its re-quotes in T32, T34, T35. Drop the unread parameter `windows` of computed_table.label_of and its 8 keyword arguments in tests/recipes.py and tests/test_computed_table.py (label_of stays: recipes.py builds the expected facts with it and a test ties it to fact.label); the interface file CONTRACT.md line 287 is plan scaffolding, update it, the committed contract does not name label_of. Show evidence per cut: run the whole suite (the critic's cut run was 4,206 passed = 4,210 minus 4 rows), ruff clean, and for evidence_level a mutant of tables._evidence_level's rule that a pipeline test must still refuse. Accepted remainder, record it in the group's commit text: figures.read_figure (6 tests) stays because figures.py is kept as written from slice 1's plan tree; unverified: that no later slice wants periods.weekday_counts or earlier_windows. Do this group first so later groups do not re-quote dead code.

  - MIN-02 [minor] (minimalism-a) Three production names are read by nothing in src, at the cut line and in the final tree after T37, and only a test pins them: periods.weekday_counts, periods.earlier_windows and hypotheses.FIT_STATES. The contract and design never name the first two (grep of CONTRACT.md and the design finds no 'wee

  - MIN-04 [nit] (minimalism-a) label_of(location, *, windows) is not called by production code: number_fact builds the label with the private _label. Its parameter `windows` is never read (its own docstring says 'so `windows` is not read'). Only tests call it: tests/recipes.py:282 builds the expected facts of the whole recipe-bas

  - minimalism-b/MIN-01 [minor] (minimalism-b) events.evidence_level and the tests of it are dead weight. No production code calls it. tables._evidence_level (T27, tables.py:892) reimplements the same rule from ledger entries and is the one that prints. The 4-row parametrized test, the assert inside the six-events relations test and one of the w

  - minimalism-b/MIN-02 [minor] (minimalism-b) gates.CONDITION_TEXTS (a 7-string tuple, 14 lines) is read by no production code and printed nowhere; the gate line prints gate.conditions[i].text, which holds the readings. Its only reader is 'assert len(CONDITION_TEXTS) == 7', a count of a constant nobody uses. The plan quotes it in four whole-fil

  - MIN-10 [nit] (minimalism-b) Definitions with no reader in src, some kept alive only by tests: hypotheses.FIT_STATES (T15; its test compares it with the same literal tuple), verify_binding.KIND_RULES (T22; no test either), verify_claims._empty (T20; stale comment 'A class with no forms yet is filled where its rule is written'),

  - NEW2-09 [nit] (newcomer-2) `KIND_RULES` is carried from T22 to the end as data that nothing reads and no test touches, so a change to it cannot be caught. Its comment asserts a rule ("every other restricted field must be `none`") that no check enforces. The plan discloses it (T22 prose: "nothing in this task reads it"; Q12; `

## F2 [minor] Share duplicated test helpers, merge twin tests, cut tests that pin prose or an unguarded helper
tasks: ['T07', 'T12', 'T16', 'T18', 'T19', 'T26', 'T29', 'T31', 'T33', 'T35', 'T36']
findings: ['MIN-05', 'MIN-07', 'minimalism-b/MIN-05', 'minimalism-b/MIN-06', 'RG-11', 'RG-07', 'GATE-08']

INSTRUCTIONS:
Tests and test helpers only; no source file changes except the deletion of tests/schemas.py. (a) Move `case` and `two_weeks` (test_computed_table.py 57/574 and test_tables.py 64/107) and `event_gate` (test_draft.py 561 and test_gate_actions.py 152), identical by AST, into tests/recipes.py and import them; no test is removed. (b) One parametrized test over the readers replaces test_several_unreadable_cells_are_counted_and_the_first_twenty_are_kept in test_changelog, test_players, test_retention_reader, test_breakdown and test_reader_table; keep a per-reader row so each loop still stops at the cap, leave the readers' source alone (no errors.py helper). (c) One tests/test_gate_seeds.py parametrized over (set, rules file, fixture filter) x SEEDS with one order_problems; T35 changes the file T29 created, it no longer creates a twin; the T37 'What the tests guard' table is cut anyway (F19). (d) In test_the_prompt_teaches_the_age_the_definition_and_the_two_effects and test_the_prompt_tells_the_shapes_the_order_and_the_markers_that_code_checks drop the English-sentence fragments and keep the *ACT_MARKERS loop (it ties the prompt to a list code checks), the field names and the caps. (e) In test_figures.py drop the hex row of test_a_character_reference_is_written_out_however_many_digits_it_has (it exercises html.unescape, not the slice's fallback). (f) Delete tests/schemas.py and its two calls (test_draft.py:529 draft_schema, test_premise.py:71 PREMISE_SCHEMA): ten mutants of it survive both users, it encodes provider rules that cannot be checked offline, and a rejected schema is found at the first call of T38 at no token cost; add one line to the limits: 'the provider accepts both closed schemas is checked only by the first call of T38'. (g) Delete the ledger recipe `ratio` if no rules row or test names the fixture (grep tests/data/rules for fixture "ratio" first); otherwise set header.headline for it so its gate states read 'closed: relations are computed for additive headlines'; record it in the T18 limits. Evidence for each cut: per-file coverage unchanged (run coverage per test function as the minimalism critic did) or the same mutants still refused; state what stays unverified. Update the rule-row counts that test_completeness pins if a rules row goes.

  - MIN-05 [nit] (minimalism-a) Three test helpers are copied verbatim between pairs of test files (about 28 lines) instead of living in tests/recipes.py, where the other shared builders are.

  - MIN-07 [nit] (minimalism-b) The same refusal-summary code is pasted into three readers of this part (and breakdown.py from part 1): _MAX_PROBLEMS = 20, the line 'message = first if found == 1 else f\"{file}: {found} cell(s) cannot be read; first: {first}\"' and _BAD_DATE (3 copies). Each reader has a same-named test, test_seve

  - minimalism-b/MIN-05 [nit] (minimalism-b) Two tests assert that English sentences occur in the system prompt: 5 fragments in test_the_prompt_teaches_the_age_the_definition_and_the_two_effects and 7 plus *ACT_MARKERS in test_the_prompt_tells_the_shapes_the_order_and_the_markers_that_code_checks. No code reads the prompt text, and the checks 

  - minimalism-b/MIN-06 [nit] (minimalism-b) The two files are one test written twice. They differ in the docstring, the data file and fixture filter (reasons.json vs contrast.json plus fixture == case), the file set ('A' vs 'B') and one function name; order_problems, the seeds and the body are identical. CLAUDE.md asks for one parametrized te

  - RG-11 [nit] (known-gaps-b) No row is shown redundant with confidence in 8 of the 10 files; the sample says more about missed mutants than about redundancy. Per file, 10-12 sampled mutants of the module under test (120 for test_figures) against that file alone: verify_figures 12/12 killed; cohorts 10/10; draft 10/10; rank 11/1

  - RG-07 [minor] (known-gaps-b) Confirmed: no test guards tests/schemas.py (recorded at plan lines 115384-115388, 115806-115812). Ten mutants of its checks all survive the only two users (test_draft.py:529 draft_schema and test_premise.py:71 PREMISE_SCHEMA; 109 tests pass each): checker returns [], KEYWORDS gains minItems/pattern/

  - GATE-08 [nit] (loopholes-gates) The ledger recipe `ratio` removes only the relation and candidates entries and leaves the additive header. The gates therefore read 'closed at condition 3: the scope's share was not read', not the 'closed: relations are computed for additive headlines' that the contract's fixture table promises for 

## F3 [blocker] Close the gate bypasses in verify_reasons: investigate shape, condition 7 discharge, conditions 5 and 6 read in their clauses, week-grain installs clause, event names with a marker
tasks: ['T23', 'T29']
findings: ['GATE-01', 'GATE-02', 'GATE-04', 'GATE-05', 'RG-03']

INSTRUCTIONS:
Reproducers under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2: R/gates/repro_investigate_bypass.py, repro_discharge.py, repro_unread_first_clause.py, repro_weekcohorts_deadlock.py, R/recorded-gaps/t2/name_marker.py. Test first (red run before code): add rows to tests/data/rules/reasons.json, parametrized by the existing rules harness. Fail rows: (1) an `investigate` sentence in recommendations that does not read `Read the <registered source name> for <segment>: <observation>` ('Roll back iOS 3.4 for iOS players and read the release notes for iOS: ...', 'Run a holdout of iOS 3.4 for 20% of new iOS players for 4 weeks; read ...'), on retention6w (ev5 closed) and on case; (2) condition 7 not discharged by 'Ignore the acquisition calendar for iOS:', 'Do not read ...', 'The acquisition calendar for iOS was read:', 'Check iOS:', 'Pause paid acquisition for iOS and read ...', 'Resume iOS paid acquisition and read ...'; (3) a free text whose first clause says the unread checks 'all passed' or 'were checked' and holds no 'could not be checked' clause; (4) a marker after an event name ('iOS 3.4 to improve onboarding ... that crashes'). Pass rows: (5) fixture weekcohorts with the installs clause that _installs_allowed names ('the daily installs of the scope were not read' and 'the installs of the scope were not read'), typed run_check and free text; (6) an event named 'iOS 3.4 to improve onboarding' with a clean action. Then code: apply the contract's D16 shape to every sentence of action `investigate` (kind hypothesis) in any section, not only section == 'reasons' (verify_reasons.py:155), the source named must be one of the sentence's own `check` read_source sources, and only a sentence that passes the shape counts in _order; look for each gate.unread phrase only in the clause that ends 'could not be checked' and for the counts and 'the log may be incomplete' only in the statement clauses; let _statements and _holds accept the installs clause _installs_allowed returns for the scope; remove the quoted gate.name before the marker scan in _free_text. Update test_completeness's pinned row counts. Rewrite the T23/T29 'not verified' text and plan line 36: the unread investigate frame is gone, say what is still free: the observation after the colon of an investigate sentence and the first clause of a free-text action (known passes A1/C14, checked by figures, cites and word classes). Accepted remainder: none for these five. Re-expand every section that quotes verify_reasons.py, verify_gates.py or reasons.json.

  - GATE-01 [blocker] (loopholes-gates) A product action can reach the reader past a closed gate by typing the sentence as an `investigate` hypothesis. `_shape` runs only when `section == "reasons"`, and an investigate sentence in recommendations is checked by typed fields only. Such a sentence gets none of the product-action requirements

  - GATE-02 [major] (loopholes-gates) Condition 7 is discharged by typed fields alone (cause kind, segment, a registered `read_source`), so any text discharges it. That includes 'Ignore the acquisition calendar for iOS', 'Do not read ...', 'The acquisition calendar ... was read', 'Check iOS' and sentences that act on acquisition ('Pause

  - GATE-04 [major] (loopholes-gates) Condition 6 (name the unread checks as not checked) is a substring test over the whole text. The free first clause can therefore name the unread checks as passed or checked, and the sentence passes with no 'could not be checked' clause. That asserts something false: those checks were `not_checkable`

  - GATE-05 [major] (loopholes-gates) False stop: with week-grain cohorts (contract fixture `weekcohorts`, no `first_day_below_base`/`days_below_base`) the gate of ev5 is open, run_check and product_action are offered, and the acquisition rival fits. No product action can be written. Condition 5 demands an installs statement that needs 

  - RG-03 [minor] (known-gaps-b) The all-clause marker rule is stricter than the contract (confirmed, recorded), and it scans the whole sentence including the event name, which the record does not mention. A free-text action for an event whose NAME holds a marker is unwritable: 'iOS 3.4' and 'iOS 3.4 onboarding' pass; 'iOS 3.4 to i

## F4 [major] Read every binding-side trigger on the normalised text; fold ages and segment names; refuse a negated segment and a wrong enumeration noun
tasks: ['T22', 'T36']
findings: ['VER1-01', 'VER1-06', 'VER1-09', 'VER1-10', 'VERB2-05']

INSTRUCTIONS:
Reproducers under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2: R/verifier1/repro/repro_VER1_04_reversal_form_whitespace.py, repro_VER1_04b_shifted_toward_whitespace.py, repro_VER1_05_other_ages_in_other_words.py, repro_VER1_08_segment_name_scan.py, repro_VER1_12_enumeration_noun.py, R/verifier2/repro_negated_segment.py. Test first: rows in tests/data/rules/retention_words.json (and binding.json for D5): (1) the D10 reversal form 'although the rate fell in both  platforms' and 'shifted  toward' with a double space, newline, no-break space, thin space and tab are refused exactly as the single-space forms; (2) ages 'd7', 'Wk1', 'W4', full-width 'Ｄ７', Arabic-Indic 'D٧' beside one declared D1 are refused as D19 two ages; (3) segment names 'android', 'ANDROID', 'An\u200bdroid', 'An\u00addroid', 'ios', 'i\u200bOS', 'U\u200bS' refused as D5 another segment; (4) 'Everything but iOS fell 12.07%.', 'Non-iOS', 'All platforms but iOS', 'excluding iOS', 'minus iOS', 'other than iOS', 'except iOS', 'not iOS' refused for a declared segment iOS (closed negator list: non-, not, but, except, excluding, minus, without, other than, apart from), also the retention forms; (5) 'iOS is the only country that fell.' refused. Code: run _REVERSAL, _SHIFTED, _AUDIENCE, _ENUMERATION, _ACCOUNTS, _CONCENTRATED, the mix and rate words and the age patterns over the same normalised text check 4 reads (NFKC, invisible characters removed, runs of white space as one space; `squeezed` exists) with \s+ in the patterns; read ages case-insensitively with W/Wk<n> added; scan segment names on the folded text, case-insensitive for values of four or more letters or values that hold a lower-case letter, case-sensitive for short all-caps values (US, ROW would match 'us', 'row'); require the enumeration noun to equal the dimension (or its plural) of the cited own_change_pct entries. Correct the 'What is not verified' sentence that implies the words class covers the raw-text triggers. Accepted remainder, record it in the limits: number-word ages ('seventh-day', 'day-two', 'long-term'), look-alike letters in segment names, 'the United States' for US, short all-caps values in other cases. Re-expand every section that quotes verify_binding.py.

  - VER1-01 [major] (loopholes-figures) The binding-side D10 triggers search the RAW text with one literal ASCII space. A double space, line break, no-break space, thin space or tab inside `although the rate fell in both  platforms` or `shifted  toward` skips the whole D10 reversal check (reversal entry, every rate term cited, direction w

  - VER1-06 [minor] (loopholes-figures) Only ASCII `D<digits>` and `<digits>-day` are read as ages. Any other age written next to one `D1` stands: `d7`, `Wk1`, `W4`, `seventh-day`, `day-two`, `day-one`, `long-term`, `first-week`, full-width `Ｄ７`, Arabic-Indic `D٧`, Cyrillic `Д7`. The contract's 'never compares ages' and amendment 24 (a) '

  - VER1-09 [minor] (loopholes-figures) The scan is a literal, case-sensitive whole-word search of the raw text. 'android', 'ANDROID', 'ios', 'IOS', a zero-width or soft hyphen inside the name, or a look-alike letter (Greek A, Cyrillic o/і) evades it; 'the United States' is not a name for US. 'Daily active players on android fell 7.99%.' 

  - VER1-10 [minor] (loopholes-figures) The noun is any run of word characters; it is never compared with the dimension of the cited split. 'iOS is the only country that fell.' (US and ROW also fell), '... only device/metric/player/region/store/cohort/day that fell' all pass.

  - VERB2-05 [major] (loopholes-words) A sentence that names the complement of the declared segment passes as that segment: the name 'iOS' is present, its negation is not read. 'Everything but iOS fell 12.07%.', 'Non-iOS fell 12.07%.', 'All platforms but iOS fell 12.07%.', 'The total excluding iOS fell 12.07%.' all pass with the iOS own_

## F5 [major] Figure scan: `down` and `up` after a figure, dotted dates, and a D2 message that names the cause
tasks: ['T19', 'T20']
findings: ['VER1-04', 'VER1-08', 'VER1-12']

INSTRUCTIONS:
Reproducers under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2: R/verifier1/repro/repro_VER1_02_figure_down_after_the_figure.py, repro_VER1_07_dotted_dates.py, repro_VER1_09_false_rejects.py. Test first: rows in tests/data/rules/figures.json: 'Android is 2.08% down.', 'Android came out 2.08% down.', 'Android: 2.08% down.', 'Android, 2.08% down on the week.' refused for E83 (+2.08%) by D2 direction, as '2.08% below' and '2.08% lower' already are; the symmetric 'up' after a figure for a fall; 'fell 7.99% in the week that began on 23.11.2026', '30.11.2026' and '01.01.2025' (d.m.yyyy, valid day and month, four-digit year) refused as D2 period tokens when no cited window holds that date, while 'iOS 3.4.1' and '0.1.0' stay version numbers; a D2 message row: for a figure inside Markdown emphasis, a code span or a footnote marker the message names the markup (write the figure as plain text) and does not say 'quote it with its sign'. Code: add `down` and `up` to the after-the-figure pattern _AFTER (verify_figures.py) and stop deferring them to check 2 in verify_claims when they follow the figure; read the four-digit-year dotted chain as a date (figures.py:182); make the D2 message distinguish a sign problem from a markup problem and list the verb words D2 reads. Because figures.py is kept as written, move the changed names from the header's Kept list to Adapted here and keep the T19 tests that count kept rows in step. Accepted remainder, record it in 'What is not verified' and leave it to the live run to measure: Markdown around a figure is still refused (no stripping), D2's verb list stays narrower than D6's ('declined', 'decreased', 'a drop of 7.99%'), two-digit-year dotted dates read as versions. Re-expand every section that quotes figures.py, verify_figures.py or verify_claims.py.

  - VER1-04 [major] (loopholes-figures) `down` and `up` after a figure are read by neither check. verify_claims defers up/down/above/below to check 2 (`if word in _READ_BY_CHECK_2: return None`), and check 2 reads `down`/`up` only BEFORE a figure (only below/above are also read after it). So a rise written 'Android is 2.08% down.' passes,

  - VER1-08 [minor] (loopholes-figures) A dotted chain d.m.yyyy or dd.mm.yy is skipped by the figure scan as a version number and is not a period token (those are ISO). So a date outside the window written that way is neither refused as a figure nor checked as a period: 'fell 7.99% in the week that began on 01.01.2025' passes with the win

  - VER1-12 [minor] (loopholes-figures) True sentences are refused: D2's direction list (fell, dropped, lost, down, below / rose, gained, up, above) is narrower than D6's, so 'declined/decreased/shrank 7.99%', 'saw a 7.99% decline', 'a drop of 7.99%', '7.99% lower' are refused, and Markdown around a figure is read as part of the figure: `

## F6 [major] verify_claims engine: blank pairs, the holding form's slots, the event-own-words exemption, missing look-alike letters
tasks: ['T20', 'T21', 'T30']
findings: ['VERB2-02', 'VERB2-03', 'VERB2-04', 'VERB2-09']

INSTRUCTIONS:
Reproducers under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/verifier2: repro_blank_pair.py, repro_holding_slots.py, repro_event_text.py, repro_homoglyph.py. Test first: (1) rows in tests/data/rules/claims_a.json: 'd\u200bue\u200bto', 'led\u200bto' style sentences (a blank inside a word and a blank as the gap) and a Hangul-filler gap are refused; (2) a Fail row per class with a listed word in a slot of the counterfactual form: 'Holding the marginal platform mix because of the release at its two-period average, D1 retention of installs would have risen by 0.91 pp.', factor slots with 'due to', 'is behind', 'the reason', metric slots with 'after the release' and 'when', 'will'; the registered form without such words stays a Pass; (3) a Fail row with the fixture whose event description holds 'caused', 'due to', 'boost' and 'after' (the verifier2 `evtext` recipe): 'Hold back the iOS 3.4 tutorial ..., as the update caused the iOS fall' and 'the fall is due to the update' refused; (4) one parametrized test over the _LOOK_ALIKES table: for each letter, substitute its look-alike into a listed word containing that letter and assert the sentence is refused (adds rows for x U+0445 and chi U+03C7 in 'explain' and 'expected', j U+0458 in 'major', g U+0261 in 'good', q U+051B in 'quit'). Code: refuse in check 4 any sentence holding a blank character other than U+0020, line break and tab (zero-width, format, filler, braille blank, tag characters; the report prints them as \uXXXX anyway); in _registered remove only the counterfactual words of the form ('holding', 'would have risen|fallen|changed', 'at its two-period average') and scan the slots with every other class; apply the declared event's own words as an exemption to the closed_world class only and only for the declared event, as contract line 424 'Event nouns' says; add the missing letters to the tables and delete the false comment 'no listed word has a j, an x or a z'. Accepted remainder (already in the module docstring, keep it): small capitals and alphabets whose look-alikes are in no table. Re-expand every section that quotes verify_claims.py.

  - VERB2-02 [major] (loopholes-words) Two blank characters in one listed phrase, one inside a word and one as the gap between the words, evade both readings. readings() offers only 'every blank removed' and 'every blank a space'; 'd<ZWSP>ue<ZWSP>to' reads as 'dueto' and as 'd ue to', neither is 'due to'. Every multi-word causal phrase (

  - VERB2-03 [major] (loopholes-words) The registered counterfactual form 'holding <factor> at its two-period average, <metric> would have risen by <figure>' removes the WHOLE matched span, including both free slots, before every word class is scanned (D14 causal, D12 closed world, D6 time, forecast, lifecycle, confidence). The contract 

  - VERB2-04 [major] (loopholes-words) The event-own-words exemption is applied to every word class, not to event nouns, and to every cited event, not the declared one. A change-log description that writes 'caused', 'due to', 'boost' or 'after' disarms D14 (and D6 time words) for that exact form anywhere in a sentence that cites the even

  - VERB2-09 [minor] (loopholes-words) The comment says the capitals X, J and Z need no table because 'no listed word has a j, an x or a z'. That is false: explain/explains/explained/explaining/explained by, expected, exceed*, extrapolate, next week contain x; major, majority contain j. Look-alikes for x (Cyrillic U+0445, Greek chi), j (

## F7 [major] verify_claims retention words: `distinguishable` stem, its negations, range phrases on a retention series, `looks` outside the registered phrase
tasks: ['T30', 'T36']
findings: ['VERB2-06', 'GAPS-01', 'GAPS-02', 'VER1-07', 'GATE-07']

INSTRUCTIONS:
Reproducers under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2: R/verifier2/repro_distinguishable_word.py, R/recorded-gaps-verifier-rules/t06_isnt.py, t11_orig_raw.py, R/verifier1/repro/repro_VER1_06_looks_slots_only_in_the_registered_phrase.py, R/gates/repro_looks_all.py. Test first, rows in tests/data/rules/retention_words.json: (1) 'distinguishable from zero', 'distinguishable at the 95% level', 'distinguishable from the base window' refused on lag1 (provisional cell) and against an interval that holds 0 (-1.54 to +4.56); (2) with the excluding interval -3.92 to -0.24: 'isn't distinguishable', 'isn’t', 'is hardly', 'is not quite', 'is no longer', 'is never distinguishable from sampling noise' refused; with the interval -1.54 to +4.56 the true negation 'isn't distinguishable from sampling noise' accepted (it is refused today with advice that points the wrong way); (3) on retention6w a range sentence ('larger than all 4 earlier changes', 'within the range of the 4 earlier changes', 'cannot be judged: history too short' with the median clause) accepted, and one with a wrong N refused; (4) '7 of 7 looks excluded zero', '7 of 3 looks excluded zero', 'all 7 looks exceeded', 'all looks exceeded', '3 of 7 looks did not exceed' refused. Code: in _distinguishable search the stem 'distinguish' in every sentence that cites a retention interval or cell, allow it only inside the two registered phrases, otherwise apply the cell-state and sign rules; expand `n't` to ` not` in the normalised text and refuse a match with a negator (not, n't, never, hardly, barely, scarcely, no longer, neither, without) within three tokens unless the match itself starts with `not`; add `age` to the keys of _series when the sentence declares an age, and compare the median clause on the entry's own printed text, as the rest of the plan does (do not change the pp scale here: its fate is owner question Q-PP); refuse the word 'look'/'looks' outside the registered phrase 'K of M looks exceeded' with a message naming the phrase. Correct README/amendment 24(g)/Q6/Q2 wording: negations of the registered phrase are read, other synonyms ('excludes zero', 'sampling error', 'chance') still pass and are Q6's. Accepted remainder: those synonyms, recorded in Q6. Re-expand every section that quotes verify_claims.py and retention_words.json.

  - VERB2-06 [major] (loopholes-words) The D19 guards (provisional or not_yet_observable cell refuses it; 'distinguishable' must agree with the sign of the printed interval) are bound to the exact phrase '(not) distinguishable from sampling noise'. _distinguishable() returns [] when neither that phrase nor 'binomial noise only' is presen

  - GAPS-01 [major] (known-gaps-a) The plan says the negations `isn't distinguishable` and its kin are 'not read' and 'pass by design'. They ARE read, as the positive phrase, because the regex `(?:not[\s-]+)?distinguishable from sampling noise` matches the tail of `isn't / never / hardly / not quite / no longer distinguishable ...` a

  - GAPS-02 [major] (known-gaps-a) No D8 range phrase (`larger than all N earlier changes`, `within the range of the N earlier changes`, `cannot be judged: history too short`) can be written about a retention series. `_series` looks the declared series up with keys metric, win, seg only; the retention `range` entries carry `age="1"`,

  - VER1-07 [minor] (loopholes-figures) K and M are read against looks.k (3) and looks.m (7) only inside the exact phrase `K of M looks exceeded`. The same two numbers in any other wording need only exist among the cited entries (D2): '7 of 7 looks excluded zero', '7 of 3 looks excluded zero', 'all 7 looks exceeded', '3 of 7 looks that di

  - GATE-07 [minor] (loopholes-gates) Only the registered form `K of M looks exceeded` is read against the `looks` entries. Other quantifiers on the same words pass with false content: 'all 7 looks exceeded', 'all looks exceeded' and '3 of 7 looks did not exceed' are accepted with k=3 and m=7. They sit inside the 'distinguishable from s

## F8 [minor] Re-split T30 and T32 so the lifecycle words are introduced where they are tested
tasks: ['T30', 'T32']
findings: ['XT-01']

INSTRUCTIONS:
Run after F6 and F7 (they re-quote verify_claims.py). Today T32's quote of verify_claims.py is byte-identical to T30's and the 15 lifecycle words, the `lifecycle` and `churn` faults and `_lifecycle` arrive in T30 with no text and no test. Move the `retention_lifecycle` WordClass forms, the `lifecycle` and `churn` faults and `_lifecycle` out of T30's quote (T21's `_empty`-style placeholder stays until T32, or the class is registered empty) so that the T21-to-T30 diff shows no lifecycle lines and T32's quote introduces them, as the relay notes say was meant. Reword T32's red-run sentence: the 15 forms fail because no lifecycle entry exists yet and the class is introduced in this task. Keep T32's Index 'Changes' and Files entries; remove nothing else. Check by diffing the T30 and T32 quotes (the diff must be the lifecycle block, no more) and by re-running T30's and T32's tests green at their own commit. If moving breaks a T30 test, delete T32's verify_claims quote instead and say in T30's prose that the lifecycle words are registered there and tested in T32; either way T32's 'refuse the 15 retention words' sentence must name the task that writes the code.

  - XT-01 [minor] (cross-task) T32 says it makes verify_claims refuse the 15 retention words and `churn` without the late-arriving-data check, in a sentence that cites a lifecycle entry. Its quoted verify_claims.py (1,238 lines) is byte-identical to T30's quote. The behaviour was added by T30's quote, and T30's text never mention

## F9 [minor] Gate line for an onset that does not exist
tasks: ['T28', 'T35']
findings: ['SIGNAL-04', 'DEF-02']

INSTRUCTIONS:
Test first: change the T28 test rows `no-onset` and `an-onset-that-is-not-located` so that they expect different texts, and the case-report assertions for ev1 and ev4 (Android, onset `none`); they fail today because both read 'the onset is not located'. Code (gates._onset_read and gate.state): keep the contract's text 'the onset is not located' (contract 9.4 row 4, line 555) for `not_located` only, and print a distinct phrase for `none`: 'no onset was found: the series does not move in the headline's direction on any day of the pair'. Condition 4 stays closed for both; the blocker onset_not_located stays raised for `not_located` only. Update every quoted gate line and README demo line that carries the old text (T28, T35, T37 demo). The contract is silent on the text for `none`, so record this in Refinements as a default the plan took. Re-expand every section that quotes gates.py.

  - SIGNAL-04 [minor] (statistics-signal) The gate line and gate.state print 'the onset is not located' for both onset results 'none' (no day qualifies; the series did not fall) and 'not_located' (the move began on or just before the base window's first day). Contract 4.3 gives the two different meanings, and the blocker onset_not_located (

  - DEF-02 [minor] (defaults) The gate line and gate.state print 'the onset is not located' both for onset `not_located` (contract 4.3: the move began on or before the base window's first day) and for onset `none` (no day passes the rule at all). The events table prints `none` / 'no onset date' for the same series, and the block

## F10 [major] A window the table does not reach is never valued as zero; an absent cohort row is never 0 installs
tasks: ['T05', 'T06', 'T07', 'T33']
findings: ['SIGNAL-01', 'SIGNAL-03']

INSTRUCTIONS:
Reproducers under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/signal: repro_trunc.sh, repro_installs.sh. Test first, one parametrized test row each: a day-grain breakdown that ends inside the current window (case file set B cut at 2026-11-27) and one that starts inside the base window (rows from 2026-11-19): the data check `missing or duplicate rows` must be `failed`, the first missing day named, the family withheld as for any other hole, and no change printed (today -34.84% and +56.75% print with the checks passed; the true change is -7.99%); the same table with an honest data_through must still fail; a total-only retention table without the cohort row of 2026-11-29 (not yet due at D1): the Installs table reads `cannot_say` for the window and not 6438 -> 3810 (-40.82), and segment_sum's failure for an absent row says 'no row for <cohort>' and not 'the rows of <dimension> do not add to the all row'. Code: rows_complete also requires every day of W1, of W0 and of the window before the base (when a rank is asked) to lie between the table's first and last period and to have a row; decompose._values / window_value raise instead of dividing by window.days when a window day is absent; cohorts.installs returns cannot_say (or withholds the installs family) when any cohort of a window has no row at the headline age. Do not use data_through for this: it is the analyst's word about the export time, not about the rows. Record in Refinements that contract 4.1 is silent on windows the table does not reach and that the plan values a window only when the table holds all its days; add the wording to contract-facing text only in the plan (the committed contract is not edited). Re-expand every section that quotes quality.py, decompose.py or cohorts.py.

  - SIGNAL-01 [major] (statistics-signal) A day-grain breakdown that ends inside the current window, or starts inside the base window, passes every runnable data check and is valued with each absent day read as zero. 'What moved' prints a movement of -34.84% (true -7.99%) or +56.75%, with 'window shape', 'missing or duplicate rows' and 'par

  - SIGNAL-03 [minor] (statistics-signal) installs() sums sizes.get(cohort, 0), so a cohort row that the table lacks counts as 0 installs. rows_complete does not fault an absent row for a cell that is not yet due (the contract reads it as not_yet_observable), and for a table of 'all' rows only, parts_sum_to_total has no segment to check. Th

## F11 [minor] Readers: a non-segment extra column, an empty player id, segment spelling that differs from the breakdown
tasks: ['T31', 'T33', 'T34', 'T35']
findings: ['RG-01', 'RG-04', 'RG-05']

INSTRUCTIONS:
Reproducers under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/recorded-gaps: t9/guard_try.py, t1/players_attack2.py, t5/e12.py. Test first: (1) three rows in tests/test_retention_reader.py's refusal table: a percent column on every row, total rows only plus a percent column, total rows labelled blank or 'All' instead of `all`; each refused with 'column retention_pct is not one of the fixed columns and holds `all` in no row; remove it if it is a percent, a rate or a note' (guard in read_retention before _refuse_too_many_values: exactly one segment column that holds `all` in no row; two such columns keep the existing 'two or more segment columns' refusal); (2) one row in tests/test_players.py 'an-empty-player_id' (a blank id is refused: 'player_id is empty; a row names a player'; the guard prototype failed on the unpatched source with DID NOT RAISE); (3) one row for a segment value or column that equals a breakdown value or dimension case-insensitively but not exactly ('ios', header 'Platform'): a data-check failure naming both spellings; prototype it first, the critic did not (the join sits in the retention-versus-breakdown check). Then the code. Record in T34's 'not verified' that wide and percent-only files are still not read, and in T31's that the unguarded point was the empty id, not the two-first_seen branch (that branch has its own row and two mutants caught).

  - RG-01 [major] (known-gaps-b) A retention export with one extra column that is not a segment (a percent, a rate), or with total rows labelled blank/All/(total) instead of `all`, is read as a segment column. The user then sees a misleading refusal, or a run that proceeds and withholds EVERY breakdown result. Five variants verifie

  - RG-04 [minor] (known-gaps-b) The lens premise does not match the final tree: the FOURTH refusal (a player with two first_seen dates) IS guarded by its own row, test_players.py row a-player-with-two-first_seen-dates; mutants 'branch removed' and 'last first_seen wins' are both caught, and so is the duplicate-on-a-date branch. Th

  - RG-05 [minor] (known-gaps-b) Segment values or the column name in the retention file that differ from the breakdown only in case (ios/android, header 'Platform') are accepted with no data check. The report prints 'ios' rows beside 'iOS'; the installs evidence of iOS is silently not joined: the gate says 'the scope is not a segm

## F12 [minor] Word reader: tab, line break, non-breaking hyphen, content controls, wider hidden-text refusal, and the seven guards of T02
tasks: ['T02']
findings: ['RG-02', 'RG-06', 'SAFE-03', 'DER-07']

INSTRUCTIONS:
Reproducers under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2: R/recorded-gaps/t4_docx2.py, R/recorded-gaps/extra_tests/test_t02_guard.py (7 tests, pass today, kill the seven mutants), R/safety/t_docx2.py, R/derived/repro/der07_docx.sh. Test first: rows in tests/test_docx.py: w:tab reads as a space ('fell' TAB '8% week over week' must quote as 'fell 8% week over week'), w:br as a space or line break ('week.' BR 'iOS looks worst.'), w:noBreakHyphen as '-', paragraphs inside a body-level w:sdt/w:sdtContent are read, w:specVanish and w:webHidden are refused like w:vanish; plus the seven guards of test_t02_guard.py in test_docx.py and test_table.py (runs of one word joined with no space, cell paragraphs separated, cleaning is not strip(), tab and pipe delimiters as rows beside the semicolon row of the existing parametrized test, Fact frozen, a part with no body gives 'has no text'). Code: map the elements in words(); extend the hidden-text element check to w:specVanish and w:webHidden. Narrow every statement about hidden text to what is built (README, reader docstring, T02 Limits, Amendment 8, contract-facing text in the plan): 'refuses text marked hidden directly on a run or paragraph mark (w:vanish, w:specVanish, w:webHidden); text hidden through a style, white or tiny text, and text-box text inside a paragraph may be read'. Accepted remainder: the other 25 of the 31 uncaught T02 changes stay recorded as they are (base class, list vs tuple, trust order, wording of fix hints). Re-expand every section that quotes readers/docx.py or readers/table.py.

  - RG-02 [minor] (known-gaps-b) The Word reader silently drops w:tab, w:br (Shift+Enter), w:noBreakHyphen and everything inside a body-level content control (w:sdt). Real hand-typed Word briefs use all four. The user sees the text of the brief read wrong with no refusal: 'fell' TAB '8% week over week' reads 'fell8% week over week'

  - RG-06 [minor] (known-gaps-b) Confirmed as recorded (work/T02/mutations.json, final_report_notes.md:113). Most of the 31 are low or equivalent (InputError base class, list vs tuple, trust-level order, units, cap boundary, zip/encrypted wording, fix-hint wording, one backslash/angle removal since forging needs both < and >). Six 

  - SAFE-03 [minor] (safety) The Word reader's 'refuses hidden text' covers only a w:vanish run property inside document.xml. Text that is hidden by other means is read as brief text, becomes quotable and goes to the provider: white font colour (w:color FFFFFF, tiny w:sz), w:webHidden, w:specVanish, and text whose style in styl

  - DER-07 [minor] (derived-files) The Word reader refuses less hidden text than the plan and the contract say, and reads what they say it does not read. It looks only for a `w:vanish` written in document.xml, so text hidden by a paragraph or character style (styles.xml) is read as a normal fact. Text in a text box inside a paragraph

## F13 [minor] One header-value function for the Markdown block and the JSON, and the four missing no-change rates beside the headline onset
tasks: ['T07', 'T10', 'T24']
findings: ['MIN-01', 'coverage-contract/COV-02']

INSTRUCTIONS:
Test first for the second part: in the test that pins the printed rates of tables._HEADLINE_RATE, add the clause that contract 4.3 gives and contract 10 asks the table to print: 'not located 0.00% and 0.16%, onset_days above 7 in 0.01% and 6.69%' (script R/coverage/s/onset_rates_missing.py prints False for all four figures today). Then code: extend _HEADLINE_RATE with that clause. For MIN-01: add `tables.header_values(header) -> dict[str, str | None]` (the 11-key dictionary and the retention.* and players.* branches, today written twice, token for token, in tables.mapping_block and report._header_values), have mapping_block build its values from it and report.py call it, delete report._header_values and its docstring. No test goes: the Markdown test of the mapping block and the JSON test of diagnosis.json's header both read the one function (tests/test_report.py HEADER stays as the reference value). Evidence: the suite after the merge; add a key to the function and see both outputs move. R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2 (R/minimalism/dup_header.py). Re-expand every section that quotes tables.py or report.py.

  - MIN-01 [minor] (minimalism-a) The 11-key header dictionary and the two optional branches (retention.*, players.*) that build the header values are written twice, token for token. report._header_values says in its own docstring that it returns 'the values that tables.mapping_block prints, as they are'. The plan names this nowhere

  - coverage-contract/COV-02 [minor] (coverage-contract) Contract 4.3 gives four more no-change rates for the headline onset: 'not located 0.00% and 0.16%, `onset_days` above 7 in 0.01% and 6.69%'. Contract 10 says the usual-range table prints 'the no-change rates of 4.3 ... for a change beyond all 12 earlier changes'. The sandbox prints the pair 38.7% an

## F14 [minor] The 500-character cap: one statement, the one the code builds
tasks: ['T03', 'T16', 'T17']
findings: ['coverage-contract/COV-01', 'CIT-06']

INSTRUCTIONS:
The plan's recorded default stands (the owner's answer: the defaults stay): the 500 cap goes to every `coincides` sentence, as tests/test_verify_evidence.py CAPS and the sandbox pin it. Make every statement say so. Change the comment on parameters.TEXT_CHARS_F4 and the comment in verify_evidence._cap that says the frame is 'judged by the check of coincides' (no check does that); change the prompt sentences in draft.py (plan lines 27559 and 28198, 'a coincides sentence that names a lag', wrong: the lag frames are F3 and F6, F4 lists events) to '500 for a coincides sentence', with the draft tests and recorded outputs that pin that text; change the test-table text near plan line 3904 ('with the frame F4') to match the T-section; add one entry to 'Refinements of the design spec': contract 7.1 gives 500 to a `coincides` sentence with the frame F4 only; the plan gives it to every `coincides` sentence (default), with the way to restrict it if the owner wants the contract's reading (make _cap look for the 'is one of N listed events' clause; one non-F4 row at 400 and one F4 row at 500 in CAPS). No new test. Re-expand every section that quotes draft.py, parameters.py or verify_evidence.py.

  - coverage-contract/COV-01 [minor] (coverage-contract) The contract gives the 500-character cap only to a coincides sentence with the frame F4. The sandbox gives 500 to every coincides sentence, and its cap test pins that. A coincides sentence without F4 can therefore run to 500 characters where the contract allows 400. The code comment says the frame t

  - CIT-06 [minor] (citations) Contract 7.1 gives the 500-character cap to 'a `coincides` sentence with the frame F4', the frame that lists events ('is one of N listed events'). The plan's `parameters.py` comment says 'in the frame that names a lag', and the prompt sent to the model says '500 for a coincides sentence that names a

## F15 [minor] Pin that a ratio headline gets no relation or candidates entries
tasks: ['T27']
findings: ['GAPS-07']

INSTRUCTIONS:
Reproducers under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/recorded-gaps-verifier-rules: mkrate.py, rate_run.py (the mutant without `kind != "additive"` in diagnose._with_log passes the whole suite, 4,210 tests, and adds 10 candidates entries, against contract line 24). Test first: one test in tests/test_ratio_pipeline.py (or test_log_pipeline.py): daily numerator and denominator rows for the case's 14 weeks plus the case change log; assert the ledger holds no entry of the families `relation` or `candidates` and every gate.state reads 'closed: relations are computed for additive headlines'; show that the test fails on the mutant. Replace the plan's stated reason for the gap ('needs about 20 weeks of a rate') by the real one: no test joined a daily ratio series with a log.

  - GAPS-07 [minor] (known-gaps-a) The plan records that no test refuses removal of the clause, which is true, but gives a wrong reason ('needs about 20 weeks of a rate') and omits the effect. A daily ratio table of the case's own 14 weeks (n=12, beyond_all) with the case change log reaches the clause. With the clause removed the who

## F16 [major] Independence guard: refuse a tenth slice 1 name in src and tests; widen the lab-name scan; say what the guard reads
tasks: ['T00', 'T37']
findings: ['COV-01', 'DER-03', 'DER-04']

INSTRUCTIONS:
Reproducers under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2: R/coverage/repro_tenth_import.sh, R/derived/repro/der02_independence.sh, der03_check1.sh. Test first, in tests/test_independence.py: (1) one parametrized test that parses every .py file of src/ and tests/ with ast, collects every name imported from analyst_iv (from analyst_iv import X, from analyst_iv.proposers import X, import analyst_iv.x) and asserts the set lies within the nine names of design section 3; one extra row runs the same checker on a synthetic source with `from analyst_iv.ledger import Ledger` and must refuse it (this row is the one that guards the checker; without it a tenth import passes: 27 passed today); (2) the scan for the lab's name reads every text file under tests/ (data, replays) and examples, case-insensitively and with the space, hyphen and underscore variants, the needle stays spelled in two halves. Code is the test itself. Rewrite the T00 'Missed without it' column and the README sentence to the real reach: static imports and text; not dynamic imports (importlib, __import__, string-built names), and `import anthropic` is checked at run time by the load test only. T37 check 1 stays as the README-versus-code name comparison, say that it reads src only because the new test covers src and tests. The design (committed, not edited here) promises two scripts, L37 (imports) and L56/L162 (check_headers.py in the gate). The import script is delivered as this test. The origin-header script cannot be delivered: it would compare with slice 1's plan tree at d9a6907, which is not in the repository. Record this in 'Refinements of the design spec' as a place that differs (not under 'Places that no longer differ'), add one sentence to the owner box that the 19 source and 4 test headers are checked against their origin only while the plan is built, and note that the build notes' h-19 sentence about 'submodules of slice 1' is wrong (the test checked only Referee, numpy, scipy, yaml, the lab's name, assignments and proposers). Re-expand T00 and T37 sections.

  - COV-01 [major] (coverage-design) The design promises two committed scripts: one that lists every analyst_iv import of src/ and tests/ and refuses any name outside the nine (L37), and check_headers.py, run in the gate, which checks that each name an origin header lists as kept is a definition with the origin's text (L56, L162). The 

  - DER-03 [minor] (derived-files) The independence guard is weaker than the plan's wording. It reads only the *.py files of src and tests, pyproject.toml, README and examples, with case-sensitive substrings and the `ast` import forms. Hidden imports (importlib, __import__, string-built names), a lazy `import anthropic` in src (anthr

  - DER-04 [minor] (derived-files) The design promises 'a script lists every analyst_iv import of src/ and tests/ and refuses any name outside these 9'. What ships is a one-off `python -I -c` that reads `src` only, sees only `from analyst_iv... import`, and is not run by the suite or CI. A test file that imports a tenth name, or a mo

## F17 [major] Carry slice 1's later guards into the derived test files
tasks: ['T08', 'T18', 'T19', 'T20', 'T24', 'T25']
findings: ['DER-02']

INSTRUCTIONS:
Run after F5 (it also edits test_figures). Reproducer: R/derived/repro/der06_stale_test_origin.sh under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2 (widening figures.is_blank's range (0xFFA0, 0xFFA1) passes the whole slice 2 suite, 4,210 tests, and fails slice 1's 'next-to-U+FFA1' row). The derived tests come from d9a6907, but slice 1's plan on the branch that carries this plan (0f35ba6) added tests after it from its own mutation runs (commits e2646f1, 3436a01): test_figures 443 -> 479 collected, test_report +88 lines, test_verify +16, test_verify_evidence +12, test_verify_claims +7, test_counts, test_gates; the src of the 19 derived modules is identical in both commits. Test first: add the row 'next-to-U+XXXX' on is_blank to the slice 2 test_figures and watch the mutant above die. Then diff each of the five files between the two commits, carry every added or changed row whose subject is a kept or adapted definition of slice 2 (adapt names, drop experiment vocabulary), run, and count carried and not carried rows in each file's task section and in the Base paragraph (it must name the commit the tests come from and say that rows added by slice 1 after d9a6907 were reviewed and carried or listed). Update the line that says 'of the 443 rows' (plan L31744) and the T18, T19, T20, T24, T25 Limits. Do not carry rows whose subject slice 2 left out.

  - DER-02 [major] (derived-files) The derived tests come from d9a6907, but slice 1's plan on the very branch the plan is committed on (0f35ba6) added tests after d9a6907. They came from slice 1's own mutation runs (commits e2646f1 and 3436a01: 'add the 30 tests from the mutation run', 'the test of gap #32'). Five derived test files 

## F18 [minor] Origin headers: say what is left out and what is new; say how many derived tests have no header; where the plan tree and check_headers.py are
tasks: ['T02', 'T04', 'T08', 'T09', 'T10', 'T16', 'T17', 'T24']
findings: ['NEWC1-03', 'NEW2-03', 'NEW2-07', 'NEW2-08', 'DER-05', 'DER-08']

INSTRUCTIONS:
Run after the code groups, because F5 moves names between the Kept and Adapted lists. (1) Glossary row 'plan tree': the files that slice 1's plan quotes in its own blocks, at commit d9a6907 (not on main, in the history of this branch); say how to read one file (git show d9a6907:analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md and the block named in the header); name the document and block in each header. (2) For tables.py, report.py, draft.py, quotes.py, readers/table.py and inputs.py add to the header a 'Left out here:' line (a family or a count, for example 'every definition of slice 1's mapping stage') wherever the file keeps fewer than 90 percent of the original's definitions, and a line 'New here: every other definition' (as figures.py already says for the kept side); do not list 60 names. (3) Base paragraph: '19 source files and 4 test support files carry a header; about 15 further test files are rewritten from slice 1's tests and carry none; rows kept, adapted and left out are counted only where a task says so'. (4) T08 Limits, T16 and T17: check_headers.py (and the import check) are tools of the plan, not delivered with the repository, see Verification evidence; say which tool does the header check. Names a header lists are still checked by the plan's tool at build time (0 problems for 19 of 19 pairs, re-run after the edits). No new test and no new document.

  - NEWC1-03 [minor] (newcomer-1) 'Plan tree' is never defined, and the plan never says where a reader finds the text that a derived file is 'kept as written' from. The headers do say well what is kept, adapted and left out, but a reviewer cannot check 'kept' without reconstructing the source.

  - NEW2-03 [minor] (newcomer-2) For several derived files the header does not say fully what changed. The headers name what is kept and what is adapted, and the plan's header tool checks only those two groups. But the files hold many definitions that exist in no group, so a reader cannot tell new code from code that was never comp

  - NEW2-07 [nit] (newcomer-2) The Base paragraph says 19 source files and 4 test files are adapted from slice 1's plan tree and "each starts with a header". It does not say that other test files are derived too and carry no header (`test_verify_evidence.py`, `test_figures.py`, `test_verify_figures.py`, `test_verify_claims.py`, `

  - NEW2-08 [nit] (newcomer-2) T16 and T17 say `check_headers.py`, "which the plan's gate runs", refuses a kept name that is missing or differs and an adapted name that is not defined. No task creates the file, and the delivered repository will not hold it, so an executor looking for it at that point finds nothing. The fact that 

  - DER-05 [minor] (derived-files) Headers are true but incomplete, and the gate cannot tell. 19 of 19 pairs pass, yet the gate checks only the lists that a header names. Six headers have no 'Left out' list, while 12 to 60 definitions of the originals are gone and several changed ones are not declared 'Adapted'. The headers promise '

  - DER-08 [minor] (derived-files) The Base paragraph says 4 test files are adapted from slice 1's plan tree, each with a header. At least 11 further test files descend from slice 1 tests with the same test names or row ids and carry no header, and RULES.md (c) requires the task section to give 'how many rows stay, adapt and go'. The

## F19 [major] README: remove counts and mirrors that rot, add what is sent, correct three false statements
tasks: ['T37', 'T38']
findings: ['minimalism-b/MIN-04', 'DEF-04', 'RG-08', 'SAFE-01', 'SAFE-02', 'VERB2-01']

INSTRUCTIONS:
Run after F12 and F16 (their wording lands in the README). Cut, because nothing is missed without them (design 12 step 8 lists the README's contents; evidence: 'listed not existing []' and 'existing not listed []' today, and the counts are already wrong): the numbers '4,136 tests pass' and '209 rows, 74 pass, 135 fail' (the tree has 4,210 and 216/77/139; keep no number a run prints) and the sentence 'test_completeness pins these counts' (say instead that it pins the number of rule rows and forms without printing them); the section 'What the tests guard' (one entry for each of 78 test files); the section 'Decisions' (design section 2 is in git); the second table 'How the tests stand in for the model' except two sentences (no test calls a model; tests/conftest.py guards it); say 'the live run has not happened' in one place so T38 Step 5 edits one place and its grep needs one pattern. Keep How it works, Install and run, The inputs, What the report holds, What is not verified, Limits, Imported names, Named and never computed. Add next to the paragraph on the key (specwright/README.md:63-66 is the model): what is sent (brief and header lines verbatim, change-log text verbatim, segment names and per-segment figures, file base names, the closed-set schemas, and on a repair the previous answer and the problem lines; up to 400,000 characters per draft call, about 70,000 for the case), that it goes to the Anthropic API and, with the default fallback setting, possibly to the provider's fallback model, 'do not use it on files you may not send there', and add 'the repository holds no production, customer or employer data' to the synthetic-data line; the same sentence on T38's introduction. Reword the fence sentence to 'untrusted text in message content reaches a prompt only inside a fenced block; segment and metric names also appear as enum values in the output schema, where the checks, not the fence, bind them' (fence.py's docstring is slice 1's and stays; record that as accepted). Correct the sentence 'a paraphrase that uses no listed word passes': inflected and hedged forms of listed words ('culprits', 'effects of', 'owes to', 'it was due in part to') also pass, 28 of 28 tried; whether to close them is the owner's under Q6 (add the class to Q6's text with the recommendation to write the inflections out and let the multiword causal phrases take up to two filler words). Remainder accepted: the root README row stays as built.

  - minimalism-b/MIN-04 [minor] (minimalism-b) The README carries text beyond design 12 step 8's list (status, limits, imported names, named-not-computed list, root README row) that something will miss only by rotting. (a) 'What the tests guard' (114837) is an exact mirror of the tests directory, one entry for each of 78 test files, and will be 

  - DEF-04 [minor] (defaults) Two places of the shipped plan state different counts for the same things. The README that T37 writes says '4,136 tests pass' and '209 rows, 74 that must pass and 135 that must be refused'; the final tree's tests/test_completeness.py pins 216 rows (77 pass, 139 fail) and the plan's front matter and 

  - RG-08 [minor] (known-gaps-b) The README the plan ships says '4,136 tests pass' (tree: 4,210) and 'tests/data/rules holds 209 rows, 74 that must pass and 135 that must be refused ... tests/test_completeness.py pins these counts' (the test pins 77 pass, 139 fail = 216 rows; the README's 487 forms and 9 marker variants are right).

  - SAFE-01 [major] (safety) Nothing the user reads before a live run says what is sent to the provider. The README has no 'what is sent' paragraph, no 'do not use on documents you may not send there' warning, no mention that the provider's fallback model may receive the same content (slice 1's AnthropicProposer sends fallbacks

  - SAFE-02 [minor] (safety) The promise 'Untrusted text reaches a prompt only inside a block bound to its own digest' is not true of the request as a whole. Data-derived strings (breakdown segment values such as 'platform=iOS...', dimension names, the header metric) are written into the closed-set enums of request.schema (outp

  - VERB2-01 [major] (loopholes-words) The causal lists are not the inflected lemma tables that the contract and the module comment promise, and a phrase is matched only as adjacent words. Natural variants of LISTED words pass all six checks: culprits, effects of, impacts of, owes/owed to, linked with, tied with, ties to, links to, invol

## F20 [minor] T38: print model text escaped, refuse a reused run name, say which runs the reading script reads, correct the ledger size
tasks: ['T38']
findings: ['SAFE-05', 'RG-09']

INSTRUCTIONS:
Reproducer: R/t38/repro_rerun.sh under R = /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/recorded-gaps (two status-4 runs of one name overwrite NAME.stderr.txt and leave two lines in runs.txt). The manual task has no replay, so there is no red run; check by running the commands on the replay path of the final tree, as the critic did. Step 4 script: print the sentence text with repr() (or json.dumps) so that an ESC or other control character from the model does not reach the terminal. run(): refuse a name that already has NAME.stderr.txt (test ! -e) and use tee -a, so that a rerun under a new name is the only way to rerun; Step 4: say 'add the name of every rerun to the list' (the brace list is fixed); correct '69,008 characters in 353 entries' (front matter and T38) to 'about 70,000 characters in about 360 entries (about 84,000 in 417 for the six-weeks input)', all far below the 400,000 limit. Remainder accepted: no token or cost figure exists; the cap on the echoed violation list is owner question Q-LIVEFAIL / Q10's.

  - SAFE-05 [nit] (safety) The T38 Step 4 inspection script prints raw model sentence text (print(f"  {item['id']} ({item['section']}): {text}")) to the terminal, without the _controls escaping that the CLI itself applies to every stderr line. A model sentence that carries an ESC or other control character (kept by the verifi

  - RG-09 [minor] (known-gaps-b) I ran T38's commands on the replay path of the final tree: the pre-flight (env -i, empty HOME) exits 4 with 'no credentials found' and writes nothing; run() records 'NAME exit N date' via tee and PIPESTATUS; a status-4 run writes no result folder; a reused out name gives exit 2 'already holds result

## F21 [minor] Correct the premises of seven owner questions
tasks: ['T35']
findings: ['GAPS-03', 'GAPS-04', 'GAPS-05', 'GAPS-06', 'GAPS-09', 'GAPS-12', 'NEWCOMER3-04']

INSTRUCTIONS:
Run before F24 (Q1 is edited by both). Plan text only. Q1: replace its text and the README line with the arithmetic (the contract counts 169 cells - 4 repeats - 1 report text + 1 hidden = 165; the tables hold 170 text cells, 5 textual repeats of which D15 Pass 1 equals D8 Pass 1, and 2 report texts: 170 - 5 - 2 + 1 = 164), drop option 2 (there is no 165th sentence to name), close Q1 as 'count 164, correct contract line 30 and the three design statements'. Q5: its example is not a passing sentence (it is refused for D2 'no figure'); use 'Survival at D1 fell by 2.08 pp in the current week.', and add the measured fact: 13 of 15 contract words pass in a retention-only sentence, `churned` needs no late_arriving_data check there, and 'individual players' is a false statement (a cohort table holds no player identity). Q9: the time bound is the 20 MB file limit (about 22 s and 0.6 GB for 60 values and 7,900 cohort days), the '21.5 s' reason does not reproduce. Q10: an echoed cell is at most 131,072 characters, at most 21 cells (about 2.75 MB, 2.3 s); the model's own key names in the wrong-structure line are not capped (see Q-LIVEFAIL). Q11: the effect is that a column named `(total)` loses its own block and a column named `(crossed)` is merged into the crossed-cell table, not that it 'relabels'. Q12: the claim is half wrong: a `product_action` under another kind is refused by D16 and has a Fail row; only kind `acts` with a plain action (provide_data, rerun_when_complete) passes; KIND_RULES is deleted (F1). Q18: withdraw it with its mentions (T35 limits, 'What is not verified', amendment 24(j), the owner box, the summary table): the gate line prints the p_min entry's own text (Fraction of the entry, 0.0313 for 1/32, checked on a 33-week case), so the defect does not exist; keep the numbers of Q19 to Q30 unchanged (leave one row 'Q18 withdrawn') so that no anchor moves; optionally one assertion in an existing gate test that a range.p_min text 0.0313 is printed as 0.0313. Q25 and the Defaults row: '(9.1)' is the contract's section 9.1 (the cause table), not the design's; the removed text ' (9.1)' is six characters. Recompute the counts in the owner box (30 -> 29 live questions plus the new questions of this triage).

  - GAPS-03 [major] (known-gaps-a) The recorded narrow reading leaves the D19 word refusals inert in the commonest sentence type: 13 of the 15 contract-listed words pass in a retention-only sentence, `churned` needs no late_arriving_data check there, and the plan's own Q5 example is not a passing sentence (it is refused for D2 'no fi

  - GAPS-04 [minor] (known-gaps-a) The recorded defect does not exist: the gate line does not print 0.0312 for p_min = 1/32. `gates.py` builds `view.p_min` as `Fraction(<text of the range.p_min ledger entry>)` (line 606), so `float(...):.4f` re-prints the entry's own four-decimal text and cannot differ from it; verify_gates `_shown` 

  - GAPS-05 [minor] (known-gaps-a) The plan says the contract's 165th example 'was not identified' and that it is 'the one that its tables do not print as a cell', and Q1 option 2 asks the owner to name it. There is nothing to name: the hidden D8-on-`within` Pass is already inside the 164. The 165 is arithmetic: the contract counts 1

  - GAPS-06 [minor] (known-gaps-a) Q12 states that a run accepts a `product_action` under another kind. It does not: D16 refuses it ('free-text action is kind acts'), and a Fail row already guards that direction. Only the opposite mismatch (kind `acts` with a plain action such as `provide_data` or `rerun_when_complete`) is accepted, 

  - GAPS-09 [minor] (known-gaps-a) Q11 says a column named `(crossed)` or `(total)` 'relabels a block'. It does more, silently: a column `(total)` loses its own split block altogether (a 'no segments: numerator effect (x100 = pp): n/a; denominator effect ...' line appears in its place) and a column `(crossed)` has its split rows merg

  - GAPS-12 [nit] (known-gaps-a) Q9's reason for the single 60-value cap ('60 values in 20 columns still took 21.5 s') does not reproduce, and the cap is not what bounds the time: a 19.5 MB retention table with 60 values over 7,900 cohort days is accepted and takes 21.9 s and 621 MB; the real bound is the 20,000,000-byte file limit

  - NEWCOMER3-04 [minor] (newcomer-3) Q25 says '`(9.1)` is the design's section of the cause table' and describes the option as 'No committed text cites a design section'. T38 Step 6 correctly says it is a section number of the contract. In the contract, `### 9.1 Cause table` is the section. In the design, section 9 is 'Components', so 

## F22 [minor] Citations and refinement entries that point at the wrong place
tasks: ['T03', 'T07', 'T11', 'T12', 'T15', 'T23', 'T25', 'T28', 'T33', 'T34']
findings: ['CIT-03', 'CIT-04', 'CIT-05', 'CIT-10', 'CIT-11', 'NEWC1-09', 'NEW2-01']

INSTRUCTIONS:
Plan text only. CIT-03 (Refinements, 'The parameters family'): committed contract 5 says 'Every parameter is printed in the `parameters` entries'; reword: 'The plan prints 20 entries; three names of its table (retention.lag_days, retention.ages and the interval levels) are read by the header or printed by the retention entries, so they are not parameters entries', and quote the contract 5 sentence as the committed text; amend the code comment at plan L4370 and Amendment 20. CIT-04 (T15): cite 'contract 9.1 and 9.2 (states and product tests), 8.4 (the twelve instrumentation words) and 8.6 (the eight pause words)'. CIT-05 (T28 L67369): 'contract 10 asks for the notice beside each free-text `product_action`; the working contract wrote it for every sentence of kind `acts` (Amendment 14)'. CIT-10: (a) T33/T34 cite contract 1 and 8.2 for the figures 37.50%, 35.41%, -2.08 pp, [-3.92, -0.24], iOS installs -49.40%, and design 11 only for the literals; (b) T23 'not read here (the plan moves rule D17 out of design 8's verify_gates, see Refinements)'; (c) T03 drops 'design 4'. CIT-11 (Amendment 2): 'Eight modules are slice 2's own (design 3); seven of them are derived from slice 1's plan tree and quoted whole with an origin header, and readers/docx.py is new'. NEWC1-09: add Amendments or 'Defaults taken' rows, each with 'Committed / The plan / Built by', for the departures that only a Limits paragraph states: T12 `cuts` (also in Q22) and the reversal flag and blocker on the crossed cells of a ratio, T11 `rows_complete` finding two things contract 6 does not list, T11 reversal rule (see owner question Q-REV), T07 section references dropped from the printed clearing input, T14's zero-denominator withhold (see Q-ZERO). NEW2-01 (T25 Limit): drop 'as the contract's section 9.3 prescribes' (9.3 is Actions); say the plan lists D1 to D19 as verified from the first version of the report and that Q17 asks whether it should.

  - CIT-03 [minor] (citations) The entry says 'The contract does not say which rows of section 5 become entries, in which order, or how many'. Committed contract 5 does say it: 'Every parameter is printed in the `parameters` entries', and its table has 16 rows, including `retention.lag_days`, `retention.ages` and the interval lev

  - CIT-04 [minor] (citations) The text says the eight pause words of a campaign are 'typed again in the words and the order of contract 9.1, 9.2 and 8.4'. The eight words (pause, paused, stop, stopped, halt, halted, suspend, suspended) stand only in committed contract 8.6, in the D16 'campaigns' row. 8.4 holds the instrumentatio

  - CIT-05 [minor] (citations) The plan says 'contract 10 says a kept sentence of kind `acts`, which every recommendation is'. Committed contract 10 says only 'beside each free-text `product_action` its notice'. The 'kind acts' wording is the uncommitted working contract's (CONTRACT.md, the text before amendment 14). Amendment 14

  - CIT-10 [nit] (citations) Three citations name a design section that does not hold the cited content. (a) T33 and T34 give 'design 11:' before the figures D1 retention 37.50% to 35.41%, -2.08 pp, interval [-3.92, -0.24] and iOS installs -49.40%. Design 11 states none of them; 37.50 and 3.92 occur nowhere in the design, and -

  - CIT-11 [nit] (citations) Amendment 2 says '8 modules are slice 2's own, derived from slice 1's plan tree and quoted whole with an origin header'. Design 3 says 'Seven of the eight derive from files of slice 1's plan tree'. In the plan, `readers/docx.py` (one of design 3's eight) has no origin header, and the origin headers 

  - NEWC1-09 [minor] (newcomer-1) Departures from the committed contract that are stated only in a task's Limits do not appear in the amendments list, which is where the plan says build-versus-contract differences go. An owner who reads only the Amendments will miss them.

  - NEW2-01 [minor] (newcomer-2) The T25 Limit says `diagnosis.json` still lists D1 to D19 as verified at the cut line "as the contract's section 9.3 prescribes". In the contract the plan links (revision 8), section 9.3 is "Actions", and neither the design nor the contract says anywhere that `diagnosis.json` must list every rule as

## F23 [major] Plan text: index versus Depends-on, cut-line limits, glossary, how to read, base branch, small defects
tasks: ['T00', 'T02', 'T05', 'T07', 'T09', 'T10', 'T12', 'T24', 'T25', 'T28', 'T30', 'T31', 'T36']
findings: ['NEWC1-02', 'NEWCOMER3-05', 'CIT-07', 'NEWC1-04', 'NEWC1-05', 'NEWC1-06', 'NEWC1-07', 'NEWCOMER3-08', 'NEWC1-08', 'NEWC1-11', 'NEWC1-13', 'NEW2-04', 'NEW2-05', 'NEW2-10', 'NEWCOMER3-07', 'DER-01', 'CIT-09']

INSTRUCTIONS:
Plan text only; replay recomputes the recorded outputs. (1) Make the Index 'Depends on' column and each task's own **Depends on.** line the same set (T05 adds T00; T07 adds T02; T09, T10, T12 as their prose says; T25 and the others where the index lists tasks the prose lacks; T28 add T26 (readers/changelog.py) to the section; T30 add T19 (it imports _without_quotations); T31 add T01 to the Index), and have the assembly lint compare them. (2) DER-01, Base paragraph: the plan must be committed on a branch that already contains 07c17df (branch from origin/main). The recovery 'git merge 07c17df' stops with an add/add conflict in analyst-iv/docs/design/2026-11-27-analyst-iv-slice1-design.md and puts the 44,551-line slice 1 plan back into the tree; give the steps that were tried (git merge 07c17df, git checkout --theirs on that file, commit, remove analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md) and say that the T37 README patch applies only after the merge. (3) 'How to review': 'about half of the quoted lines (53,993 of 108,111) are superseded whole-file re-quotes; the last block of a path is the one that counts; a task that modifies an old file says in prose what changed'. (4) Step 5 of T00 to T17: add 'tried on the earlier base; not repeated on this code' unless the Verification table says 'again on this tree' (generate it from the table). (5) T10 Why: replace 'the first command that works' by the test that runs the same command through `main`; the typed demo is T37's. (6) Glossary: 'Mapping' (the header block, the JSON key, the model stage `mapping` = slice 1's stage name for the premise step and the replay key); 'retention words' (D19/D10 words) versus the lifecycle list of T32; 'writers' (the planner agents that built a task); 'Layer' (a build batch: a task depends only on lower layers); a row 'Reference papers' with a locator for each (Bhagwan et al., NSDI 2014, Tables 2-4; Das Gupta, Census Bureau P23-186, Examples 5.1 and 2.1-2.3) and which values match a printed figure (Das Gupta outputs reproduced by recomputation in the review, Wilson and Newcombe literals checked against scipy), and qualify the front-box phrase 'held to outside figures' accordingly. (7) NEW2-04: T24 headline: '73 of 77 changes were refused by a test of this task; the 4 changes of window_before are refused by the row no_window_before_the_base that T25 adds', and name the riders (escaping of bare URLs, www., e-mails and $ math, the symlink-safe _write_part, the guard) in the Index title or Why. (8) NEW2-05, T25 Limits: '--retention and --changelog are named in two messages at this step and are not yet flags'. (9) NEWCOMER3-07: T36 Step 5 or 'For the executor': the two '$ ' commands in Step 5 are typed, they are the evidence of the deletion. (10) CIT-09: under Verification evidence: 'the build notes and the planning record are kept outside the repository and are not part of this plan; the figures taken from them cannot be re-checked from it'. (11) NEWC1-13: delete the repeated clause in T07 Limits (section references of the blockers table), the double comma in T02, and say once in 'For the executor' how quoted tracebacks are shortened. Accepted remainder: tool-generated 'changed lines +N -M' footers under re-quotes are not built.

  - NEWC1-02 [minor] (newcomer-1) The index says it 'lists what the task needs', but several rows are shorter than, or differ from, the task's own paragraph. An executor who reads the index could build in an order the task's prose forbids. The two lists are not generated from each other.

  - NEWCOMER3-05 [minor] (newcomer-3) For three tasks the Index and the task section disagree on what the task needs. T28: the Index adds T26. T30: the Index lists T19 and the section does not, although T30 imports `_without_quotations` from `verify_figures` and lists `verify_figures.py` under Modify. T31: the section adds T01, the Inde

  - CIT-07 [minor] (citations) The index and final.json give T28 the dependencies T15, T26, T27 and T30 the dependencies T19, T21, T22, T28, T29. The sections' own lines never name T26 (T28) or T19 (T30). T28's line is just 'T15, T27', and the section's tests import `analyst_iv_diagnose.readers.changelog` (T26). final_report_note

  - NEWC1-04 [minor] (newcomer-1) About half of all quoted code is superseded whole-file re-quotes, and the plan gives no marker of what a modifying task changed. The design (re-quote) is stated; its size and the review cost are not. A reviewer of T12 gets five files (about 2,090 lines) with the changed lines described in prose only

  - NEWC1-05 [minor] (newcomer-1) Each early task's Step 5 states its mutation count as made to 'the code of this task', with no qualifier. The table shows that the changes of T00-T17 were tried on an 'earlier, larger base' before the code was moved onto main, and 'only some again on this tree'. A reader of T12's section meets an un

  - NEWC1-06 [minor] (newcomer-1) T10 calls its end state 'the first command that works' for `analyst-iv-diagnose diagnose --no-model --header header.md --breakdown breakdown.csv --out out/`, but no step of T10 or T12 types that command. Step 4 runs only pytest and ruff, and the files of the case are created inside tests. A newcomer

  - NEWC1-07 [minor] (newcomer-1) 'Mapping' names three different things and is not in the glossary's list of words with two meanings. It is used before it is explained.

  - NEWCOMER3-08 [nit] (newcomer-3) The glossary, the architecture table and the pipeline call the first model step the premise. The replay files, the README and Amendment 3 call the same step `mapping`, and the glossary has no entry that links the two. Also `tests/data/forms/retention_refused.json` (T32) holds the 15 words that are r

  - NEWC1-08 [minor] (newcomer-1) The opening says reference values were 'held to outside figures', but the task text supports this unevenly, and the outside sources cannot be found from the plan. 'Adtributor' and 'Das Gupta' are used before they are cited.

  - NEWC1-11 [nit] (newcomer-1) The glossary says a layer is a 'depth of dependency', but the layers are build batches: the clause after it is true, the first phrase is not.

  - NEWC1-13 [nit] (newcomer-1) Small text defects: one clause is repeated word for word in T07 Limits, T02 has a double comma ('for the other four,, which is'), and the handling of quoted tracebacks differs from task to task.

  - NEW2-04 [minor] (newcomer-2) The T24 evidence sentence "Every one [of 77 changes] was refused by at least one test" is contradicted by the last paragraph of the same step. Four changes to `window_before` are "refused by the row `no_window_before_the_base` of `tests/test_cli.py`, which T25 quotes ... and by no test of this task"

  - NEW2-05 [minor] (newcomer-2) At the cut line a header with `headline: retention` is a dead end. The input check prints "headline: retention needs --retention FILE", and the no-breakdown error says "or set headline: retention in the header and pass --retention FILE". But `_ROLE_FLAGS` at T25 holds only header, breakdown and brie

  - NEW2-10 [nit] (newcomer-2) Step 5 of the tasks says "The writers made N hand-made changes" (38 times). The Glossary defines "Planner" (the agents that wrote the plan) but not "writers", and the front matter calls them "authors". A newcomer cannot tell whether the writers are the planner agents, the executor or a separate run.

  - NEWCOMER3-07 [nit] (newcomer-3) 'For the executor' says 'Step 5 is evidence ... and not an action'. T36's Step 5, headed '(a record, not a step)', holds two text blocks that begin with '$ ' (`$ ! grep -rn case_numbers ...` and the `for f in ... grep -lF` loop). By the plan's own marker rule a '$ ' block is a command that the repla

  - DER-01 [major] (derived-files) The plan's recovery for a missing base does not work on the branch the plan will be committed on. HEAD of main-88v6ax does not contain 07c17df; the plan's `git merge 07c17df` stops with an add/add conflict in analyst-iv/docs/design/2026-11-27-analyst-iv-slice1-design.md that the plan never mentions.

  - CIT-09 [minor] (citations) The plan rests facts on two documents that the repository will not contain and does not locate: 'the notes of the build' and 'the planning record'. The notes are the source of the review counts (105 findings, 67 confirmed, T07 and T08 'earlier review'), of 'The notes record no later fix', and of the

## F24 [minor] Recompute every total and tally last
tasks: ['T02', 'T09', 'T18', 'T19', 'T20', 'T21', 'T22', 'T23', 'T27', 'T29', 'T30', 'T32', 'T34', 'T35', 'T36', 'T37']
findings: ['NEWC1-01', 'NEW2-02', 'NEW2-06', 'CIT-01', 'CIT-02', 'XT-02', 'NEWCOMER3-01', 'NEWCOMER3-02']

INSTRUCTIONS:
Run last: every earlier group changes row and test counts. The per-task running tallies of the contract's example sentences do not add up (increments give 75 at T27, 82 at T29, 93 at T30, 98 at T32, 105 at T34, 126 at T35; the sections say 76, 83, 94 and 95, 99, 106, 127; T36 says 132 + 32 = 164 while T35 ends at 127; the cut line says 65 and the plan's rows give 64). Drop the running tallies from Step 4 and Limits of T20 to T36 and count once: add a flag or id to the rows of tests/data/rules that come from a contract example, count them with one script, state the total once in T36 and in the README as 'the 164 example sentences that the plan finds in the contract (it states 165, see Q1)'. If tallies stay anywhere, correct T30 to 94 (and delete 'the count of 95 ... assumes T29 adds 8 rows' from 'What is not verified'), T36 to the true split, the cut line to 64 in the front matter (lines 17, 29), Verification evidence and Refinements, and make the Refinements sentence add up (66 minus the two named moves). NEWCOMER3-02: T30 Step 4: 'three rows of the battery (T1, T3, X1), which brings it to 6 of 9, and four rows of the clauses of an action (C2, C3, C5, C6, rows of frames.json that are not contract rows)'. CIT-01/NEW2-06: front matter L17 and L29 write 'the 164 example sentences that the plan finds in the contract (it states 165, Q1)'; Q1's list of edits names the four committed statements (contract 1; design 11, 12 step 4, 15). NEWC1-01: regenerate the Index 'Tests' column (and the 'more for N tasks, fewer for M' sentence and grand total) from each task's Step 1 sentence and Step 4 pass count after the last fix (today T02 says 45 against 72 collected and '71' in Step 5; T09 says 58 against 75); make T02's three numbers agree. Also recompute 4,210 tests, 216/77/139 rule rows, line counts and file counts wherever the front matter and the closing parts print them.

  - NEWC1-01 [minor] (newcomer-1) The index 'Tests' count is wrong for two tasks in this range, and T02 carries three different numbers in the plan. The grand total and the 'tasks more / fewer' sentence rest on these figures.

  - NEW2-02 [minor] (newcomer-2) The plan's own cumulative tallies of example sentences at the cut line sum to 64, not 65. The sections say: T18 four, T19 to 18, T20 to 39, T21 to 46, T22 adds ten, T23 adds eight, and T25 states that it adds none. The front matter, the Verification evidence and the Refinements say 65. The Refinemen

  - NEW2-06 [minor] (newcomer-2) The front matter calls 164 "the contract's" count of example sentences ("the contract's 164 example sentences", "65 of the contract's 164"). Every task section from T13 to T25 says "the contract's 165", and Q1 says the contract states 165 and the plan finds 164. The owner box does not point to Q1 at

  - CIT-01 [minor] (citations) The plan quotes the committed count wrongly and gives Q1 an incomplete edit list. L29 says 'the contract's 164 example sentences', but the committed contract says 165 (contract 1) and the design says 165 in three places. Only Amendment 9 and Q1 disclose the difference. Q1 says 'the contract's two st

  - CIT-02 [minor] (citations) The running totals of 'the contract's example sentences that the rule files hold' do not reconcile with the plan's own final figure. T30 gives 94 (L79384) and 95 (L79412) in the same section. T35 ends at 127 of 165, T36 adds 32, and T36 and the Verification evidence state 164, written as 132 of the 

  - XT-02 [minor] (cross-task) The running tally of example sentences held by the rule files does not add up. Adding the increments the sections state (T18 4, T19 +14, T20 +21, T21 +7, T22 +10, T23 +8, T24-T26 +0, T27 +11, T29 +7, T30 +11, T32 +5, T34 +7, T35 +21) gives 75 at T27, 82 at T29, 93 at T30, 98 at T32, 105 at T34 and 1

  - NEWCOMER3-01 [minor] (newcomer-3) The running totals of the contract's example sentences contradict themselves in two places. Inside T30, Step 4 says the count reaches 94 of 165, and its own Limits say 95 of 165. In T36 Step 4 the 164 is split as 'the 132 of the earlier tasks and the 32 of this one', but T35 ends at 127 of 165. The 

  - NEWCOMER3-02 [minor] (newcomer-3) T30 Step 4 says the rules file adds 'seven rows of the battery (T1, T3 and X1, and the rows C2, C3, C5 and C6 of the clauses of an action)'. Contract 8.7 has exactly 9 battery rows: T1, T3, X1, F1w, S7, O3, FT2, C14 and A1. C2, C3, C5 and C6 are not among them. T30's own Why says 'three rows of the 


# DEFERRED

{
 "finding_id": "COV-02",
 "why": "Mix shift with no rate change and a cohort-quality drop as a case apart are not planted cases; the Das Gupta formula test would still catch a broken mix effect, so nothing breaks or is missed without a twelfth generator (CLAUDE.md). The design's 'twelve generators' is reduced to the cases listed.",
 "record_as": "the plan limits section (T35 limits) and 'Refinements of the design spec': the twelve generators of design 11 are reduced to the listed cases; no test asserts that a retention drop offers only predicts none and break_location_by_age beyond the cause-table test"
}

{
 "finding_id": "MIN-06",
 "why": "base_window_unusual=False on the early return of gates._range (no W1 position) survives all nine covering test files; it changes only the JSON range block on a path where nothing reads the field, so the mutant is probably equivalent and a row would guard an output no consumer reads.",
 "record_as": "the T08 Step 5 list of changes no test refused (equivalent mutant, with the reason); limits section"
}

{
 "finding_id": "VER1-05",
 "why": "A rise reported as a fall passes in 57 of 69 phrasings (verbs shrank, slid, dipped, sank, nouns 'a 2.08% decline', adjectives 'worse', 'off by'); a fall written as a rise is refused 33 of 33. The hole is one-sided and wider than the verbs recorded; closing it extends the direction lists of contract 8.4, which the each-form test copies from the committed contract, so it is the owner's list decision.",
 "record_as": "owner question Q6 (amend its text with the one-sided finding, the 12 forms and the cheapest closed fix: refuse the DOWN_WORDS lemmas and the noun and adjective forms beside an unsigned figure cited against a positive change); the limits section until decided"
}

{
 "finding_id": "VER1-11",
 "why": "No check reads comparison-basis or time words attached to a true figure ('year over year', 'in Q4', 'yesterday', 'all-time low'): window.basis can be cited but nothing compares it. A closed class would extend contract 8.4, so it is a list decision, not a code defect.",
 "record_as": "owner question Q6 (add the class 'basis and calendar words' with the option of a small closed class needing a cited window.basis entry); the limits section until decided"
}

{
 "finding_id": "VER1-13",
 "why": "Q4 describes the D19 words `install` and `cohort` only through the within-iOS example; the finding shows the larger consequence: a retention sentence may rename the metric wholesale (paying players, stickiness, purchases) while citing the installs definition. Whether to build the words is Q4's decision, whose recommendation is 'build them after the live run'.",
 "record_as": "owner question Q4 (extend its text with this example and the cheapest closed rule: a sentence that declares a retention metric holds `install` once)"
}

{
 "finding_id": "VERB2-08",
 "why": "The time-word rule (after, following, since, afterwards, subsequently allowed whenever any ISO date is in the sentence) is built as the committed contract line 435 words it; the weakness (the date need not govern the word, 'since' as 'because' with a date as licence) and the list gap 'afterward' are the contract's, which this stage does not edit.",
 "record_as": "deferred item for the design's owner: contract line 435 (D6 time words): allow the words only directly before a held ISO date, read 'since' as a conjunction as refused, add 'afterward'; recorded in the plan's limits section (T20/T21) with the passing forms"
}

{
 "finding_id": "VERB2-10",
 "why": "The words that say which cohort grain, period and population a retention figure covers (monthly cohorts, Q4, players, users) are not read, and D2 checks only that each ISO date is in some cited entry; this is the same family as Q4's unbuilt words.",
 "record_as": "owner question Q4 (extend its text with the grain and population words, the measured passes 14 of 19 and 19 of 21, and the cheapest rule: when 'retention' is written, the metric name 'D<n> retention of installs' verbatim)"
}

{
 "finding_id": "VERB2-11",
 "why": "Harmless or negated uses of listed words are refused ('no cause is claimed', 'counted once per player per day', 'it matches the export'); most follow the contract, the rate is unmeasured, and the 18 of 18 is a first measurement on a biased corpus. No code change is needed; the cost is a repair round.",
 "record_as": "the limits section and the README line that says the false-reject rate is unmeasured: add the first count (18 of 18 hand-picked harmless sentences refused) and say the live run measures the rate"
}

{
 "finding_id": "GAPS-08",
 "why": "The D8 'premise cause_event' part of T29's entry was not built because nothing in contract 8.5, 8.6 or 9.4 needs it; no wrong result (the premise sentence of D18 Pass 1 is accepted at every range state and the variants with the event named outside the quote or with fit and cause words are refused). It is recorded only in scratch notes.",
 "record_as": "T29 'What is not verified' list: a premise sentence is not range-gated; D8 names no premise sentence"
}

{
 "finding_id": "GAPS-10",
 "why": "The D10 dimension must be written as the column name ('By countries,' and 'By device type,' for device_type are refused, with a message that names the word to write); one repair round recovers it and every other rule behaves the same for another column. Recording is enough.",
 "record_as": "T36 limits: the dimension word is matched as the column name, plural s allowed; 'By countries,' and 'By device type,' are refused with the word to write"
}

{
 "finding_id": "GAPS-11",
 "why": "Q6 calls the escapes 'the same claim in other words'; several contradict a figure the sentence prints and cites ('excludes zero' beside an interval holding 0, 'includes zero' beside -3.92 to -0.24, 'so nothing changed in what players do' beside a cited rate effect, 'just a mix effect'). Whether to close them is the list decision of Q6.",
 "record_as": "owner question Q6 (amend its text: these classes contradict a printed figure; cheapest guard: when a sentence cites the newcombe entries, refuse `zero`, `sampling error` and `chance` unless in the registered phrase)"
}

{
 "finding_id": "RG-10",
 "why": "The gate runs ruff check only; two files would be reformatted by ruff format (tests/test_parameters.py, tests/test_reasons_step5.py); the repository's other projects drift more and a format gate would fail four of them. No format gate is added; the plan's note 'three earlier files were unformatted' is stale.",
 "record_as": "the limits section (T32 note): ruff format --check reports 2 files, no format gate by repository convention"
}

{
 "finding_id": "NEWCOMER3-06",
 "why": "T38 Step 6 deletes design, contract and plan 'only when the README records the live run', which a bad result also satisfies, while the follow-up tasks need the contract's example rows; Q23 weighs only 'merge' against 'live run recorded'. Which order the owner wants is the owner's.",
 "record_as": "owner question Q23 (add a third option: delete after an acceptable recorded result, with the follow-up tasks done first); T38 says which order applies"
}

{
 "finding_id": "SIGNAL-05",
 "why": "Contract 4.3 line 256 says the chance count runs 'over the days on which 4.3 can place an onset, the 14 days of the pair'; the first day can never be reported (an onset there is not_located), so strictly 13 days qualify (11 of 13 on the case, not 11 of 14). A descriptive count under a uniform-onset assumption: the wording is the contract's.",
 "record_as": "deferred item for the design's owner: contract line 256 (and design 15 where it quotes the count): write 'the 14 days of the pair of windows' and drop 'on which 4.3 can place an onset'; the printed '11 of 14' stays"
}

{
 "finding_id": "SIGNAL-06",
 "why": "Contract 4.2 rationale (line 168) reads as if both rate clauses belong to independent levels; 29.0, 12.2, 9.1, 5.7 are the rates for exchangeable changes with a centre from the earlier n alone (reproduced: 29.05, 12.3, 9.1, 5.6), while independent levels give 26.2, 11.4, 8.6, 5.5. The claim the paragraph supports is unchanged.",
 "record_as": "deferred item for the design's owner: contract line 168: name the world of the second clause ('for exchangeable changes with a centre from the earlier n alone: 29.0, ...; independent levels give 26.2, 11.4, 8.6, 5.5'); no plan change"
}


# REJECTED

{
 "finding_id": "MIN-03",
 "why": "Disagrees with an owner decision: decisions.txt A1 says case_numbers.py moves to tests/ in step 1, is reformatted, and is deleted in step 7; design section 11's row says the same. The critic's observation that T36 argues rather than compares is true but is for the design's owner, not a plan fix."
}

{
 "finding_id": "MIN-08",
 "why": "The Index form is the owner's: decisions.txt B copies slice 1's plan sections, including the Index with Layer and Risk, and the plan lint checks them; the stale Tests column is corrected in group F24 (NEWC1-01), not dropped."
}

{
 "finding_id": "MIN-09",
 "why": "Disagrees with decisions.txt B4, which binds the root README patch in THREE places (a table row, the 'Start with' sentence, the bullet on how the projects are organised); T37's shell check 3 pins exactly those three."
}

{
 "finding_id": "NEWC1-10",
 "why": "Cosmetic (long table cells, long Step 5 paragraphs). The plan is scaffolding that is deleted after the live run; no information is missing and nothing built changes."
}

{
 "finding_id": "NEWC1-12",
 "why": "The five dataclasses are used by the final code and the delivered tree is identical wherever they are declared; moving them to T11 would re-quote decompose.py for no change in what is delivered. T06 already says why they are declared at once."
}

{
 "finding_id": "NEWCOMER3-03",
 "why": "The glossary already links the seven conditions to contract 9.4, which the plan's readers have while the plan stands (design, contract and plan are deleted together, Q23); a prose copy would duplicate a committed text and drift. The constant that held the titles in code (gates.CONDITION_TEXTS) goes in F1."
}

{
 "finding_id": "CIT-08",
 "why": "Duplicate of NEWCOMER3-02 (T30's 'seven rows of the battery'), settled in group F24 with the other tallies."
}

{
 "finding_id": "XT-03",
 "why": "Duplicate of NEWC1-13 (the clause repeated in T07 Limits), settled in group F23."
}

{
 "finding_id": "STAT1-02",
 "why": "Duplicate of SIGNAL-06 and its 'not reproduced' claim is wrong: the contract's 29.0, 12.2, 9.1, 5.7 are reproduced for exchangeable changes with a centre from the earlier n alone (29.05, 12.3, 9.1, 5.6); only the wording of the contract's paragraph is faulty, which is deferred under SIGNAL-06."
}

{
 "finding_id": "DER-09",
 "why": "Comments in code kept as written (control, readout, image, arms, V1..V7) are harmless; editing them would move six definitions from 'kept as written' to 'adapted' and defeat the comparison with the original that the headers exist for, with no change in behaviour."
}

{
 "finding_id": "XT-04",
 "why": "A side effect of a critic's own run on scratch files (P/work/T23/mutations.partial.json, a copy of verify_gates.py in P/work/T23/copy), not a defect of the plan or its tested code: the plan's evidence is work/T23/mutations.json (unchanged since 2026-12-28 04:21) and the blocks equal to sandbox2; the stray partial file can be deleted by the harness owner and is read by nothing."
}


# OWNER QUESTIONS

{
 "id": "Q-ADV",
 "question": "Should product advice written as an ordinary sentence outside the free-text action (revert, roll back, recommend, should, undo, hold off) be refused, so that every product action goes through the seven-condition gate?",
 "why_it_matters": "Today 'Daily active players fell 7.99%; revert the last app change.' and 'switch off the welcome screens for new iOS players' pass in what_moved, in a recommendation with action monitor or provide_data, and in a split_by investigation. None of the range gate, the declared-event gate, the seven conditions, the markers or the printed 'free text, read it' notice applies, because they key on the typed action field. In a test, 39 of 66 advice sentences worded as an observation passed. Design row 12 kept the gate; this is the way around it.",
 "options": [
  {
   "label": "1. Accept as a known pass",
   "consequence": "Nothing built; the class is written into contract 8.8, the README and the limits. A reader must treat every sentence as possible advice. The gate protects less than design 15 already says, and more of it is open."
  },
  {
   "label": "2. Add a small closed advice class (recommend, suggest, advise, should, must, consider, revert, roll back, rollback, undo, pull, restore, stop, pause, disable, switch off, ship, hold off) refused in every kind except acts",
   "consequence": "A data edit to contract 8.4 (the owner's) plus a parametrized row set and the each-form test; every product action then has to be a typed run_check or a free-text action. Cost: false rejects of descriptive uses ('the app stopped'), unmeasured until the live run; the residual (paraphrases outside the list) goes into 8.8."
  },
  {
   "label": "3. Tie each non-acts action (provide_data, monitor, rerun_when_complete, split_by) to a registered sentence frame",
   "consequence": "Closes the class by shape, not words, like the investigate frame fixed in F3; larger: a frame per action, new rows, more repairs for the model."
  }
 ],
 "recommended": "2. Add a small closed advice class",
 "reason": "Decision 12 keeps the gate as the control on product actions; without a refusal of advice words outside it the gate is optional for a model that writes 'revert ...' as an observation. The closed list is the design's own method and is cheap; option 3 is better in principle but costs a frame per action.",
 "finding_ids": [
  "GATE-03",
  "VERB2-07"
 ]
}

{
 "id": "Q-ROLES",
 "question": "Should the code read which figure plays which role (base against current, the mix effect against the rate effect, the two ends of an interval, the two windows' dates), or is that disclosed as not verified?",
 "why_it_matters": "D2 asks only that some cited entry holds each figure; D6 reads 'from A to B' only against the direction word. A sentence with the roles swapped therefore passes: 'rose from 5,234.4 to 5,688.7' for a fall, a mix effect of +0.91 pp and a rate effect of -2.99 pp (swapped), the change written as an end of its own interval, the two retention rates or window dates swapped. 31 of 43 swap attempts passed on additive sentences; 23 of 151 on the retention rows. The mix-versus-rate split is the product's causal claim for a ratio metric. The plan records the class only in scratch notes.",
 "options": [
  {
   "label": "1. Disclose only",
   "consequence": "Add the class with its examples to 'What is not verified' and note it for the design's owner (design 15 says 'code guarantees the figures, cites, bindings'); no code; the live run cannot show it either."
  },
  {
   "label": "2. Read the roles of the closed forms: 'from A to B' and 'to B from A' against the cited base and current of the declared series, the figure after 'mix effect of', 'rate effect of' and 'change of' against the cited entries, the pair after 'interval' in order, 'X% against Y%' with the window dates in order",
   "consequence": "A new slot reader in verify_figures and verify_binding with test rows (the frames already read slots, D13, so the mechanism exists); more false rejects when a model orders words differently, one repair round each; the open remainder (free wording) is disclosed."
  },
  {
   "label": "3. Read the roles of the retention D10 and D19w forms only",
   "consequence": "The cheapest part and the one that matters for the causal claim (mix versus rate); additive sentences stay disclosed."
  }
 ],
 "recommended": "2. Read the roles of the closed forms",
 "reason": "These are closed forms the plan already parses, the mix-versus-rate swap is the one swap that inverts a causal story, and the wording 'code guarantees the figures' is false for roles until it is built; if the owner wants it smaller, option 3.",
 "finding_ids": [
  "VER1-02",
  "VER1-03",
  "GATE-06"
 ]
}

{
 "id": "Q-KIND",
 "question": "What should happen to the header key retention.kind (on, on_or_after, bracket a-b), which is validated and echoed but changes no cell state?",
 "why_it_matters": "The committed contract's input table says .kind feeds 'cell states, intervals, the definition entry'. The code reads only window_model and lag_days. For on_or_after the cell is open-ended (it keeps growing until as_of) and for a bracket a-b the cell closes at cohort end + b, so a current-week cohort (1 to 7 days old) is compared with a base-week cohort (8 to 14 days old) as if equally mature; the younger window is biased low towards a false retention fall, a false 'distinguishable' and a false range. The three kinds give identical reports apart from the printed kind.",
 "options": [
  {
   "label": "a. Build it: on_or_after cells are provisional for a same-age comparison across cohorts of different age; a bracket's last day is cohort_end + b",
   "consequence": "Code in cohorts.cell_state with test rows and decisions the design did not take (what 'observable' means for an open-ended cell); on_or_after tables get no interval or range."
  },
  {
   "label": "b. Refuse on_or_after and bracket for a retention headline in this version, name the limit in design 15 terms in README and limits",
   "consequence": "About three lines and one test row; the contract's three values shrink to one in practice; an export that uses another kind must be re-cut."
  },
  {
   "label": "c. Keep accepting all three, change nothing, and have the design's owner delete .kind from the cell-state column of the contract table; list 'kind is printed, not read' as a limit",
   "consequence": "No code; a known silent bias stays; the report prints the kind in the definition line so the reader is not blind to it."
  }
 ],
 "recommended": "b. Refuse on_or_after and bracket in this version",
 "reason": "A silent bias towards a retention fall is the worst failure for a diagnosis tool; refusing is cheapest, honest and reversible, and the design never decided the observability of an open-ended cell. Until decided the plan builds option c and writes the limit.",
 "finding_ids": [
  "SIGNAL-02"
 ]
}

{
 "id": "Q-PP",
 "question": "How should the pp convention be written, so that a figure the model quotes from a pp entry is the number a reader expects?",
 "why_it_matters": "Every pp entry is a fraction of 1 with six decimals (change_pp -0.020846), labelled '(percentage points)' with unit pp. The draft prompt forbids any conversion by the model. The literal quote '-0.020846 pp' is refused, the repair advice steers to writing no unit, and the unit-less '-0.020846' passes: a published sentence may carry a bare fraction a reader takes as 0.02 or 2 points. The correct form in points, '-2.08 pp', needs the x100 the prompt forbids. The table side ('x100 = pp' heads) is recorded; the model's side is not.",
 "options": [
  {
   "label": "1. Write pp entries as points (x100: -2.0846), so the label, the value and the quote agree",
   "consequence": "_CLASSES['pp'] scale 100 and the figures _SHIFT row for ('pp','pp') set to 0; touches the ledger, the tables' heads, many reference rows and the committed contract's 6-decimal pp class."
  },
  {
   "label": "2. Keep the fraction; label it '(fraction of 1; x100 = percentage points)' and add one prompt sentence: quote a pp entry as x100 with `pp`, or as it is with no unit",
   "consequence": "One label string and one prompt line, with their test rows; the contract's label text changes (owner edit); the checker's shift rule stays."
  },
  {
   "label": "3. Accept and list the limit",
   "consequence": "No change; the live run shows how often the model writes a bare fraction."
  }
 ],
 "recommended": "2. Keep the fraction, label it and say it in the prompt",
 "reason": "Smallest change that makes the number mean what its label says; option 1 rewrites the committed entry class. Until decided the plan builds option 3 and the median clause of a retention range stays as the entry prints it.",
 "finding_ids": [
  "STAT1-01"
 ]
}

{
 "id": "Q-ZERO",
 "question": "When a day has a zero denominator in the total series of a rate headline (0/0), should the range be withheld silently as built, kept as contract 4.1 reads, or withheld with a visible message?",
 "why_it_matters": "With one 0/0 day in the case's ratio table the run exits 0, status ok, but the headline range becomes cannot_be_judged with n 0; the 'usual range' table loses its headline row, the looks line shrinks (2,1 to 1,0), and the blockers that depend on beyond_all (no_change_log, five_percent_unreachable) disappear, while the base-window row still prints 'within, n=5'. The plan's T14 Limits record the withhold ('a literal reading of the sums of contract 4.1 would keep the day') but it is in no question and in no blocker; the owner's answer 'the defaults stay' keeps it as built.",
 "options": [
  {
   "label": "A. Keep the day in the window sums, as contract 4.1 reads",
   "consequence": "The range is computed; a rate day with no denominator contributes nothing to a sum, so weekly windows are unaffected; the history of a series no longer stops at the first such day."
  },
  {
   "label": "B. Withhold as built and say so: one named blocker (for example range_not_judged, clearing input 'a table with every day's denominator above 0')",
   "consequence": "A contract 9.5 edit (the 24th blocker) by the owner, one test with the 0/0 day, one line in T14's limits; the reader is told why the row is missing."
  },
  {
   "label": "C. Leave it as built, silent",
   "consequence": "No change; a reader sees status ok and a table that has one row fewer."
  }
 ],
 "recommended": "B. Withhold as built and say so",
 "reason": "The withhold is a recorded default that stands; what is wrong is that nothing says it happened. Until decided the plan builds C and records it in T14's 'What is not verified'.",
 "finding_ids": [
  "DEF-01"
 ]
}

{
 "id": "Q-REV",
 "question": "Is a 'reversal' defined as the code builds it (at least two segments with a denominator in both windows, and the overall rate moves against all of them), as contract 4.5 words it, or as the glossary words it?",
 "why_it_matters": "Three statements of one rule differ: code decompose.py:585 needs two or more segments with non-zero denominators in both windows; contract 4.5 and the 9.5 blocker row say 'every segment with a non-zero base denominator' (no minimum, base window only); the plan's glossary says 'rose in every segment and fell overall'. It decides whether the blocker `reversal` is printed and whether the D10 form 'although the rate rose in both' is accepted or refused. The plan records it once, as 'not confirmed with the owner'.",
 "options": [
  {
   "label": "1. Keep the code's reading and reword the glossary (and, by the design's owner, the contract)",
   "consequence": "No code change; a reversal with one segment is vacuous (it needs two groups), a segment that leaves does not count."
  },
  {
   "label": "2. Follow the contract to the letter",
   "consequence": "One line in decompose.py (drop the >= 2 and test the base denominator only); a leaving segment counts, a single segment can reverse; rows and the D10 forms change."
  }
 ],
 "recommended": "1. Keep the code's reading",
 "reason": "A Simpson reversal needs at least two compared groups, and counting segments that exist in one window only makes it an artefact of entry and exit. Until decided the plan builds option 1 and rewords the glossary: 'in every segment present in both windows, with at least two such segments'.",
 "finding_ids": [
  "DEF-03"
 ]
}

{
 "id": "Q-CLOSING",
 "question": "Are the closing parts 'What each task could not check' and the per-task roll-up and not-refused lists of 'Mutation evidence' kept?",
 "why_it_matters": "'What each task could not check' is 476 lines (about 70,900 characters, 300 items) that copy each task's own **Limits.** list (39 of them); its own intro says its counts are stale. 'Mutation evidence' repeats each task's Step 5. The plan is scaffolding that is deleted after the live run. The critic compared only T26 and T31 (7 of 9 items the same), so a full per-item check does not yet exist.",
 "options": [
  {
   "label": "1. Keep both as built",
   "consequence": "No work; a 70K-character section to review that says again what the tasks say, with counts that are stale by its own admission."
  },
  {
   "label": "2. Cut them after a script shows that every item of the closing list is present in its task's Limits (move any that is not), keep the 'What is not verified' subsections that are not per task and the totals sentence of the mutation table, and cut the two 'How to read' paragraphs",
   "consequence": "About 700 lines less; the per-item script is the evidence for the cut; one cross-task view of limits is lost (the ranked 'What is not verified' stays)."
  }
 ],
 "recommended": "2. Cut after the per-item check",
 "reason": "CLAUDE.md asks what would be missed; if the script shows nothing, nothing is. The rule 'a cut needs its evidence' is not met until the script has run, so the plan builds option 1 until then.",
 "finding_ids": [
  "minimalism-b/MIN-03"
 ]
}

{
 "id": "Q-LIVEFAIL",
 "question": "What should a failed live run (exit 4: cut-off answer, refusal, 'wrong structure after 3 attempts') leave for the owner to record?",
 "why_it_matters": "T38 tells the operator to 'record it whole: it is a result' but on exit 4 the package writes no folder and no log; the three paid raw answers are kept nowhere, and the stderr line holds only the violation list (the model's unknown key names echoed uncapped, about 50 KB seen). The one live run that the plan exists to learn from can end with nothing recordable except a terminal copy.",
 "options": [
  {
   "label": "1. Wording only: T38 says what can be recorded (the stderr line and the exit code), cap the echoed list",
   "consequence": "No new code beyond the cap; the raw answers of a failed run are lost."
  },
  {
   "label": "2. On exit 4 write the raw answers and violations to a file under --out",
   "consequence": "The out folder must be created after the paid calls (see Q20); a second place where provider output and input text land on disk; code and a test."
  },
  {
   "label": "3. Print each raw answer on the error line, escaped by _controls and capped (for example 20,000 characters each)",
   "consequence": "A small change in repair.py's message and the cap; run() already tees stderr into NAME.stderr.txt, so the record is kept without a file or a folder."
  }
 ],
 "recommended": "3. Print each raw answer, escaped and capped, on the error line",
 "reason": "It keeps the one thing the run exists to find out with no new file and no new place on disk. Until decided the plan builds option 1's wording and T38 says the raw answers of a failed run are not kept.",
 "finding_ids": [
  "SAFE-04"
 ]
}

{
 "id": "Q-RAW",
 "question": "May diagnosis.json keep the model's raw answers (attempts, problems, feedback) when entries were withheld because a check failed?",
 "why_it_matters": "Slice 1 wrote a digest instead of the raw answer when a figure was withheld; slice 2 dropped that code without a word in any header and writes a.response.text, the problems and the feedback verbatim, including sentences about the withheld figures, while the Markdown prints only rule codes ('because a model wrote both'). The plan says deliberately that the raw answer is 'the only record of what the model said', but not that slice 1's guard was removed to do so.",
 "options": [
  {
   "label": "1. Keep the raw answers, say so in T09's Limits and the README (they are unverified model text)",
   "consequence": "No code; the JSON can hold unverified figures a reader may take for results; it is the only record of what the model said."
  },
  {
   "label": "2. Carry slice 1's behaviour: when any entry is withheld, store a digest of the response and feedback, not the text",
   "consequence": "A few lines and a test; the failed-answer evidence is lost exactly when it is wanted (see Q-LIVEFAIL)."
  }
 ],
 "recommended": "1. Keep the raw answers and say so",
 "reason": "The live run needs them; the Markdown already carries the guard where a reader looks. Until decided the plan builds option 1 and T09's Limits say that diagnosis.json holds raw model answers.",
 "finding_ids": [
  "DER-06"
 ]
}
