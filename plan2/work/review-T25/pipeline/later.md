
===== T26 Change-log reader, relations, candidates, chance count and coverage
-- step
5
-- source_files
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/readers/changelog.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/events.py"
]
-- test_files
[
 "analyst-iv-diagnose/tests/test_changelog.py",
 "analyst-iv-diagnose/tests/test_events.py"
]
-- modifies_existing
[]
-- copies
[]
-- depends_on
[
 "T04",
 "T05",
 "T06",
 "T14",
 "T25"
]
-- contract_refs
[
 "contract 2.6 (the change log)",
 "contract 4.9 (relations, candidates, chance count, coverage)",
 "contract 3.4 (families event, relation, candidates, coverage)",
 "contract 9.1 (event kinds)",
 "design 12 step 5"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 65 (it adds none); battery rows of contract 8.7 after it: 1 of 9",
 "Function results on the case log: coverage.events_listed 6 (first 2026-09-17, last 2026-11-26); n_in_L 2 (ev4, ev5), n_window_scope 1 (ev5; ev4's Android scope moved the other way), n_on_onset_day 0; the chance count 11 of 14 days checked (1 event on 3 days, 2 on 7, 3 on 4)",
 "Relations: ev5 onset 2026-11-23, lag_start = lag_end 4, in_window yes, scope_share 107.5, scope_share_base 71.2, scope_moved yes, overlaps 2 (ev4, ev6), overlaps_in_scope 1 (ev6); ev2 lag 46, not in the window; ev3 on the total's onset 2026-11-25, lag_start 34, lag_end 23; ev6 lag -1; ev1 and ev4 (Android) have no onset, so only onset_series, onset, in_window no and the scope stats"
]
-- behaviours_guarded
[
 "[12] the change-log reader: ids ev1 to ev6, scope pairs, kinds, rollout share, end_given, the 30-event cap, malformed rows refused; missed otherwise: an event with a guessed scope",
 "[18] relations on the case's six events (lag, in_window, scope_share and base, scope_moved, overlaps, overlaps_in_scope); missed otherwise: the arithmetic every event sentence cites",
 "[12] candidates (window onset - 14 to onset), n_in_L, n_window_scope, n_on_onset_day and the chance count 11 of 14 days with its histogram",
 "[10] coverage dates and evidence_level; an event without an onset gets only onset_series, onset, in_window no and the scope stats",
 "[2] planted causes at function level: a coincident release, two overlapping events"
]
-- demo
python -m pytest tests/test_events.py tests/test_changelog.py -q: coverage.events_listed 6, n_in_L 2, n_window_scope 1, 11 of 14 days and ev5's relation entries.
-- risk
high
-- risk_note
The relation arithmetic, the overlap rule and the chance count; the reference values are the contract's literals. Ground differs from the module table: events must not import cohorts (step 7), so the installs lag arrives with the retention pipeline task, which re-quotes events.py.
-- est_source_lines
360
-- est_test_lines
520
-- writer_notes
readers/changelog.py (new, about 110 lines): Scope(pairs), Event(id, start, end, end_given, kind, scope, rollout_share, text, name), read_changelog(table) as contract 2.6 (ids ev1.., the closed event kinds, scope as dimension=value pairs, rollout share, at most CHANGE_LOG_MAX = 30 events; a malformed row, an unknown kind or a 31st event is refused with a named reason). events.py (new, about 250 lines): Relation (the 11 statistics of contract 3.4: onset_series, onset, lag_start, lag_end, in_window, scope_share, scope_share_base, scope_moved, overlaps, overlaps_in_scope and the statistic reserved for the installs lag), Candidates (n_in_L, n_window_scope, n_on_onset_day, n_days_at_least, n_days_checked), Coverage, relations(events, windows, splits, onsets, *, installs=None) (`installs` is accepted and unused until the retention pipeline task; events.py does not import cohorts), candidates, coverage, evidence_level. L = 14 days (parameters); the chance count slides the 14-day window over the days checked and counts the days on which at least as many events as the observed number fall in the window. The onsets are rank.OnsetResult values passed in by the caller. Tests: tests/test_changelog.py (reader cases; the case log from tests/case_data.py set A) and tests/test_events.py (function-level case values above; hand-built planted causes: a coincident release gives n_in_L and a scope_moved relation; two overlapping events give overlaps and overlaps_in_scope). No sentence cites these entries before the next task, so no example row is added here.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T26  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T13, note 2) find_onset returns onset 'none' with days_checked 0 when any of the 42 days is missing, and does not look at the basis: the rule that a day pair has no onset is the caller's (series_range with_onset False). days_checked is 14 for a pair of 7-day windows. [2] (from T13, note 3) OnsetResult is frozen and keyword-only; onset is a date, 'none' or 'not_located'; onset_days is set only when onset is a date and counts both ends (13 for day 2 of the pair, 1 for day 14).

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits. (from T12, note 1) Any later task that edits one of the five modules must quote it whole again from the version in T12's Step 3 (computed_table.py, tables.py, gates.py, report.py, diagnose.py). T34 builds retention ratio splits through the same _ratio_split; T26, T27 and T32 add entries to the same files. (from T14, note 2) T26/T27 (the series of a change-log scope): Computed.ranges is where a later task gives more series: each SeriesRange (a dimension value of a change-log scope, written with seg 'dim=value') is written after the total's, counted as a look and has its onset kept whatever its position. Build them with series_range(metric, 'W1', seg, kind, computed.daily[seg], computed.windows) and, when the headline is a rate, denominators=computed.denominators[seg] (series_range raises ValueError for a rate without them). A ratio headline keeps the denominators of every series ('all' and each 'dim=value') beside Computed.daily; a funnel keeps 'all' only, as daily does. No test of T14 pins the denominators of a segment (the tests read the total's alone): the task that first reads them must.
-- layer
20
-- cut
after

===== T27 The log in the pipeline: events, relations, coverage and the log blockers
-- step
5
-- source_files
[]
-- test_files
[
 "analyst-iv-diagnose/tests/test_log_pipeline.py",
 "analyst-iv-diagnose/tests/data/rules/events.json"
]
-- modifies_existing
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/premise.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/report.py"
]
-- copies
[]
-- depends_on
[
 "T11",
 "T15",
 "T17",
 "T24",
 "T25",
 "T26"
]
-- contract_refs
[
 "contract 6 (definition_or_tracking_change)",
 "contract 3.4 (families event, relation, candidates, coverage)",
 "contract 9.5 (five log blockers)",
 "contract 8 (rows citing events)",
 "contract 8.7 (F1w, O3)",
 "design 12 step 5"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 76 (it adds 11 (4 Pass, 7 Fail)); battery rows of contract 8.7 after it: 3 of 9 (it adds F1w, O3)",
 "`--changelog changelog.csv` on file set A prints the events table, the coverage lines and looks m 4, k 2 (scope series now exist); the premise's cause_event is read from the log; the ids of the entries of steps 1 to 4 are unchanged",
 "definition_or_tracking_change reads the log (failed only when a definition_change or tracking_change row meets [base start, current end]; otherwise not_checkable, with or without a log, because the log may be incomplete), so check.(all) on the case does not change: 3 passed, 0 failed, 4 not_checkable; the five log blockers (log_coverage, overlaps, experiment_ramp_overlaps, relations_not_computed, onset_not_located) fire as contract 9.5 says",
 "Battery F1w (\"Android 3.5 is dated 2026-11-17 and its scope holds -7.5% of the net change\", refused: D1 withheld) and O3 (refused: D2 spelled quantity) are run by the harness"
]
-- behaviours_guarded
[
 "[11] contract rows that cite event, relation and coverage entries (Pass and Fail), problem code asserted; every earlier check now also sees event entries",
 "[2] battery F1w and O3",
 "[12] the pipeline with the log: definition_or_tracking_change live, the three families, ids unchanged, --changelog, looks m 4, k 2 by the CLI",
 "[8] the printed events table and coverage lines, the premise's cause_event",
 "[5] the five log blockers, including relations_not_computed for a ratio headline and for a day pair",
 "[4] data fixtures built with the log: campaign_logged (ev7 on 2026-11-23, campaign, iOS) through the recipe engine"
]
-- demo
the step-4 command plus --changelog changelog.csv: the events table, the coverage lines and looks m 4, k 2 appear.
-- risk
medium
-- risk_note
The first task after the cut line: seven existing files are re-quoted whole. check.(all) does not change with the log on set A (contract 6: not_checkable stays when no definition or tracking row exists); a hand-built log with a tracking_change row in the windows is the only way to see the check fail.
-- est_source_lines
190
-- est_test_lines
420
-- writer_notes
quality.py (+40): definition_or_tracking_change reads the log: failed when a logged event of kind definition_change or tracking_change has an interval that meets [base start, current end] (its failure allows fix_tracking and, for investigate, only the instrumentation audit; the contract section 6 row and 9.3 give the exact rule), otherwise not_checkable, with a log that holds no such row as without a log (the log may be incomplete): the case keeps it not_checkable. computed_table.py (+80): families event, relation, candidates, coverage in the order of 3.3; looks counts the scope series. tables.py (+80): events_table (one row per event, printed with its evidence level from events.evidence_level and the chance count beside it, as contract 10 says), the relation lines, the coverage lines, looks_line with scope series. diagnose.py (+20): read the log through the door's changelog role, compute the onsets of the scope series with rank.find_onset, events.relations, candidates and coverage, pass events to compute_gates and premise; cli.py (+3): --changelog. premise.py (+10): cause_event. gates.py (+30): the five log blockers (their text and clearing input already exist in TABLE_NOT_SHOWN). Fixtures: the harness recipe campaign_logged (ev7) and noretention are run through the pipeline here. Rows go in tests/data/rules/events.json with the two battery rows. The 11 rows listed below all fail or pass through checks that already exist (they only needed event entries), so no verifier module is edited in this task. The example rows of this task, as number, row label and verdict (numbered 1 to 165 in the order of the contract's section 8 tables; the exhibit examples165.json holds the same records): #5 D1c Fail, #10 D2-name Pass, #11 D2-name Fail, #70 D13a Fail, #74 W-causal Fail, #75 W-conf Pass, #76 W-conf Fail, #94 W-time Pass, #104 D12 Pass, #112 D18c Fail, #150 D16w Fail. Their typed fields, cites and fixtures are the data of the contract; each is asserted through the harness with the problem code and the start of its Fail phrase.

Late imports (CONTRACT.md 10.2 and 10.3): read those two sections first. (1) In `computed_table.py` (created by T07) add the stub's line `from analyst_iv_diagnose.events import Candidates, Coverage, Relation`. Put the stub's type in place of the loose annotation of the fields `Computed.relations`, `Computed.candidates`, `Computed.coverage`, delete the local Protocol the creator wrote for it (if any) and change nothing else about the name. (2) In `computed_table.py` (created by T07) add the stub's line `from analyst_iv_diagnose.readers.changelog import Event`. Put the stub's type in place of the loose annotation of the field `Computed.events`, delete the local Protocol the creator wrote for it (if any) and change nothing else about the name. (3) In `gates.py` (created by T07) add the stub's line `from analyst_iv_diagnose.readers.changelog import Event`. Put the stub's type in place of the loose annotation of the parameter `events` of `compute_gates`, delete the local Protocol the creator wrote for it (if any) and change nothing else about the name. (4) In `quality.py` (created by T05) add the stub's line `from analyst_iv_diagnose.readers.changelog import Event`. Put the stub's type in place of the loose annotation of the parameter `changelog` of `run_checks`, delete the local Protocol the creator wrote for it (if any) and change nothing else about the name.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T27  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T05, note 3) T27 (change log): put the real type on changelog in run_checks and replace _definition_or_tracking_change (today any log that is given gives not_checkable with 'the change log holds no such row that meets the windows; the log may be incomplete', and no log 'no change log was given'); the row a-log-with-no-such-row of test_a_check_whose_input_is_not_there_cannot_be_run passes changelog=() and must then pass an empty log of the real type. T32 (players): the same for players and players_tie_out (its WITHHOLDS row already holds windows every, families ('lifecycle',) and action fix_tracking). T34 (retention): the same for retention, with the retention cases of rows_complete, parts_sum_to_total and partial_window.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'. (from T07, note 1) Every task that writes a family now in computed_table.NOT_YET must take its row out of NOT_YET and add its writer to _WRITERS under the name of the family: T12 (ratio, total_effects, funnel), T14 (ranges), T17 (premise), T27 (events, relations, candidates, coverage), T32 (lifecycle), T34 (retention, installs, contrasts). facts writes the families in FAMILY_ORDER whatever the order of _WRITERS, and the case-ledger test refuses a location that is out of order or written twice. The looks family has no field on Computed and no row in NOT_YET: T14 adds both. (from T07, note 5) T27: compute_gates accepts events and does not read them (events=() in the result); the five log blockers' text and clearing input are already in TABLE_NOT_SHOWN, only their production is missing. T28: gate_facts returns () and Gates.events is (); the gate family is last in FAMILY_ORDER, so adding its entries moves no earlier id.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number. (from T09, note 4) T12, T14, T27, T32 and T34 add table functions whose output prints in diagnosis.md, but only T24 is listed as an editor of report.py: whoever writes such a function must add its call to render_markdown (in the order of the report, under its heading) and a row in tests/test_report.py for the heading and its place.

Report wiring, from the lead (after T09): the task list now lists report.py among the files you may modify (it replaces the last clause of T09's note 4, where you see one). The report that T09 built lists its sections in render_markdown (report.py) and calls one function of tables.py for each. A table or line that your task adds to tables.py and that diagnosis.md must print is therefore called from render_markdown, in the order of the report and under its heading (a section with nothing to put in it is not written). Edit report.py for that and for nothing else, and do not edit tests/test_report.py (T24 alone does): test the heading, its place and the lines in your own test file, from the Diagnosis that your pipeline builds. If your task adds no new section (it extends a table that is already called), leave report.py alone. (from T10, note 2) T27: compute_gates is called with events=() and gate_facts(gates) gives no entry before a change log exists, so the change 'the gate entries are not appended to the ledger' is refused by no test here; T27 passes the events it reads, and its first test with a change log is the first to see that line. (from T10, note 3) T14, T17 and T27 add ledger entries: the tests of this task find the entries they need by place (the first two are the paragraphs of the brief, the next 18 the lines of the header) and by location, and the limit test measures the size of the case's own ledger before it pads the brief, so entries added after those do not move them. The limit test also asserts that a stop over the limit holds the 20 parsed entries (len(prepared.ledger) == 20): T17 keeps the premise entries out of the stopped ledger or changes that number. (from T13, note 2) find_onset returns onset 'none' with days_checked 0 when any of the 42 days is missing, and does not look at the basis: the rule that a day pair has no onset is the caller's (series_range with_onset False). days_checked is 14 for a pair of 7-day windows. (from T13, note 3) OnsetResult is frozen and keyword-only; onset is a date, 'none' or 'not_located'; onset_days is set only when onset is a date and counts both ends (13 for day 2 of the pair, 1 for day 14). (from T13, note 5) Onsets pinned on the case's series (daily values summed over the rows without the total cell): total 2026-11-25 (5 days), iOS 2026-11-23 (7), US 2026-11-23 (7), ROW 2026-11-25 (5), Android none.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits. (from T12, note 1) Any later task that edits one of the five modules must quote it whole again from the version in T12's Step 3 (computed_table.py, tables.py, gates.py, report.py, diagnose.py). T34 builds retention ratio splits through the same _ratio_split; T26, T27 and T32 add entries to the same files. (from T14, note 2) T26/T27 (the series of a change-log scope): Computed.ranges is where a later task gives more series: each SeriesRange (a dimension value of a change-log scope, written with seg 'dim=value') is written after the total's, counted as a look and has its onset kept whatever its position. Build them with series_range(metric, 'W1', seg, kind, computed.daily[seg], computed.windows) and, when the headline is a rate, denominators=computed.denominators[seg] (series_range raises ValueError for a rate without them). A ratio headline keeps the denominators of every series ('all' and each 'dim=value') beside Computed.daily; a funnel keeps 'all' only, as daily does. No test of T14 pins the denominators of a segment (the tests read the total's alone): the task that first reads them must. (from T15, note 3) T27 types the events parameter of compute_gates (still tuple[object, ...]). (from T16, contract change 3) {"name": "ClosedSets.segments", "was": "`all`, the top segments, `(other)`, the log scopes, the top crossed cells", "now": "`all` first, then each segment that a computed entry names (its `seg` key), once, in the order of the ledger; an entry of the sender's files names none", "why": "the ledger is the only source of what a sentence can cite and the cut to the top segments is made where its entries are written, so the set cannot differ from what the entries name"} (from T17, note 2) T27 passes the change log's events as (id, name) pairs and T34 the retention metric and its change in points into `diagnose._read_premise`, which passes `events=()`, `retention_metric=None` and `retention_change_pp=None` until then; with these, `cause_event` is `none` and `other_metric_agrees` is `not_computable` on every run. (from T17, note 7) Contract 4.10 says that the events a cause quote names are listed when there are several; `Premise.cause_event` holds the one event id that the quote names and `none` when it names none or several, so a later task that lists them reads the events itself. (from T17, contract change 3) {"name": "computed_table.NOT_YET and _WRITERS", "was": "`premise` was in `NOT_YET`: `facts` refused a `Computed` that held a premise, as a result of a later step", "now": "`premise` leaves `NOT_YET`, `Computed.premise` is typed `Premise | None`, and a `_premise` function appended to `_WRITERS` writes the seven `words` entries in the family's stat order after `looks`", "why": "the premise entries have to be in the ledger for the checks and the sentences of later tasks to cite them"} (from T17, contract change 5) {"name": "diagnose.prepare", "was": "`prepare(request, premise: object | None = None)`: the second parameter was accepted and not read", "now": "`prepare(request, premise: PremiseQuotes | None = None)`: the quotes are read into `Computed.premise` (by the private `_read_premise`) before the ledger is written, with no events and no retention change yet", "why": "the premise entries are written from the computed headline, which only `prepare` holds; `run_diagnosis` is not changed (the model step that calls `run_premise` and then `prepare` again belongs to T25)"}
-- layer
21
-- cut
after

===== T28 The rival, the gate and the six event gate states
-- step
5
-- source_files
[]
-- test_files
[
 "analyst-iv-diagnose/tests/test_gate_states.py"
]
-- modifies_existing
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/hypotheses.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/report.py"
]
-- copies
[]
-- depends_on
[
 "T15",
 "T27"
]
-- contract_refs
[
 "contract 9.1 to 9.4 (cause kinds, fits, the rival, conditions 1 to 7)",
 "contract 9.5 and 10 (the gate line, the gate entries)",
 "contract 8.5 D17 (the free-text notice)",
 "design 12 step 5"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 76 (it adds none); battery rows of contract 8.7 after it: 3 of 9",
 "Gate states on file set A: ev1 closed at condition 3; ev2 closed at condition 4; ev3 closed at condition 4; ev4 closed at condition 3; ev5 open; ev6 closed: the cause kind holiday has no product test (9.1)",
 "ev5's gate line on A holds seven lines: lines 1 to 5 as the contract prints them except that line 1 also names the players tie-out; line 6 rate_moves_with_movement cannot_say (retention was not read); line 7 the rival acquisition, new_players_move_with_movement cannot_say (new players were not read), which does not discharge it",
 "gate.state follows the contract's gate row with `closed: relations are computed for additive headlines` read first (the assumption the plan takes; see the owner question on the order)"
]
-- behaviours_guarded
[
 "[6] the six gate states on file set A as pinned strings (set B and C are pinned in the retention tasks); missed otherwise: the wording or the order of gate.state silently changes",
 "[10] conditions 1 to 7: which holds, which is pending, which closes (1 to 4 and 6 before the draft, 5 and 7 on the final kept set)",
 "[8] the rival: acquisition against a release, new_players_move_with_movement, floors; fits read only entries that exist",
 "[8] the ev5 gate line (seven lines) and the three gate entries per event the report cites",
 "[6] cause-kind rows: holiday has no product test, a campaign has none, a pause word leaves the campaign no product test",
 "[2] the free-text notice beside a free-text action is printed by tables and a text without it is reported missing by missing_blockers",
 "[2] planted causes at gate level: a coincident release leaves the asker's release open, two overlapping events show overlaps_in_scope"
]
-- demo
python -m pytest tests/test_gate_states.py -q: six gate states on file set A; ev5's gate line prints seven lines.
-- risk
high
-- risk_note
The gate is the core design risk and its state order is the one place the contract contradicts itself (see the owner question). The free-text notice is printed by tables here so that report.py is not quoted again.
-- est_source_lines
310
-- est_test_lines
420
-- writer_notes
hypotheses.py (+100): event fits (fits_of_event), rivals (the acquisition rival first, then each other event of the candidate window whose cause kind differs), distinguishing (the rival's distinguishing prediction and the sources that discharge it); fits read only entries that exist (rate_moves_with_movement needs the retention contrast: cannot_say with its unread phrase until step 7; new_players_move_with_movement needs the lifecycle or retention entries). gates.py (+170): Condition, CONDITION_TEXTS (the seven conditions of 9.4), EventGate, compute_gates now builds one EventGate per logged event, gate_facts(gates) (the gate family: state, rival, unread, three entries per event, computed before the draft), offered_events, the gate line and the statement. gate_facts was a stub returning no entries since the data-gate task; `diagnose.prepare` already builds the ledger a second time with the gate entries (the gate family is last, so the first ids are unchanged), so diagnose.py is not edited. tables.py (+40): gate_line(gates, ev, *, final), named_cause_row, free_text_notice, fit_line filled. gate.state: `open` when the cause kind has a product test (9.1) and the conditions 1 to 4 and 6 of 9.4 hold, else the first that fails in this order: `closed: relations are computed for additive headlines` (read first: the contract's own ratio fixture needs it), `closed: the cause kind <k> has no product test (9.1)`, `closed: the campaign has no product test (9.1)` (a campaign: its text holds a pause word, or its own new_players_move_with_movement fit is `fits`; a campaign whose fit is cannot_say or does_not_fit falls through to the first failing condition, so on set A, where no new-player figure is read, ev3 reads `closed at condition 4` and the campaign state appears only with installs, on sets B and C), `closed: no onset on a day pair`, `closed at condition <n>: <reason>`. This follows the contract's gate row with the one move its fixture needs; the oracle's order differs for ev3 (see the owner question). One parametrized test pins the six events on set A; set B and C pins are in the retention tasks. Conditions 1, 5, 7 are read on the final kept set by the verifier; here only the data. Contract 9.4 and the gate-line text (notes G.3) give the printed lines verbatim: do not paraphrase. Planted causes: two small hand-built logs on the case series.

Late imports (CONTRACT.md 10.2 and 10.3): read those two sections first. (1) In `hypotheses.py` (created by T15) add the stub's line `from analyst_iv_diagnose.readers.changelog import Event`. Put the stub's type in place of the loose annotation of the parameter `event` of `cause_kind_of` and the parameter `event` of `admits_instrumentation`, delete the local Protocol the creator wrote for it (if any) and change nothing else about the name. Write the functions `fits_of_event`, `rivals` at their stub position, with the stub's signature and defaults.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T28  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T07, note 5) T27: compute_gates accepts events and does not read them (events=() in the result); the five log blockers' text and clearing input are already in TABLE_NOT_SHOWN, only their production is missing. T28: gate_facts returns () and Gates.events is (); the gate family is last in FAMILY_ORDER, so adding its entries moves no earlier id.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number. (from T09, note 7) report._default converts only a Fraction: a later type in RangeView.position, base_position, EventGate.rivals or fits that is not a JSON value makes render_json raise TypeError until _default is extended.

Report wiring, from the lead (after T09): the task list now lists report.py among the files you may modify (it replaces the last clause of T09's note 4, where you see one). The report that T09 built lists its sections in render_markdown (report.py) and calls one function of tables.py for each. A table or line that your task adds to tables.py and that diagnosis.md must print is therefore called from render_markdown, in the order of the report and under its heading (a section with nothing to put in it is not written). Edit report.py for that and for nothing else, and do not edit tests/test_report.py (T24 alone does): test the heading, its place and the lines in your own test file, from the Diagnosis that your pipeline builds. If your task adds no new section (it extends a table that is already called), leave report.py alone.

Review note from the lead (early review of T07 and T08): compute_gates also emits the blocker `new_players_not_read` (its text and its clearing input are in `gates.TABLE_NOT_SHOWN`, built by T07) when the distinguishing prediction of the rival acquisition, `new_players_move_with_movement`, is `cannot_say`: contract 9.5 gives it as 'the rival acquisition's distinguishing prediction is cannot_say (no retention table, no lifecycle)'. Assert it on file set A, where no new-player figure is read, in a test of your own file. T32 (a players file on single-day windows) and T35 (installs from a retention table) clear it by making the prediction readable.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits. (from T15, note 1) T28 (events and their gates): add the Event import to hypotheses.py and delete _Event; add fits_of_event, rivals, distinguishing, CONDITION_TEXTS, the gate facts and the gate lines; give fit its event path from the relation entries (today an event on any headline is cannot_say with the phrase of its prediction, or 'the scope's share was not read' on a ratio, funnel or retention headline); an event on a day pair or whose relation entries are missing must give 'the scope's share was not read' for every prediction but none, which today's code gives only for a headline that is not additive. (from T15, contract change 1) {"name": "hypotheses.cause_kind_of and admits_instrumentation, parameter event", "was": "event: Event, the row type of the change log", "now": "event: _Event, a Protocol of two read-only properties: kind: EventKind and text: str", "why": "the change log's module is created by a later task, so the import cannot be written yet; the task that adds the type (T28) imports it and deletes _Event."} (from T16, note 3) build_request prints statement(gates) outside the fence, so the `line` of an event gate and every other word of the statement must be code-written words and ids; a word that a file wrote may stand only in the ledger, inside the fence, and in the schema's enums (from T16, note 7) closed.events lists every event of gates.events, and the schema's event enum lists them all; closed.offered_events (the open ones, from gates.offered_events) is for the product-action rule, not for the enum (from T17, contract change 3) {"name": "computed_table.NOT_YET and _WRITERS", "was": "`premise` was in `NOT_YET`: `facts` refused a `Computed` that held a premise, as a result of a later step", "now": "`premise` leaves `NOT_YET`, `Computed.premise` is typed `Premise | None`, and a `_premise` function appended to `_WRITERS` writes the seven `words` entries in the family's stat order after `looks`", "why": "the premise entries have to be in the ledger for the checks and the sentences of later tasks to cite them"}
-- layer
22
-- cut
after

===== T29 Reasons, free-text actions and the order rule
-- step
5
-- source_files
[]
-- test_files
[
 "analyst-iv-diagnose/tests/test_gate_seeds.py",
 "analyst-iv-diagnose/tests/test_reasons_step5.py",
 "analyst-iv-diagnose/tests/data/rules/reasons.json",
 "analyst-iv-diagnose/tests/data/forms/act_markers.json"
]
-- modifies_existing
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/verify_reasons.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/verify_gates.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/draft.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/report.py"
]
-- copies
[]
-- depends_on
[
 "T16",
 "T23",
 "T28"
]
-- contract_refs
[
 "contract 8.6 (D15, D16)",
 "contract 8.5 (D17, D8 gate)",
 "contract 9.3 (actions)",
 "contract 9.4 (condition 7: order)",
 "design 12 step 5",
 "design 11 (the gate on generated tables)"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 84 (it adds 8 (3 Pass, 5 Fail)); battery rows of contract 8.7 after it: 3 of 9",
 "The ev5 holdout, typed or free text, is refused at condition 7 until a read_source of acquisition_calendar, marketing_calendar or store_listing_history, investigate, cause_kind acquisition, declared for platform=iOS, stands earlier in the report: seeds 44, 1 and 2 on file set A without a retention table; with the investigate sentence the same action passes",
 "The each-form test refuses 32 more forms: the first-clause markers of a free-text action (that, which, whose, who, whom, so that, in order to, make ...); 443 forms in all after this task"
]
-- behaviours_guarded
[
 "[3] gate seeds 44, 1, 2 (about 5 s each): the ORDER rule, not a reading of the data; missed otherwise: a free holdout of the asker's release",
 "[32] act_markers: every form refused in the context its row names; dropping one fails it",
 "[8] contract rows D15 and D16 and the D17 row, problem code asserted",
 "[14] reasons: placement, order, the expect figure, the event's gate entry cited, the notice, investigate discharges condition 7 only with a read_source of the acquisition sources",
 "[8] free-text action: typed and free text refused alike at a closed gate",
 "[5] the draft's action field and event members: schema subset, closed set, repair message"
]
-- demo
python -m pytest tests/test_gate_seeds.py (about 15 s): the ev5 holdout is refused until a read_source of the acquisition sources stands before it.
-- risk
high
-- risk_note
Free text cannot be proved safe: only the order rule is checkable, so the known gap shown by the battery row A1 stays visible (step 7). The marker list is the contract's; the two forms of product action (typed run_check and free text) are the subtle part.
-- est_source_lines
300
-- est_test_lines
600
-- writer_notes
verify_reasons.py (+200): run_check and product_action need the seven conditions of 9.4 for the declared event (conditions 1 to 4 and 6 are read from the event's gate entries; condition 5 is a property of the sentence: both overlap counts, L, `the log may be incomplete`, the coverage cite and, when the rival fits, the installs statement of D13; condition 7 is the order rule below; cites PA, the observation and, when the rival fits, INST; typed fields check, expect; kind hypothesis for run_check, kind acts for product_action with cause_kind the event's and check, predicts, expect none); the run_check shapes `Run a <check> of <event name> for <share>% of <scope> for <weeks> weeks` and `... and read the move within <days> days` (share_percent, duration_weeks, within_days registered lists); the order rule (condition 7: no rival has a distinguishing prediction whose fit is not does_not_fit unless an investigate sentence for that rival stands earlier); the free-text first-clause markers ACT_MARKERS (32) and the notice (D16 free text, D17 notice printed by tables); instrumentation hypotheses; the relation entry cited (the D13 row 'relation is not cited' is raised here). verify_gates.py (+40): the gate part of D8 with events (frames F3, F4 need beyond_all) and the premise cause_event entry. draft.py (+60): closed sets gain the ev members and offered_events, the run_check shape fields and the notice in the prompt. tables.py (+30): support_line(sentence) and data_needs_line(check) as contract 10 and 9.6 print them, only for a run_check sentence whose event gate is open (free_text_notice exists since the gate task; a free-text action has no typed check, so no data-needs line). tests/test_gate_seeds.py: ONE parametrized test over seeds 44, 1, 2: case files for seeds 1 and 2 come from tests/case_data.py (`case_files(seed)`; the generator module has the module constants SEED and PAUSE that the helper patches for the call), run through prepare on set A with the changelog and no retention; asserts the ORDER rule only (a product action with no earlier read_source is refused, with one it passes). The scans of 464 seeds are evidence, not tests. tests/test_reasons_step5.py: reasons rows beyond the harness (typed fields, expect figure, instrumentation hypothesis). tests/data/forms/act_markers.json: 32 records. Rows go in tests/data/rules/reasons.json. The example rows of this task, as number, row label and verdict (numbered 1 to 165 in the order of the contract's section 8 tables; the exhibit examples165.json holds the same records): #123 D15 Pass, #125 D15 Pass, #126 D15 Fail, #128 D15 Fail, #129 D15 Fail, #135 D16 Pass, #140 D16 Fail, #151 D17x Fail. Their typed fields, cites and fixtures are the data of the contract; each is asserted through the harness with the problem code and the start of its Fail phrase.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T29  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number.

Report wiring, from the lead (after T09): the task list now lists report.py among the files you may modify (it replaces the last clause of T09's note 4, where you see one). The report that T09 built lists its sections in render_markdown (report.py) and calls one function of tables.py for each. A table or line that your task adds to tables.py and that diagnosis.md must print is therefore called from render_markdown, in the order of the report and under its heading (a section with nothing to put in it is not written). Edit report.py for that and for nothing else, and do not edit tests/test_report.py (T24 alone does): test the heading, its place and the lines in your own test file, from the Diagnosis that your pipeline builds. If your task adds no new section (it extends a table that is already called), leave report.py alone.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T16, note 6) the prompt's "Rules that code checks" list is in _SYSTEM; a later task that adds a rule to the prompt adds its words there, a fragment to the prompt test and a mutation [2] (from T16, note 7) closed.events lists every event of gates.events, and the schema's event enum lists them all; closed.offered_events (the open ones, from gates.offered_events) is for the product-action rule, not for the enum
-- layer
23
-- cut
after

===== T30 Event frames (D13): slots, singling-out and the absence form
-- step
5
-- source_files
[]
-- test_files
[
 "analyst-iv-diagnose/tests/test_event_frames.py",
 "analyst-iv-diagnose/tests/data/rules/frames.json",
 "analyst-iv-diagnose/tests/data/forms/frames.json"
]
-- modifies_existing
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/verify_binding.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/verify_claims.py"
]
-- copies
[]
-- depends_on
[
 "T21",
 "T22",
 "T28"
]
-- contract_refs
[
 "contract 8.3 D13 (frames F1 to F6, slots)",
 "contract 8.4 (singling-out, absence forms)",
 "contract 8.7 (T1, T3, X1)",
 "design 12 step 5"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 95 (it adds 11 (4 Pass, 7 Fail)); battery rows of contract 8.7 after it: 6 of 9 (it adds T1, T3, X1)",
 "Battery T1 (\"iOS 3.4 shipped as the iOS fall began.\"), T3 (\"The iOS fall began on the heels of iOS 3.4.\") and X1 (\"The tutorial is dated 2026-11-19.\") are refused as D13 frame; the 29 sentences of step 5 and the five battery rows of step 5 now pass or are refused as the contract says",
 "The each-form test refuses 16 more forms: singling-out 8 and absence 8; 459 forms in all after this task",
 "Oracle difference 23 is written from the contract text (the contract is silent on A or An before the event name: the plan follows the contract and allows only The)"
]
-- behaviours_guarded
[
 "[11] contract rows D13, D13z, D13f6, D13a (Pass and Fail), problem code asserted",
 "[3] battery T1, T3, X1",
 "[16] each-form: 8 singling-out and 8 absence forms refused in context",
 "[1] oracle difference 23",
 "[20] frame slots: the kind noun, the event name, the relation entries cited, the window; F3 and F4 need beyond_all and n >= n_min"
]
-- demo
python -m pytest tests/test_event_frames.py tests/test_rules.py -q: 95 of 165 rows pass; T1, T3 and X1 are refused.
-- risk
high
-- risk_note
Frames F1 to F6 are judgement. verify_claims.py (about 1,350 lines by now) is re-quoted whole for +250. This task shares a layer with the reasons task: their files are disjoint.
-- est_source_lines
340
-- est_test_lines
450
-- writer_notes
verify_claims.py (+250): FRAMES (regex or token templates of F1 to F6: contract 8.3 D13) with their registered phrases (`a cause that is not logged cannot be found`, frame F6), the Singling out class (only, sole, single, alone, no other, uniquely, unique, lone: refused in every sentence that declares an event or cites an event entry; elsewhere `the only` is refused except in the enumeration of D5) and the absence forms (8; the absence statement has one registered form). verify_binding.py (+90): reads the frame's slots (event name, kind noun, the relation entries cited, the window, the installs clause position), D13 `not in window`, F3 and F4 need beyond_all and n >= n_min. tests/data/forms/frames.json: 16 records (singling_out 8, absence_forms 8); tests/data/rules/frames.json: the 11 rows and the three battery rows. test_event_frames.py: slot tests (a wrong kind noun, a missing relation cite, an event outside its window). The example rows of this task, as number, row label and verdict (numbered 1 to 165 in the order of the contract's section 8 tables; the exhibit examples165.json holds the same records): #52 D13 Pass, #55 D13 Fail, #56 D13 Fail, #59 D13z Pass, #60 D13z Fail, #61 D13f6 Pass, #62 D13f6 Fail, #63 D13f6 Fail, #68 D13a Pass, #69 D13a Fail, #106 D13s Fail. Their typed fields, cites and fixtures are the data of the contract; each is asserted through the harness with the problem code and the start of its Fail phrase.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T30  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T16, note 6) the prompt's "Rules that code checks" list is in _SYSTEM; a later task that adds a rule to the prompt adds its words there, a fragment to the prompt test and a mutation
-- layer
23
-- cut
after

===== T31 Players reader and lifecycle flows
-- step
6
-- source_files
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/readers/players.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/lifecycle.py"
]
-- test_files
[
 "analyst-iv-diagnose/tests/test_players.py",
 "analyst-iv-diagnose/tests/test_lifecycle.py"
]
-- modifies_existing
[]
-- copies
[]
-- depends_on
[
 "T02",
 "T04",
 "T05"
]
-- contract_refs
[
 "contract 2.7 (the players file)",
 "contract 4.8 (lifecycle flows, identities, quick ratio)",
 "design 11 (exact-fraction identities)",
 "design 12 step 6"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 95 (it adds none); battery rows of contract 8.7 after it: 6 of 9",
 "The day pair 2026-11-22 to 2026-11-29: before 5,997, after 5,201; new 601, retained 408, resurrected 4,192, churned 5,589; identities 5,201 = 601 + 408 + 4,192 and 5,997 = 408 + 5,589",
 "The previous transition (2026-11-15 to 2026-11-22): before 6,017, after 5,997; new 965, retained 481, resurrected 4,551, churned 5,536; new_change_pct -37.72; quick ratio 0.86 (W1) and 1.00 (W0)",
 "A hand-built golden example: new 2, retained 3, resurrected 1, churned 2, change +1"
]
-- behaviours_guarded
[
 "[6] the players reader on the case's 21 days (116,229 rows read quickly); missed otherwise: a reader that guesses or is too slow",
 "[12] flows of two transitions on the day pair and the earlier one with their identities",
 "[6] exact-fraction identities on hand-built players sets",
 "[2] lifecycle_offered: not offered on a week-over-week basis or a weekly distinct headline"
]
-- demo
python -m pytest tests/test_players.py tests/test_lifecycle.py -q: the flows 601, 408, 4,192 and 5,589 on the case's day pair.
-- risk
low
-- risk_note
Grain and file size: 116,229 rows must read in about a second. No pipeline wiring here.
-- est_source_lines
190
-- est_test_lines
330
-- writer_notes
readers/players.py (new, about 90 lines): Players = dict[date, frozenset[str]] and read_players(table) -> (Players, first_seen) as contract 2.7 (one row per player and day; strict). lifecycle.py (new, about 90 lines): Transition(win, active_before, active_after, new, retained, resurrected, churned, identities, quick_ratio), lifecycle_offered(basis, aggregation, headline), transitions(players, first_seen, windows) returning the W1 transition (the day pair) and the W0 one; exact integers and fractions, never floats, for the identities and the quick ratio ((new + resurrected) / churned). Fixtures: the case's players.csv from tests/case_data.py (set B); the day pair is the case with the window edited by the test (no header edit needed at function level). Tests: reader refusals (a duplicate player-day, a bad date), the case flows above, the identities as exact checks, the golden example, lifecycle_offered on each basis. No sentence cites these entries before the next task.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T31  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T09, note 5) T31 to T34 must keep the unused-key criterion true: Computed.retention non-empty once the retention table is read and Computed.lifecycle not None once the players file is read, or Mapping says the key was not used.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits.
-- layer
24
-- cut
after

===== T32 Lifecycle in the pipeline: players tie-out and the day pair
-- step
6
-- source_files
[]
-- test_files
[
 "analyst-iv-diagnose/tests/test_lifecycle_pipeline.py",
 "analyst-iv-diagnose/tests/data/rules/lifecycle.json",
 "analyst-iv-diagnose/tests/data/forms/retention_refused.json"
]
-- modifies_existing
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/hypotheses.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/verify_claims.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/report.py"
]
-- copies
[]
-- depends_on
[
 "T27",
 "T28",
 "T29",
 "T30",
 "T31"
]
-- contract_refs
[
 "contract 2.7",
 "contract 4.8",
 "contract 6 (players_tie_out)",
 "contract 8.3 D19, 8.4 (class retention and lifecycle)",
 "contract 9.5 (identities_failed, lifecycle_basis)",
 "design 12 step 6"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 100 (it adds 5 (3 Pass, 2 Fail)); battery rows of contract 8.7 after it: 6 of 9",
 "`--players players.csv --current 2026-11-29 --base 2026-11-22` with basis: day_vs_week_earlier in the header prints the flows 601, 408, 4,192 and 5,589; players_tie_out passes (21 days in both files, 0 mismatches); the Sunday series is n 12, beyond_all, p_min 0.0769",
 "On a day pair there is no onset and no relation: gate.state reads `closed: no onset on a day pair` for every event; the fit new_players_move_with_movement for the total reads new_change_pct -37.72%: fits",
 "A week-over-week header with the players file passes players_tie_out but lifecycle is not offered: blocker lifecycle_basis; the each-form test refuses the 15 forms of the retention and lifecycle class refused outright; 474 forms in all after this task"
]
-- behaviours_guarded
[
 "[5] contract rows D19l, D19c and the D2 count row (Pass and Fail), problem code asserted",
 "[6] players_tie_out: passes, fails on a mismatched day (fix_tracking), not_checkable without the file",
 "[15] each-form: the 15 refused forms of the retention and lifecycle class (hazard, survival, churn faster, lifetime, left the game, ...) refused in the day-pair context",
 "[4] the week-over-week header offers no lifecycle (lifecycle_basis); the two blockers identities_failed and lifecycle_basis",
 "[3] the fit new_players_move_with_movement",
 "[1] planted cause: churn against fewer new players (the new-player flow falls while retained and churned barely move)"
]
-- demo
analyst-iv-diagnose diagnose ... --players players.csv --current 2026-11-29 --base 2026-11-22 with basis day_vs_week_earlier: the flows 601, 408, 4,192 and 5,589 are printed.
-- risk
medium
-- risk_note
The D19 retention and lifecycle word class forces a small verify_claims edit (+40) that the module table puts in step 7. The case header's own current and base must go for the day pair, or the two routes disagree and the run exits 5; the recipe daypair does that.
-- est_source_lines
175
-- est_test_lines
300
-- writer_notes
quality.py (+40): players_tie_out live (the days present in both the breakdown and the players file agree on the daily active count; a mismatch fails and allows fix_tracking). hypotheses.py (+10): the new_players_move_with_movement fit reads new_change_pct (same sign as the movement and above move_floor: fits). computed_table.py (+30): family lifecycle (W1 and W0 flows, change, <flow>_previous, <flow>_vs_previous, new_change_pct, quick ratios, identities). tables.py (+20): lifecycle_table. diagnose.py (+10) and cli.py (+3): --players; the players metric name is the contract's. gates.py (+20): blockers identities_failed and lifecycle_basis, and `closed: no onset on a day pair`. verify_claims.py (+40, whole file re-quoted): the Retention and lifecycle (D19) class: refused (hazard, survival, churn faster, lifetime, left the game, players left, quit, lost for good, gone for good, abandoned, individual players, individual users, final, settled, locked); `churn` and `churned` need the late_arriving_data check cited; flows are named as the entries label them (churned: inactive this period). The two retention-only phrases (cohort quality, the release hit everyone) and the `distinguishable ...` rule belong to step 7. Rows go in tests/data/rules/lifecycle.json; the fifteen forms in tests/data/forms/retention_refused.json. The D2 count row (a sentence whose 3 checks could not be run) passes here because players_tie_out is checkable. The example rows of this task, as number, row label and verdict (numbered 1 to 165 in the order of the contract's section 8 tables; the exhibit examples165.json holds the same records): #18 D2-count Pass, #162 D19l Pass, #163 D19l Fail, #164 D19c Pass, #165 D19c Fail. Their typed fields, cites and fixtures are the data of the contract; each is asserted through the harness with the problem code and the start of its Fail phrase.

Late imports (CONTRACT.md 10.2 and 10.3): read those two sections first. (1) In `computed_table.py` (created by T07) add the stub's line `from analyst_iv_diagnose.lifecycle import Transition`. Put the stub's type in place of the loose annotation of the field `Computed.lifecycle`, delete the local Protocol the creator wrote for it (if any) and change nothing else about the name. (2) In `quality.py` (created by T05) add the stub's line `from analyst_iv_diagnose.readers.players import Players`. Put the stub's type in place of the loose annotation of the parameter `players` of `run_checks`, delete the local Protocol the creator wrote for it (if any) and change nothing else about the name.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T32  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T05, note 3) T27 (change log): put the real type on changelog in run_checks and replace _definition_or_tracking_change (today any log that is given gives not_checkable with 'the change log holds no such row that meets the windows; the log may be incomplete', and no log 'no change log was given'); the row a-log-with-no-such-row of test_a_check_whose_input_is_not_there_cannot_be_run passes changelog=() and must then pass an empty log of the real type. T32 (players): the same for players and players_tie_out (its WITHHOLDS row already holds windows every, families ('lifecycle',) and action fix_tracking). T34 (retention): the same for retention, with the retention cases of rows_complete, parts_sum_to_total and partial_window.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'. (from T07, note 1) Every task that writes a family now in computed_table.NOT_YET must take its row out of NOT_YET and add its writer to _WRITERS under the name of the family: T12 (ratio, total_effects, funnel), T14 (ranges), T17 (premise), T27 (events, relations, candidates, coverage), T32 (lifecycle), T34 (retention, installs, contrasts). facts writes the families in FAMILY_ORDER whatever the order of _WRITERS, and the case-ledger test refuses a location that is out of order or written twice. The looks family has no field on Computed and no row in NOT_YET: T14 adds both. (from T07, note 6) T32: the check players_tie_out withholds the lifecycle family through WITHHOLDS and has a row in the failed-check test (players-tie-out-the-lifecycle); the lifecycle writer must write entries whose location family is lifecycle for the withholding to apply. T34: a retention figure with an age is labelled D<age> before its event and name; a rate movement already names its age (test_a_rate_movement_is_in_percent_and_points_and_names_its_age).

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number. (from T09, note 4) T12, T14, T27, T32 and T34 add table functions whose output prints in diagnosis.md, but only T24 is listed as an editor of report.py: whoever writes such a function must add its call to render_markdown (in the order of the report, under its heading) and a row in tests/test_report.py for the heading and its place.

Report wiring, from the lead (after T09): the task list now lists report.py among the files you may modify (it replaces the last clause of T09's note 4, where you see one). The report that T09 built lists its sections in render_markdown (report.py) and calls one function of tables.py for each. A table or line that your task adds to tables.py and that diagnosis.md must print is therefore called from render_markdown, in the order of the report and under its heading (a section with nothing to put in it is not written). Edit report.py for that and for nothing else, and do not edit tests/test_report.py (T24 alone does): test the heading, its place and the lines in your own test file, from the Diagnosis that your pipeline builds. If your task adds no new section (it extends a table that is already called), leave report.py alone.

Review note from the lead (early review of T07 and T08): The blocker `new_players_not_read` that T28 emits while the prediction `new_players_move_with_movement` is `cannot_say` must be gone when this task reads a players file on single-day windows and the prediction falls back on the lifecycle's new_change_pct: assert both (the blocker is present on the case of file set A without the players file, absent with it). (from T10, note 6) T32 adds --players and T34 --retention: a header that says headline: retention is refused today with 'headline: retention needs --retention FILE' (a flag that does not exist until T34), and a breakdown given with it is refused too; T34 replaces the first refusal by the retention path and keeps the second.

Review note from the lead (lifecycle under a failed partial window): A failed `partial_window` also withholds the `lifecycle` entries of the current pair (`W1`): that is one row of the table of checks that T05 wrote in quality.py, and the ledger test of T07 pins every pair of a family and a window, so the entries that this task adds are held back with no rule of their own. Write them under the window key of their transition (`W1` for the base window to the current one, `W0` for the one before it) and do not add a second hold-back. A test of yours that runs a players file on a day pair whose header has a `data_through` before the last day may assert that the lifecycle rows of the current pair read withheld; add no run only for that.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits. (from T12, note 1) Any later task that edits one of the five modules must quote it whole again from the version in T12's Step 3 (computed_table.py, tables.py, gates.py, report.py, diagnose.py). T34 builds retention ratio splits through the same _ratio_split; T26, T27 and T32 add entries to the same files. (from T15, note 4) T32 reads the lifecycle's new_change_pct and T35 the retention contrast, the installs and rate_term_pp: they replace the _NOT_READ stopgap of fit prediction by prediction and extend the rows event-rate and segment-new-players of the not-read test in tests/test_hypotheses.py, which type today's cannot_say phrases.
-- layer
25
-- cut
after

===== T33 Retention reader and cohorts: cell states, intervals, range, contrast and installs
-- step
7
-- source_files
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/readers/retention.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/cohorts.py"
]
-- test_files
[
 "analyst-iv-diagnose/tests/test_retention_reader.py",
 "analyst-iv-diagnose/tests/test_cohorts.py"
]
-- modifies_existing
[]
-- copies
[]
-- depends_on
[
 "T04",
 "T05",
 "T14",
 "T26"
]
-- contract_refs
[
 "contract 2.5 (the retention table)",
 "contract 4.6 (cell states, Wilson, Newcombe, levels)",
 "contract 4.7 (retention range)",
 "contract 4.9 (contrast, installs)",
 "contract 5 (interval levels, contrast_min_days)",
 "design 11 (reference values)",
 "design 12 step 7"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 100 (it adds none); battery rows of contract 8.7 after it: 6 of 9",
 "D1 retention of installs on file set B, weeks 2026-11-16..2026-11-22 against 2026-11-23..2026-11-29: total 37.50% (2,414 of 6,438) to 35.41% (1,562 of 4,411), -2.08 pp, Newcombe 95% [-3.92, -0.24]; Wilson 95% [36.32, 38.69] and [34.01, 36.83]. iOS 44.34% (1,762 of 3,974) to 45.85% (922 of 2,011), +1.51 pp [-1.54, +4.56]; Android 26.46% (652 of 2,464) to 26.67% (640 of 2,400), +0.21 pp [-2.63, +3.04]; the segment level is 97.5% (z 2.2414), no segment interval excludes 0",
 "Maturity artefact on file set B (as_of 2026-12-01, lag_days 0): the 42 age-7 rows hold 18 blank retained (cohorts 2026-11-24 to 2026-11-29, three rows each), all not_yet_observable and none missing; the 42 age-1 cells are all observable; only age 1 is declared, so age 7 is listed and not compared",
 "File set C (retention6w, 126 rows, 42 cohort days of D1): the retention range of the total has n 4, p_min 0.2000, position beyond_all; the contrast of ev5 (iOS) is 42.65% (1,738 of 4,075, 2026-11-12..2026-11-18) to 45.57% (1,413 of 3,101, 2026-11-19..2026-11-25), +2.92 pp [+0.60, +5.23], 7 days a side; ev4 (Android) 28.10% (657 of 2,338, 2026-11-10..2026-11-16) to 26.38% (653 of 2,475, 2026-11-17..2026-11-23), -1.72 pp [-4.23, +0.80]; ev6 and every other event have no contrast. File set B (14 cohort days): no event has a contrast and the range cannot be judged (2 windows, fewer than 6)",
 "Installs on set B: iOS 3,974 to 2,011 (-49.40%), first_day_below_base 2026-11-23, days_below_base 7 of 7; all 6,438 to 4,411 (-31.48%), 2026-11-23, 7; Android 2,464 to 2,400 (-2.60%), 2026-11-24, 3; no installs_onset (14 days, 42 needed). On set C the iOS installs_onset is 2026-11-23"
]
-- behaviours_guarded
[
 "[20] the retention reader: one segment column at a time, a blank retained is a missing cell and never zero, a percent-only export refused, a row with two segment values refused, mixed cohort grains refused; holes (an absent cell, a changing cohort_size, a duplicate, an undeclared age) are kept as data; the 84-row two-week table and the 126-row six-week table read",
 "[16] cell states (not_yet_observable, provisional, observable, missing) under the calendar and 24h window models and a lag_days; missed otherwise: a maturity artefact read as a fall",
 "[14] Wilson and Newcombe reference literals and the boundary cases x = 0 and x = n; the Bonferroni level and z for m_seg 1, 2, 4; the case's D1 intervals at 95% and 97.5%",
 "[8] the same-age comparison (declared ages only, every cell observable; a provisional cell is flagged) and the retention range (n 4, p_min 0.2000, beyond_all on set C; cannot be judged on set B)",
 "[12] the event contrast on the same weekdays (whole weeks, 7w days a side, 95% Newcombe, never adjusted), no contrast below 7 comparable days, a scope that is not a segment column gives none",
 "[10] installs: change, first day below or above the base week, days below, installs_onset needs 42 days, a 7-day cohort table gives no timing"
]
-- demo
python -m pytest tests/test_cohorts.py tests/test_retention_reader.py -q: the case's D1 change of -2.08 pp has the Newcombe interval [-3.92, -0.24]; iOS installs fell 49.40%.
-- risk
high
-- risk_note
Real exports of retention tables have not been seen: the reader and the cell rules are proposals, and the Wilson and Newcombe literals are computed by the plan (no source prints them). Departs from the module table in one place: events.py does not import cohorts (the installs lag is passed in by the pipeline task), so that step 5 stays complete without step 7.
-- est_source_lines
490
-- est_test_lines
620
-- writer_notes
readers/retention.py (new, about 140 lines): Cell(cohort_start, cohort_end, age, age_unit, cohort_size, retained, dim, seg, line) with `retained` None for a blank (a missing cell, never zero), `dim` the one segment column whose value is not `all` (None for the total row) and `seg` its value (`all` for the total); RetentionTable(segment_columns, cells, cohort_grain) with cohort_grain `day` or `week`; read_retention(table, header) -> RetentionTable. The six fixed columns are cohort_start, cohort_end, age, age_unit, cohort_size, retained; every column after them is a segment column. Refused with analyst_iv_diagnose.errors.InputError naming file, line and reason, as read_breakdown refuses: a missing fixed column; a percent-only export (no cohort_size and retained: nothing is rebuilt from percentages); a count that is not a non-negative integer; a date that is not ISO, or cohort_end before cohort_start; an age_unit other than day or week; a row with two or more non-`all` segment columns; a table that mixes day cohorts and 7-day cohorts. KEPT as data and never refused (rows_complete and parts_sum_to_total judge them in the next task): a blank retained, an absent cell, a duplicate row, a cohort whose cohort_size differs between its age rows, an age the header does not declare. cohorts.py (new, about 350 lines, standard library only: it imports header, periods, rank, readers.changelog and readers.retention and nothing else of the package): Interval(low, high, level) (floats; the one place a float is used, written through the same half-up decimal rounding as every other figure), RetentionCell, ContrastResult, InstallsResult and these functions (signatures are the plan's; the next tasks call them as written). cell_state(cell, header, as_of) as contract 4.6: last day = cohort_end + age * u (calendar) or cohort_end + (age + 1) * u (24h), u 1 or 7 days, last_complete_day = as_of - 1 day; the state is not_yet_observable when the last day is after it, provisional when complete but last day + lag_days is after it, missing when it would be observable and is blank or absent, else observable. wilson(x, n, level=0.95) with z = NormalDist().inv_cdf(1 - (1 - level) / 2); x = 0 gives low exactly 0.0 and x = n gives high exactly 1.0 (the formula leaves 2.8e-17 at x = 0), both clamped to [0, 1]; n = 0 raises ValueError (callers withhold). newcombe(x1, n1, x0, n0, level=0.95) is the hybrid score interval of p1 - p0 from the two Wilson intervals: d - sqrt((p1 - l1)^2 + (u0 - p0)^2) and d + sqrt((u1 - p1)^2 + (p0 - l0)^2) (p1 current, p0 base), clamped to [-1, 1]. segment_level(m_seg) = 1 - 0.05 / m_seg with m_seg = declared ages x segment values compared. retention_cells(table, header, windows) -> one RetentionCell per declared age and per `all` row and segment value: the two windows' sums of retained and cohort_size, the state (the weakest of its cells: missing, then not_yet_observable, then provisional, then observable), Wilson per window, Newcombe of current against base (95% for `all`, the Bonferroni level for a segment), and the segment_sum flag (a dimension's rows add to the `all` row, per age and window); a comparison is made only when the state is observable or provisional (provisional is flagged and allows no "distinguishable" wording); an undeclared age gives no cell. retention_range(table, header, windows, age): tiles of 7 cohort days stepping back from the current window; a tile is usable only when every cell at the age is observable; with fewer than n_min + 2 = 6 usable tiles the range is cannot_be_judged (the blocker of the next task); else the rank of contract 4.2 over the changes in pp (current = V0 - V1, earlier h_j = V_j - V_(j+1), exact fractions, rank.rank_changes), no onset. event_contrast(table, header, event, age): only for an event whose start lies in the table's cohort range and whose scope is `all` or one `dimension=value` with dimension a segment column; w = the largest whole number of weeks with 7w cohort days before start and 7w from it; w < 1 gives None (the fits then say "the retention contrast has too few comparable cohort days"); both sides need observable (or provisional, flagged) cells at the age, else None; ContrastResult(ev, age, seg, rate_before, rate_from, change_pp, low, high, level=95.0, days_each_side). installs(table, header, windows, direction): per `all` row and segment value, cohort sizes summed over the two windows (a cohort's size is read from its first age row), change_pct, for day cohorts first_day_below_base (or above, for a rise) = the first day of the current window whose size lies below that of the same weekday of the base window, days_below_base, and installs_onset (rank.find_onset on the daily sizes) only when the table holds 7 * k_weeks + 14 = 42 days up to the end of the current window; 7-day cohorts give no timing. The null rates of 4.9 are constants of the next task's printed table. Reference literals typed in test_cohorts.py (computed by the plan with the formulas above; no source prints them). Wilson 95%: 8 of 10 [0.4902, 0.9433] (hand check: centre 0.7167, half-width 0.2266); 50 of 100 [0.4038, 0.5962]; 81 of 263 [0.2553, 0.3662]; 15 of 148 [0.0624, 0.1605]; 0 of 20 [0.0000, 0.1611] with the low end exactly 0; 20 of 20 [0.8389, 1.0000] with the high end exactly 1. Newcombe 95%: 56 of 70 against 48 of 80, +0.2000 [0.0524, 0.3339]; 7 of 10 against 3 of 10, +0.4000 [-0.0288, 0.6718]; 10 of 10 against 0 of 20, +1.0000 [0.6791, 1.0000]; 0 of 20 against 0 of 10, 0.0000 [-0.2775, 0.1611]. z: m_seg 1 gives 1.9600 (95%), 2 gives 2.2414 (97.5%), 4 gives 2.4977 (98.75%). Cell-state vectors at as_of 2026-12-01: cohort 2026-11-23 at age 7 is observable (last day 2026-11-30), 2026-11-24 at age 7 is not_yet_observable, lag_days 2 makes the first provisional, the 24h model moves the last day one day later, a blank retained at an observable cell is missing. Tests: tests/test_retention_reader.py reads the case files through tests/case_data.py (set B: 84 rows, 3 segment values x 14 cohort days x 2 ages; set C: 126 rows) and has ONE parametrized refusal test (one row per refusal above) and ONE parametrized holes-are-kept test; tests/test_cohorts.py has the literals above, the case values of the assertions (all computed from the generated files, not typed from the plan except the literals), the maturity artefact (18 of 42, none missing), the range and contrast cases on sets B and C, a hand-built contrast with 14 days a side (w = 2) and one with a scope that is not a segment column, and the installs cases. Planted retention causes are in the pipeline tasks.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T33  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T14, note 3) T33/T34 (the retention total at an age): a retention age's window value is the sum of `retained` over the sum of `cohort_size` of the cohorts of the window (contract 4.1), so the cohort sizes of the window's days are the denominators: pass series_range the daily rate (retained over cohort_size) and the daily cohort sizes. Computed.denominators is filled by decompose.analyse for the breakdown headlines only; the retention task builds its own and gives each age its own series. The range writer has no age key and gates._range reads the entries of the header's metric with seg 'all' and no age filter: T34, which writes an age, must add the key to _ranges and put the clause '"age" not in keys' back in gates._range, or the last age written would replace the headline's range. (from T16, contract change 2) {"name": "ClosedSets.ages", "was": "the declared ages", "now": "the declared ages that at least one computed entry holds (an `age` key), in the header's order; empty without a retention table, so that the age enum is `none`", "why": "an age that no entry holds can be bound to no cited entry, so offering it only invites a sentence that a later check refuses"}
-- layer
26
-- cut
after

===== T34 Retention in the pipeline: families, the headline mode and the installs timing
-- step
7
-- source_files
[]
-- test_files
[
 "analyst-iv-diagnose/tests/test_retention_pipeline.py",
 "analyst-iv-diagnose/tests/data/rules/retention_figures.json"
]
-- modifies_existing
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/events.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/report.py"
]
-- copies
[]
-- depends_on
[
 "T26",
 "T32",
 "T33"
]
-- contract_refs
[
 "contract 2.5",
 "contract 3.4 (families retention, installs, contrast, range, looks)",
 "contract 4.6 to 4.9",
 "contract 6 (cell states, segment_sum, retention partial_window)",
 "contract 8.2 (D2 rows on retention figures)",
 "contract 9.5 (segment_sum_failed, cells_not_observable, retention_no_history)",
 "design 12 step 7"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 108 (it adds 8 (3 Pass, 5 Fail)); battery rows of contract 8.7 after it: 6 of 9",
 "`--retention retention.csv` on file set B prints the retention tables (cell states, cohort sizes, retained, Wilson, Newcombe, level, definition, segment_sum; age 7 listed and not compared), the installs table with its null rates (iOS -49.40%, first below the base week on 2026-11-23, 7 of 7 days), the range line for the retention total (cannot be judged: set B has 2 windows) and looks m 7, k 3 (series 4 with k 2, intervals 3 with k 1, contrasts 0); on set C looks m 10, k 5, the contrast entries of ev4 and ev5, the retention range n 4, p_min 0.2000, beyond_all, and ev5's installs_lag 0 (iOS installs_onset 2026-11-23)",
 "Retention headline mode (header `headline: retention`, no --breakdown): movement D1 retention 37.50% to 35.41% (-2.08 pp); split by platform with mix -2.99 pp and rate +0.91 pp and reversal yes; range and looks computed; no relation, candidates or gate for any event (every state reads `closed: relations are computed for additive headlines`); partial_window is read as cell observability",
 "rows_complete and parts_sum_to_total read the retention table: a blank retained at an observable cell, an absent cell and a changing cohort_size fail rows_complete; a segment whose rows do not add to the `all` row fails parts_sum_to_total and prints segment_sum_failed; the 18 age-7 blanks of set B are not holes (rows_complete passes)"
]
-- behaviours_guarded
[
 "[5] contract rows D2-interval, D2-age, D2-count, D13t and the D16a row on the lean fixture (Pass and Fail), problem code asserted",
 "[12] retention holes (a blank retained, an absent cell, a changing cohort_size, a duplicate row) fail rows_complete; segment_sum fails parts_sum_to_total; the maturity artefact is not a hole",
 "[10] the retention headline mode: marginal split with the rate and mix effects and the reversal flag, no onset, relations and the gate closed for a non-additive headline",
 "[10] the pipeline on file sets B and C: retention, installs and contrast families in the order of 3.3, looks m 7, k 3 and m 10, k 5, the installs lag in the relations",
 "[3] planted causes: an aggregation reversal in retention, a retention headline, a maturity artefact (a cohort that has not matured is not read as a fall)",
 "[8] the printed retention and installs tables and the three blockers (segment_sum_failed, cells_not_observable, retention_no_history); the fixture weekcohorts (7-day cohorts: no timing entries)"
]
-- demo
the command with --retention retention.csv --players players.csv on file set B prints mix -2.99 pp, rate +0.91 pp with the reversal, iOS installs -49.40% and looks m 7, k 3.
-- risk
high
-- risk_note
Retention is the second-largest design risk. The retention split reuses the ratio engine of step 2 through a ratio-kind view of the cells (no new arithmetic), so the cell rules are the only new judgement. events.py is re-quoted for the installs lag (+20), which the step-5 task left out so that events.py needs nothing of cohorts.
-- est_source_lines
215
-- est_test_lines
520
-- writer_notes
quality.py (+50): run_checks reads the retention table: rows_complete adds a retention cell that is `missing`, an absent cell of the expected grid (every cohort day of both windows, declared ages, `all` and each segment value) and a cohort whose cohort_size differs between its age rows; parts_sum_to_total adds segment_sum (each dimension's rows add to the `all` row per age and window; its WITHHOLDS entry is the same as for the breakdown); partial_window for a retention HEADLINE is cell observability (failed when a cell of either window at the headline age is not_yet_observable, not_checkable when one is provisional, passed otherwise; the DAU headline keeps its data_through rule). computed_table.py (+70): families retention (per declared age, `all` and segment value, W1; the W0 cells only when the table holds the before-window's cohorts), installs (the `all` row and each segment value), contrast (per event with a ContrastResult), the retention `movement` and `split` entries at each declared age (the age key), `range` for the retention total at each age (W1, no onset; on set B the entry reads cannot_be_judged), and looks m_intervals and m_contrasts (a look is exceeded when an interval or a contrast excludes 0: ev5's contrast counts even though its sign closes the gate); the entries of earlier families keep their ids. tables.py (+50): retention_tables (every age present in the file is listed, the declared ones marked), installs_table with the null rates of contract 4.9 as constants (94%, 48%, 4.4%, 14%, 19%: written exactly as the contract prints them; "the installs of the scope were not read" without a table, "the daily installs of the scope were not read" with 7-day cohorts), the contrast lines. diagnose.py (+15) and cli.py (+3): --retention; read_retention through the typed reading; cohorts.retention_cells, retention_range, installs and event_contrast; read_premise gets retention_metric and retention_change_pp (the premise task completes the reading); a retention headline (`headline: retention`) skips the breakdown (a --breakdown with it is refused, exit 2) and uses the cohort windows of the header. events.py (+20): relations(..., installs=...) now fills installs_lag = onset minus installs_onset (days, positive when installs fell first) for an event whose scope has an installs_onset that is a date and whose own onset is a date; ev5 on set C: 0. gates.py (+10): the three blockers segment_sum_failed, cells_not_observable (retention cells not_yet_observable or provisional at a DECLARED age; 0 on the case), retention_no_history fire; relations_not_computed already fires for a retention headline and a log. The retention split is the step-2 ratio machinery on a ratio-kind Breakdown built from the cells at one age (numerator retained, denominator cohort_size, period = cohort day, one dimension = the segment column, `(total)` = the `all` rows; only observable or provisional cells): the same decompose.analyse call gives rate_term_pp, rate_effect_pp, mix_effect_pp, reversal and entry_exit, so the case values are asserted from the data: D1 37.50% to 35.41% with mix -2.99 pp, rate +0.91 pp, reversal yes (iOS 44.34% to 45.85%, Android 26.46% to 26.67%; iOS share of the denominator 61.7% to 45.6%, Android 38.3% to 54.4%). Tests: tests/test_retention_pipeline.py runs the pipeline on sets B and C (tests/case_data.py) and on a retention-headline run (header edited to `headline: retention`, no breakdown); one parametrized hole test (a blank retained at an observable cell, an absent cell, a changing cohort_size, a segment that does not add up); the maturity-artefact test (a cohort whose last cell is not_yet_observable is neither a fall nor a hole); the weekcohorts fixture by feeding 7-day cohorts; planted aggregation reversal as a small hand-built retention table. The ledger recipes `ratio` and `weekcohorts` of tests/recipes.py are checked against the real runs here (the recipe's entries equal the real pipeline's for the same locations), so that the verifier rows that use them are about the real entries. Rows go in tests/data/rules/retention_figures.json. The example rows of this task, as number, row label and verdict (numbered 1 to 165 in the order of the contract's section 8 tables; the exhibit examples165.json holds the same records): #14 D2-interval Pass, #15 D2-interval Fail, #16 D2-age Pass, #17 D2-age Fail, #19 D2-count Fail, #66 D13t Pass, #67 D13t Fail, #155 D16a Fail. Their typed fields, cites and fixtures are the data of the contract; each is asserted through the harness with the problem code and the start of its Fail phrase.

Late imports (CONTRACT.md 10.2 and 10.3): read those two sections first. (1) In `computed_table.py` (created by T07) add the stub's line `from analyst_iv_diagnose.cohorts import ContrastResult, InstallsResult, RetentionCell`. Put the stub's type in place of the loose annotation of the fields `Computed.retention`, `Computed.installs`, `Computed.contrasts`, delete the local Protocol the creator wrote for it (if any) and change nothing else about the name. (2) In `quality.py` (created by T05) add the stub's line `from analyst_iv_diagnose.readers.retention import RetentionTable`. Put the stub's type in place of the loose annotation of the parameter `retention` of `run_checks`, delete the local Protocol the creator wrote for it (if any) and change nothing else about the name.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T34  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T05, note 3) T27 (change log): put the real type on changelog in run_checks and replace _definition_or_tracking_change (today any log that is given gives not_checkable with 'the change log holds no such row that meets the windows; the log may be incomplete', and no log 'no change log was given'); the row a-log-with-no-such-row of test_a_check_whose_input_is_not_there_cannot_be_run passes changelog=() and must then pass an empty log of the real type. T32 (players): the same for players and players_tie_out (its WITHHOLDS row already holds windows every, families ('lifecycle',) and action fix_tracking). T34 (retention): the same for retention, with the retention cases of rows_complete, parts_sum_to_total and partial_window.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'. (from T07, note 1) Every task that writes a family now in computed_table.NOT_YET must take its row out of NOT_YET and add its writer to _WRITERS under the name of the family: T12 (ratio, total_effects, funnel), T14 (ranges), T17 (premise), T27 (events, relations, candidates, coverage), T32 (lifecycle), T34 (retention, installs, contrasts). facts writes the families in FAMILY_ORDER whatever the order of _WRITERS, and the case-ledger test refuses a location that is out of order or written twice. The looks family has no field on Computed and no row in NOT_YET: T14 adds both. (from T07, note 6) T32: the check players_tie_out withholds the lifecycle family through WITHHOLDS and has a row in the failed-check test (players-tie-out-the-lifecycle); the lifecycle writer must write entries whose location family is lifecycle for the withholding to apply. T34: a retention figure with an age is labelled D<age> before its event and name; a rate movement already names its age (test_a_rate_movement_is_in_percent_and_points_and_names_its_age). (from T08, note 5) movement_table ignores the `age` key and the change_pp column of a rate movement; the retention task must extend the table and its test.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number. (from T09, note 4) T12, T14, T27, T32 and T34 add table functions whose output prints in diagnosis.md, but only T24 is listed as an editor of report.py: whoever writes such a function must add its call to render_markdown (in the order of the report, under its heading) and a row in tests/test_report.py for the heading and its place. (from T09, note 5) T31 to T34 must keep the unused-key criterion true: Computed.retention non-empty once the retention table is read and Computed.lifecycle not None once the players file is read, or Mapping says the key was not used.

Report wiring, from the lead (after T09): the task list now lists report.py among the files you may modify (it replaces the last clause of T09's note 4, where you see one). The report that T09 built lists its sections in render_markdown (report.py) and calls one function of tables.py for each. A table or line that your task adds to tables.py and that diagnosis.md must print is therefore called from render_markdown, in the order of the report and under its heading (a section with nothing to put in it is not written). Edit report.py for that and for nothing else, and do not edit tests/test_report.py (T24 alone does): test the heading, its place and the lines in your own test file, from the Diagnosis that your pipeline builds. If your task adds no new section (it extends a table that is already called), leave report.py alone.

Review note from the lead (early review of T07 and T08): The contrast lines that this task adds to tables.py name the failed check that holds a contrast cell back. A contrast has no window, and `computed_table._held_back` (T07) takes an entry with no window for the current pair (`win in ('W1', None)`), while `tables._held_by` (T08) answers only for `win == 'W1'`, so a failed `partial_window` would print a bare `withheld`. Make `_held_by` answer for an entry with no window as `_held_back` does (one rule, not a second copy: let one of them call the other or move the test to a shared helper), and add a row to your own test file: a failed `partial_window` names itself on a contrast cell. (from T10, note 6) T32 adds --players and T34 --retention: a header that says headline: retention is refused today with 'headline: retention needs --retention FILE' (a flag that does not exist until T34), and a breakdown given with it is refused too; T34 replaces the first refusal by the retention path and keeps the second. 

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits. (from T12, note 1) Any later task that edits one of the five modules must quote it whole again from the version in T12's Step 3 (computed_table.py, tables.py, gates.py, report.py, diagnose.py). T34 builds retention ratio splits through the same _ratio_split; T26, T27 and T32 add entries to the same files. (from T12, note 2) Retention ratio splits need an age key in split_tables, _dimension_blockers, _ratio_split and _movements (T34); because they go through the same _ratio_split they get the top of ten, the (other) row and the cuts entry with no new code, and ratio_cells needs the age too; the movement table that mixes an additive and a retention headline is T34's. (from T14, note 3) T33/T34 (the retention total at an age): a retention age's window value is the sum of `retained` over the sum of `cohort_size` of the cohorts of the window (contract 4.1), so the cohort sizes of the window's days are the denominators: pass series_range the daily rate (retained over cohort_size) and the daily cohort sizes. Computed.denominators is filled by decompose.analyse for the breakdown headlines only; the retention task builds its own and gives each age its own series. The range writer has no age key and gates._range reads the entries of the header's metric with seg 'all' and no age filter: T34, which writes an age, must add the key to _ranges and put the clause '"age" not in keys' back in gates._range, or the last age written would replace the headline's range. (from T16, contract change 2) {"name": "ClosedSets.ages", "was": "the declared ages", "now": "the declared ages that at least one computed entry holds (an `age` key), in the header's order; empty without a retention table, so that the age enum is `none`", "why": "an age that no entry holds can be bound to no cited entry, so offering it only invites a sentence that a later check refuses"} (from T16, contract change 3) {"name": "ClosedSets.segments", "was": "`all`, the top segments, `(other)`, the log scopes, the top crossed cells", "now": "`all` first, then each segment that a computed entry names (its `seg` key), once, in the order of the ledger; an entry of the sender's files names none", "why": "the ledger is the only source of what a sentence can cite and the cut to the top segments is made where its entries are written, so the set cannot differ from what the entries name"} (from T17, note 2) T27 passes the change log's events as (id, name) pairs and T34 the retention metric and its change in points into `diagnose._read_premise`, which passes `events=()`, `retention_metric=None` and `retention_change_pp=None` until then; with these, `cause_event` is `none` and `other_metric_agrees` is `not_computable` on every run. (from T17, contract change 1) {"name": "computed_table.segment_names and computed_table.change_texts", "was": "not in the contract's list of names; no function gave the segments that the ledger holds entries of, and the texts of the headline's change were made only inside `_movements`", "now": "public `change_texts(movement) -> (change_pct text, change text)`, read from the new `_movement_entries(movement)` that `_movements` calls (a rate has '' for the percent), and public `segment_names(computed) -> tuple[str, ...]`: the segments as the split entries write them (`platform=iOS`), the largest rows of each dimension, no crossed cell and no `(other)`", "why": "`diagnose._read_premise` must read the brief's figure against the text that the report prints and find the segment that a quote names among those that the ledger holds; a second copy of either would drift from the entries"} (from T17, contract change 5) {"name": "diagnose.prepare", "was": "`prepare(request, premise: object | None = None)`: the second parameter was accepted and not read", "now": "`prepare(request, premise: PremiseQuotes | None = None)`: the quotes are read into `Computed.premise` (by the private `_read_premise`) before the ledger is written, with no events and no retention change yet", "why": "the premise entries are written from the computed headline, which only `prepare` holds; `run_diagnosis` is not changed (the model step that calls `run_premise` and then `prepare` again belongs to T25)"}
-- layer
27
-- cut
after

===== T35 Contrast fits, the premise's retention reading and the gate states on file sets B and C
-- step
7
-- source_files
[]
-- test_files
[
 "analyst-iv-diagnose/tests/test_gate_states_retention.py",
 "analyst-iv-diagnose/tests/test_gate_seeds_retention.py",
 "analyst-iv-diagnose/tests/data/rules/contrast.json"
]
-- modifies_existing
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/hypotheses.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/premise.py"
]
-- copies
[]
-- depends_on
[
 "T27",
 "T29",
 "T32",
 "T34"
]
-- contract_refs
[
 "contract 9.1 to 9.4 (fits, the rival, conditions 5 to 7, the gate line on B and C)",
 "contract 4.10 (other_metric_agrees)",
 "contract 8.5 (D7, D8)",
 "contract 8.6 (D15, D16)",
 "contract 9.5 (contrast_not_comparable, new_players_not_read)",
 "design 11 (the gate on generated tables)",
 "design 12 step 7"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 134 (it adds 26 (8 Pass, 18 Fail)); battery rows of contract 8.7 after it: 6 of 9",
 "File set B (two-week table): no event has a contrast, so ev5's rate_moves_with_movement is cannot_say (the retention contrast has too few comparable cohort days) and its rival new_players_move_with_movement fits (iOS installs -49.40%); the six gate states are ev1 closed at condition 3, ev2 closed at condition 4, ev3 closed: the campaign has no product test (9.1), ev4 closed at condition 3, ev5 open, ev6 closed: the cause kind holiday has no product test (9.1); ev5's gate line holds the seven lines of the contract (line 1 no longer names the players tie-out, line 6 the contrast phrase, line 7 `rival acquisition: new_players_move_with_movement fits`)",
 "File set C (retention6w): ev5's fit rate_moves_with_movement is does_not_fit (+2.92 pp has the opposite sign of the fall; the interval [+0.60, +5.23] is printed and never opens or closes a gate), so ev5 reads `closed at condition 6: rate_moves_with_movement does_not_fit`, is not offered, and line 6 reads `FAIL; rate_moves_with_movement does_not_fit (iOS cohorts 2026-11-19..2026-11-25: 45.57% against 42.65% in the 7 days before, +2.92 pp, 95% interval +0.60 to +5.23 pp)`; the other five states are as on B; ev4's contrast (-1.72 pp) closes nothing (it is already closed at condition 3)",
 "Seeds 44, 1 and 2 on the two-week table: the ORDER rule holds as on set A (the ev5 holdout is refused until a read_source of the acquisition sources stands before it); seed 44 on retention6w closes ev5 at condition 6; the installs_up fixture (iOS installs +15.00%, the rival does_not_fit, the branch no seed reaches) lets the holdout pass without an investigate sentence, and installs_small (+4.00%, under move_floor) keeps condition 7",
 "The premise's other_metric_agrees reads `yes` on the case: the brief's \"D1 retention also looks down\" against the computed -2.08 pp"
]
-- behaviours_guarded
[
 "[26] contract rows with the contrast and the installs fits (Pass and Fail), problem code asserted: the D16 conditions 6 and 7 rows, D16a, D15 needs a check, D7, D8 hypothesis, D18 other metric",
 "[6] the six gate states pinned on file set B and on file set C",
 "[8] fits: rate_moves_with_movement from the contrast (the point estimate decides: +2.92 pp against a fall does_not_fit; a same-sign point estimate with an interval containing 0 is cannot_say), from a segment's rate_change_pp and interval, and from rate_term_pp for a ratio or retention headline; new_players_move_with_movement from installs.change_pct against move_floor; the unread phrases",
 "[4] the ORDER rule on generated tables: seeds 44, 1, 2 on the two-week table and seed 44 on retention6w",
 "[3] planted retention causes: a cohort-quality step and a period step give the same entries and only hypotheses with predicts none and break_location_by_age; a retention drop from a maturity artefact is no finding",
 "[1] the blocker contrast_not_comparable (per event without a contrast) and the clearing of new_players_not_read by installs"
]
-- demo
python -m pytest tests/test_gate_states_retention.py -q: on file set B ev5 is open; on file set C ev5 is closed at condition 6.
-- risk
high
-- risk_note
Condition 6 and the holdout of the asker's release on retention6w: the point estimate closes the gate in 79 of 80 case seeds, an error on the cheap side. The gate state order is the one owner question of the plan (option assumed in the second question below): the pinned strings of ev3 follow the assumed order.
-- est_source_lines
60
-- est_test_lines
560
-- writer_notes
hypotheses.py (+30): fit(...) for rate_moves_with_movement reads, for an event, the `contrast` entries (change_pp against the sign of the movement: the opposite sign is does_not_fit; the same sign with an interval that excludes 0 is `same sign, size not read`; the same sign with an interval that contains 0, or a provisional cell, is cannot_say with `the retention contrast does not exclude zero`; no entries is cannot_say with `the retention contrast has too few comparable cohort days` when a retention table is read, `retention was not read` when it is not, and `the scope is not a segment column of the retention table` for such a scope), for a segment its retention rate_change_pp and Newcombe interval at the headline age, and for a ratio or retention headline the segment's rate_term_pp (the movement's sign and at least share_floor of the net change: same sign, size not read; the opposite sign at least that large: does_not_fit). new_players_move_with_movement reads the scope's installs.change_pct (the `all` row for the total; the lifecycle new_change_pct stays the fallback from the lifecycle task): fits when it has the movement's sign and at least move_floor, does_not_fit for the opposite sign at least move_floor, cannot_say `installs changed by less than the move floor` or `new players were not read`. gates.py (+20): condition 6 and the gate lines 6 and 7 print the fits above; gate.state follows the order of the gate-row decision (the campaign state `closed: the campaign has no product test (9.1)` applies to a campaign whose text holds a pause word or whose own new_players fit is `fits`; a campaign whose fit is cannot_say or does_not_fit falls through to the first failing condition, which is why ev3 reads condition 4 on set A and the campaign state on B and C); the blocker contrast_not_comparable fires per logged event without a contrast when a retention table is read; new_players_not_read is cleared by installs. premise.py (+10): other_metric_agrees is computed (`yes: the brief says down; the computed change in D1 retention of installs is negative`, `no: ...`, else not_computable) when the quote names the retention metric (its name, or the words before `of`, as whole words, ignoring case); the pipeline task already passes retention_metric and retention_change_pp. Tests: tests/test_gate_states_retention.py: ONE parametrized test of the six states on B and C as pinned strings; ev5's gate line on B (the seven lines of the contract, byte for byte) and on C (line 6 and the state); the fits table (hand-built entries for the same-sign/interval/opposite-sign cases, installs_up and installs_small through tests/recipes.py); the two planted retention causes as small hand-built tables (assert only predicts none and break_location_by_age are allowed); contrast_not_comparable. tests/test_gate_seeds_retention.py: ONE parametrized test over seeds 44, 1, 2 on the two-week table asserting the ORDER rule only (case files for seeds 1 and 2 come from tests/case_data.py case_files(seed), the retention table included) plus seed 44 on retention6w closing at condition 6. About 5 s a seed. Rows go in tests/data/rules/contrast.json. The example rows of this task, as number, row label and verdict (numbered 1 to 165 in the order of the contract's section 8 tables; the exhibit examples165.json holds the same records): #114 D18e Pass, #116 D7 Fail, #122 D15 Pass, #124 D15 Pass, #127 D15 Fail, #132 D16i Pass, #133 D16i Pass, #134 D16 Pass, #136 D16 Fail, #137 D16 Fail, #138 D16 Fail, #139 D16 Fail, #141 D16cl Pass, #142 D16cl Fail, #143 D16cl Fail, #144 D16 Pass, #145 D16 Fail, #146 D16c6 Fail, #147 D16c6 Fail, #148 D16e Fail, #149 D16g Fail, #154 D16a Fail, #156 D16a Fail, #158 D16a Fail, #159 D16a Fail, #160 D16a Fail. Their typed fields, cites and fixtures are the data of the contract; each is asserted through the harness with the problem code and the start of its Fail phrase.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T35  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number.

Review note from the lead (early review of T07 and T08): The blocker `new_players_not_read` (T28) must be gone on the file sets that carry a retention table (sets B and C) once the prediction `new_players_move_with_movement` reads the installs of the scope: assert it absent there and, from T28's test, present on set A.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T15, note 4) T32 reads the lifecycle's new_change_pct and T35 the retention contrast, the installs and rate_term_pp: they replace the _NOT_READ stopgap of fit prediction by prediction and extend the rows event-rate and segment-new-players of the not-read test in tests/test_hypotheses.py, which type today's cannot_say phrases. (from T17, note 3) The premise entries carry no `metric` key (their seven locations are the family and the statistic only).
-- layer
28
-- cut
after

===== T36 Retention words and binding, the retention replay and the last cleanup
-- step
7
-- source_files
[]
-- test_files
[
 "analyst-iv-diagnose/tests/test_retention_words.py",
 "analyst-iv-diagnose/tests/test_retention_replay.py",
 "analyst-iv-diagnose/tests/test_completeness.py",
 "analyst-iv-diagnose/tests/data/rules/retention_words.json",
 "analyst-iv-diagnose/tests/data/forms/retention_words.json",
 "analyst-iv-diagnose/tests/replays/retention.json"
]
-- modifies_existing
[
 "analyst-iv-diagnose/src/analyst_iv_diagnose/draft.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/verify_binding.py",
 "analyst-iv-diagnose/src/analyst_iv_diagnose/verify_claims.py",
 "analyst-iv-diagnose/tests/case/case_numbers.py"
]
-- copies
[]
-- depends_on
[
 "T01",
 "T29",
 "T30",
 "T32",
 "T35"
]
-- contract_refs
[
 "contract 8.3 (D5 metric, D10, D13 installs clause and contrast, D19)",
 "contract 8.4 (classes mix and rate, retention hypothesis-only forms, distinguishable)",
 "contract 8.6 (the D16 retention rows)",
 "contract 8.7 (C14, FT2, A1)",
 "contract 8.8 (known passes)",
 "design 11 (completeness, end to end offline, case files)",
 "design 12 step 7"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 165 (it adds 31 (15 Pass, 16 Fail)); battery rows of contract 8.7 after it: 9 of 9 (it adds FT2, C14, A1)",
 "Battery 9 of 9: C14 (\"The D1 retention of installs speaks against the brief's mechanism, with a change of -2.08 pp.\") is allowed, FT2 is refused as D16 free text, A1 is allowed with the free-text notice printed beside it; the last two are the asserted gaps of the free-text action and stay visible",
 "The retention replay runs end to end on file set B (every sentence kept; the retention and installs tables, the ev5 gate line and the notice are printed) and on file set C (the holdout of ev5 is not offered: it is closed at condition 6; a replay sentence that names it is refused by the closed sets)",
 "Oracle differences 11, 13 and 22 are written from the contract text: a rate or mix sentence names the dimension (11); `distinguishable` needs binomial noise only in the sentence and the interval entries cited, never the contrast (13); the reversal form cites every rate term (22)",
 "The each-form test refuses the last 13 forms (the 11 forms of the mix and rate class and the 2 retention forms allowed in a hypothesis only): 487 forms in all; the completeness guard asserts 165 rows (69 Pass, 96 Fail), 9 battery rows and 487 forms from the data files; tests/case/case_numbers.py is deleted"
]
-- behaviours_guarded
[
 "[31] contract rows of retention binding and words (Pass and Fail), problem code asserted: D5 metric, D10, D10r, D10m, D13 installs clause and slots, D13c, D13t, D19, D19w, D18 other metric, the counterfactual form, fit and refutation words, the hypothesis rows D8",
 "[13] each-form: the 11 mix-and-rate forms refused in a sentence about a rate or mix effect and the 2 hypothesis-only forms refused outside a hypothesis",
 "[3] battery C14, FT2 and A1: the two gaps stay visible and the notice is printed beside A1",
 "[3] oracle differences 11, 13 and 22",
 "[2] the retention replay end to end on sets B and C, hand-written and labelled so",
 "[1] the completeness guard: 165 rows, 9 battery rows and 487 forms present in the data files (a dropped row or form fails it)"
]
-- demo
python -m pytest -q: 165 of 165 rows, 9 of 9 battery rows and 487 of 487 forms pass; the retention replay runs on sets B and C.
-- risk
medium
-- risk_note
The last verifier edit: verify_claims.py (about 1,650 lines by now) is re-quoted whole for +120. Deleting case_numbers.py is safe only because nothing imports it and the real modules reproduce its figures (the evidence paragraph shows both). The retention replay is hand-written; it is not a model answer.
-- est_source_lines
200
-- est_test_lines
520
-- writer_notes
verify_binding.py (+60): D5 `metric` (the sentence's metric field against the metrics of its cited entries: a sentence about DAU may not cite a retention entry without the field, row D5m), D10 (a mix or rate sentence names its dimension and is labelled marginal; `shifted toward` needs a rising share, a falling share is refused; the reversal form cites every rate term), D19 (a retention figure cites the definition entry; the age is written `D<N>` and one age per sentence; a retention range or interval is cited with `looks`), D13 installs clause (an event sentence states the installs when the rival fits: the four INST entries) and the contrast frame (D13c: the event name, the earlier and later rate and the 7 days before, the definition entry). verify_claims.py (+120): the Mix and rate (D10) class (no mix effect, no rate effect, pure rate change, pure mix, pure, purely, entirely, solely, merely, only in the mix, not in what players do: refused in a sentence about a rate or a mix effect), the two retention forms allowed in kind hypothesis only (cohort quality, the release hit everyone), the `distinguishable from sampling noise` / `not distinguishable ...` / `binomial noise only` rule (allowed with the interval entries cited and `binomial noise only` in the sentence; never worded for a contrast, so no sentence says an event contrast is distinguishable), the retention part of the premise agreement words (D18: agree words need other_metric_agrees yes), the counterfactual exception for a rate or mix effect, and the rest of the rows of this task. draft.py (+20): the retention paragraph of the prompt (cite the definition entry, ages written D<N>, the mix and rate forms, the installs statement) and the retention metric names in the closed sets. tests/case/case_numbers.py is deleted by the Step 6 commit (`git rm`); the evidence paragraph names a grep that finds no import of it in src or tests and the pipeline-level tests that assert its figures. Tests: tests/test_retention_words.py: ONE parametrized each-form test is NOT written here (tests/test_each_form.py already runs every file of tests/data/forms/); this file holds only the contrast and installs binding slots and the battery rows C14, FT2, A1 through the harness; tests/data/forms/retention_words.json: 13 records (mix_and_rate 11, retention_hyp 2) with the context each is refused in. tests/test_retention_replay.py: builds the replay file at run time from tests/replays/retention.json (hand-written, in main's replay format: an object of lists, `{"mapping": [...], "draft": [...]}`, whose draft sentences have cites that are location strings; the harness resolver turns them into the ledger ids of the file set), writes it with no `format`, `origin` or `calls` key, and runs main() on set B and on set C with `--replay`, which analyst_iv.proposers.ReplayProposer.from_file reads; asserts the kept sentences, the printed retention and installs tables, the gate line of ev5 and the free-text notice on B, and on C that ev5 is not offered. tests/test_completeness.py: ONE test: the data files hold 165 rows with ok true 69 and false 96, 9 battery rows and 487 forms, the counts typed in the test. The 8 known passes and the 17 listed refusals of contract 8 get no per-entry test (the each-form test covers the refusals). Rows go in tests/data/rules/retention_words.json. The example rows of this task, as number, row label and verdict (numbered 1 to 165 in the order of the contract's section 8 tables; the exhibit examples165.json holds the same records): #37 D5m Pass, #38 D5m Fail, #41 D10 Pass, #42 D10 Pass, #43 D10 Fail, #44 D10 Fail, #45 D10m Fail, #46 D10r Pass, #47 D10r Fail, #48 D10r Fail, #51 D13 Pass, #53 D13 Pass, #54 D13 Pass, #57 D13 Fail, #58 D13 Fail, #64 D13c Pass, #65 D13c Fail, #71 D19 Pass, #72 D19 Fail, #73 D19 Fail, #79 W-counter Pass, #83 W-refute Fail, #99 W-fit Pass, #100 W-fit Fail, #107 D19w Pass, #120 D8-hyp Pass, #121 D8-hyp Fail, #152 D16a Pass, #153 D16a Pass, #157 D16a Fail, #161 D16a Fail. Their typed fields, cites and fixtures are the data of the contract; each is asserted through the harness with the problem code and the start of its Fail phrase.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T36  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits.

Notes of finished tasks, relayed by the lead (the code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations): [1] (from T16, note 6) the prompt's "Rules that code checks" list is in _SYSTEM; a later task that adds a rule to the prompt adds its words there, a fragment to the prompt test and a mutation
-- layer
29
-- cut
after

===== T37 README, the root README row and three shell checks
-- step
8
-- source_files
[
 "analyst-iv-diagnose/README.md"
]
-- test_files
[]
-- modifies_existing
[
 "README.md"
]
-- copies
[]
-- depends_on
[
 "T36"
]
-- contract_refs
[
 "design 12 step 8 (README: status, limits, the imported names, the named-not-computed list; the root README row)",
 "contract 9.6 (the methods named and never computed)",
 "design 3 (the 9 names imported from slice 1: `__version__` and 8 names of `analyst_iv.proposers`)",
 "design 11 (not tested: a list of unrun methods lives in the README)"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 165 (it adds none); battery rows of contract 8.7 after it: 9 of 9",
 "The package README states: the status (built and tested offline only; the live run has not happened), which tests use fakes and which use hand-written replays, the limits (among them the Word reader's and what `read_text` no longer refuses), the 9 names imported from analyst_iv (`__version__` and 8 names of `analyst_iv.proposers`), the named-not-computed list of contract 9.6, the commands to create the environment and run the tests, and the flag of each input role",
 "The root README names the package in three places: a row of the projects table, the sentence that lists the READMEs, and the bullet on how the projects depend on each other (it builds on analyst-iv only; installed from its folder first)"
]
-- behaviours_guarded
[
 "[0] three shell checks, run red then green and not committed: the imported names the README lists (`__version__` of `analyst_iv` and 8 names of `analyst_iv.proposers`) equal the names that the package imports from analyst_iv (ast over src); every method of the contract 9.6 list appears in the README; the root README names analyst-iv-diagnose in its three places; missed otherwise: a README that claims an import or a method the code does not have"
]
-- demo
the three shell checks pass; the root README row, sentence and bullet name the package.
-- risk
low
-- risk_note
A documentation task kept because it is the design's last build step and the one place that says the live run has not happened. It has no pytest case (a test that matched prose would repeat the README, not guard behaviour); the three checks are the guard and are not committed.
-- est_source_lines
0
-- est_test_lines
0
-- writer_notes
Creates analyst-iv-diagnose/README.md (a file block; structure after analyst-iv/README.md: Status, What it does, Running it, The inputs (one flag per role: --header, --brief, --breakdown, --retention, --changelog, --players, --current, --base, --out, --no-model, --replay, --model, --force; exit codes 0 to 5), What the report holds (the eight sections and what code prints), The examples (the 165 rows and 9 battery rows, the 487 forms, what each test file guards), What is verified and what is not, Limits, Imported names, Named and never computed, Decisions). It must say plainly: the model is never called in a test; for every test file that stands in for the model it names which of two it uses: a hand-written replay (slice 1's ReplayProposer over a JSON file: tests/replays/clean.json, blockers.json and retention.json, and the small files that a unit test writes into its temporary folder; each labelled hand-written, nothing records a live answer) or a fake (a stand-in object defined in the test, with scripted answers); the live run is the last task and has not happened; the false-reject rates of the 17 word classes are unmeasured; the free-text action cannot be proved safe and the order rule is the only protection (battery A1 stays allowed); the parameters are proposals with no source; real retention exports have not been seen; the Word reader (a zip read with defusedxml) refuses a file with tracked changes or with hidden text, and does not read text boxes, headers, footers, comments, equations or pictures; `read_text` no longer refuses a brief paragraph that is only a number in a format it does not read (for example `1,5`), and a lone number has `value=None` (the premise reads figures from the quotation itself); it no longer refuses a brief of more than 3,000 facts either, so a text brief of 400,000 one-letter paragraphs (1.2 MB) builds a ledger of about 250 MB before the ledger size limit is looked at (the door caps a file at 20 MB). The imported-names section is a fenced list with one module per line and its names (`analyst_iv: __version__` and `analyst_iv.proposers: AnthropicProposer DEFAULT_MODEL Proposer ProposerError ReplayProposer Request Response text_block`) and nothing else, so that the check can read it. The named-not-computed section lists every method of contract 9.6 by name. Patches the root README.md in three places (a patch block, not a file block; the file is slice 1's and outside the project): one new row after the analyst-iv row (line 13 of main's file), one added README link in the sentence that starts `Start with the lab's README` (line 17), one added clause in the first bullet of `How the repository is organised` (line 21); the patch is checked with `git apply --check` on main's README.md. Step 1 holds the three checks as shell commands (a python -I -c snippet with ast for the imported names; a grep loop over the contract 9.6 method names typed in the command; a grep -c for the three root README places); Step 2 runs them red (`# expect: fail`) before the README exists; Step 4 runs them green and the whole suite; they are not committed. No example row is added. This is the last built task: after it the replay of the plan is complete and the next task is manual. The section `Decisions` replaces a section that would point at the design: it is a table of the owner's decisions (decision, choice) written in the README's own words so that it stands alone when the design is deleted: scope and independence (three slices, each complete; the model drafts, code verifies; nothing imported from the lab's own package), files first and read-only SQL later, depth (where it moved, with a check against the usual range; why-candidates only as hypotheses with the check that would test them; no causal wording), metric kinds (additive, ratio and retention), size of version 1 (core, a change log and lifecycle accounting), a separate package that uses slice 1 as a library, reuse by adaptation (adapted from slice 1's plan tree with the origin named in each file's first lines), the model writes every section and code verifies it, recommendations only behind the gate (typed next checks and free-text actions checked by the gate, the cites, the frames and the word lists), one plan with a cut line, a strict file contract (long form CSV, ISO periods, a header block, no model mapping), the lifecycle basis (a day against the same weekday a week earlier, or weekly distinct players), the product-action gate kept as designed. No section number of the design appears in it, and no link to the design.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T37  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits.
-- layer
30
-- cut
after

===== T38 Live run (manual)
-- step
8
-- source_files
[]
-- test_files
[]
-- modifies_existing
[]
-- copies
[]
-- depends_on
[
 "T37"
]
-- contract_refs
[
 "design 12 step 8 (the live run)",
 "design 11 (live run: once, on synthetic briefs, the result written in the README)",
 "design 15 (the false-reject rate of the word classes is unmeasured)",
 "contract 8.4 (the 17 word classes)"
]
-- assertions
[
 "Example sentences of the 165 (contract 8) that the harness passes after this task: 165 (it adds none); battery rows of contract 8.7 after it: 9 of 9",
 "No assertion on the case; the aim is to measure what offline replays cannot: how often the word classes drop a sentence a person would keep (the false-reject rate) and whether the model's drafts parse against the closed sets"
]
-- behaviours_guarded
[
 "[0] nothing is tested: a manual run on synthetic briefs, bounded by at most 6 calls of `propose()` per run and the provider console limit; no replayable commit and no FILE, COPY or PATCH block"
]
-- demo
the owner runs the live command once; the measured drop rates per word class and per problem code are written into the README by hand.
-- risk
high
-- risk_note
The only manual task. Until it is done the false-reject rates of the 17 word classes stay unmeasured, and the plan has never called the model.
-- est_source_lines
0
-- est_test_lines
0
-- writer_notes
This task has no Step 1 to 6 and no commit: it is a procedure the owner runs, and the plan ends here. The owner supplies an API key through the environment (never in a file, never in the repository) and a spend limit set in the provider console. There is no token count: slice 1's `Response` carries no usage. The run is bounded by at most 6 calls of `propose()` (the premise: 1 call and at most 2 repairs; the draft: 1 and at most 2; each answer at most `MAX_OUTPUT_TOKENS = 32_000` tokens) and by the console limit, which is the only ceiling on cost. The 6-call bound is a bound on calls, not on HTTP requests: the SDK's default of 2 retries lets one call send up to 3 attempts, and the server-side fallback beta can re-run one. Run once on synthetic briefs only: the case's brief and a few hand-written variants (a brief with no premise, a brief that names a wrong direction, a brief that names a segment that does not exist). Command, from analyst-iv-diagnose/ with the environment active: `analyst-iv-diagnose diagnose --header header.md --brief brief.md --breakdown breakdown.csv --changelog changelog.csv --players players.csv --retention retention.csv --model <name> --out out/` (the case files come from tests/case/make_files.py into a folder outside the repository). Record, per run: status, the number of repair rounds, the sentences kept and dropped by problem code and place, and the cost (read from the provider console). Loosen a word class only where the dropped sentences are ones a person would keep, tighten it where a wrong sentence was kept; each change is a new task with its own test. Write the result into the README by hand (a new section under What is verified and what is not) and tell the owner; nothing here is committed by the plan. If the key or the limit is missing, stop and ask. Closing step, after the README records the live run, in the same commit: delete the design, the contract and this plan, which are scaffolding (git keeps them), and drop ` (9.1)` from the two `gate.state` texts that print it, from the tests that pin them (T28, T35) and from nothing else (recorded assumption Q3). Example, from the repository root: `git rm -r analyst-iv-diagnose/docs/design analyst-iv-diagnose/docs/plans`, then the edit in gates.py or hypotheses.py and in the two tests, `python -m pytest -q` and `ruff check src tests` from analyst-iv-diagnose/ (both green), then `git commit -m 'analyst-iv-diagnose: record the live run; remove the design, the contract and the plan'`. Until that commit the three documents stay in the repository (recorded assumption Q1); committed code and README never cite them.

What the finished tasks before you tell you: the build script does not show you the reports of earlier writers. Before you write a test, run  python3 /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/notes_of.py --for T38  : it prints, for every finished task that this task depends on (directly or through others), the files it created, the contract changes it made and the notes it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a scratch path.

Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS): the finished plan is read by people who have only the repository, the committed design and contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a value not compared with its published source: say 'was not compared with <the source>' and nothing about why). A number or a table that comes from the committed design or contract is said to come from there ('the design's reference vectors'), not from 'the notes'.

Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE): 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on (its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or 'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds the import') or said in words, never by a number.

Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS): Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished tests are what the plan shows. What stays unverified goes to Limits.
-- layer
31
-- cut
after
