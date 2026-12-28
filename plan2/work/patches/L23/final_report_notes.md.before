# Notes for the final report to the owner (scratch; written 2026-12-04 01:00 UTC; extend as the work goes on)

The report must say, in this order: what was delivered and where; what was checked and how (replay numbers); the owner's decisions that were
ASSUMED (Q1 to Q4 and the 15 defaults) with how to overturn each; contract changes; known limits and unverified items; what needs the owner
(live run: API key and spend limit; slice 1 mutation-result choice A/B/C/D is still unanswered; do not touch slice 1).

## Recorded assumptions (final.json["user_decisions"]; the owner can overturn each; plan written assuming the recommended option)
* Q1 design and contract stay until the live run is recorded; then they are deleted together with the plan in that commit.
* Q2 order of the lines of gate.state follows the contract's gate row, "relations not computed" first (ev3 Halloween reads
  `closed: the campaign has no product test (9.1)` on file sets B and C and `closed at condition 4` on set A).
* Q3 the two gate.state texts that print "(9.1)" are printed as the committed contract writes them; the live-run task's closing step drops " (9.1)"
  in the commit that deletes the design (T28, T35, T38).
* Q4 a failed `partial_window` also withholds the lifecycle entries of the current window (tasks T05, T07, T11, T32).
* Step 5 evidence = ONE standard paragraph per task from work/<id>/mutations.json plus the task's own paragraphs.
* The 15 defaults of CONTRACT.md section 12 are taken as written.

## Contract changes (what a task changed in the committed contract's text or in its shape; each is listed in the section's own "contract changes")
* T06: three. T08: blocker-line full stop. T09: `report.Diagnosis.notes`. T10: six (premise parameter `object | None`; `LEDGER_CHARACTERS`; two
  stops with a Question; ValueError -> InputError exit 2; `Prepared` on a stop; `_ROLE_FLAGS`). T03: statistic order for split plus two Parameters
  notes. Lifecycle under `partial_window` (Q4). T11: none. T13: none (the writer followed the contract where the task entry was wrong; the entry was
  corrected). T12: ten (NOT_YET shrinks; `_entries(whole=)`; ratio/effects/funnel writers; movement_table rate columns; split_tables ratio printing;
  funnel_table; REVERSAL_READING + reversal blocker per dimension incl. crossed; Funnel section; `_ASKED` questions) PLUS the revision's changes
  (top cut for ratio dimensions: `(other)` row, `cuts` for ratio dimensions, blocker `segments_outside_top` for ratio dimensions).
  T25: seven, recorded as item 10 of CONTRACT.md section 14 (on_attempt takes a progress line; Request has no max_repairs; drop_failed is one round and the
  loop is in run_draft; DiagnoseResult.status gains trimmed; run_diagnosis asks the model steps) and two already in items 3 and 4 (one --replay file, stage `mapping`).

## Defects found on the way (and what was done)
* Nine Verify defects of the design workflow: fixed before the build.
* Replay-tool normalisation fix. Process-residue checker rule (PROCESS regex, extended 2026-12-04 with history phrases). CITE rule + the finding that the
  scratch CONTRACT.md and the committed contract number their sections differently from section 3 on (plan prose may cite only numbers that resolve in the
  committed files).
* Relay mechanism (late notes of a finished task routed to later tasks: relay_notes.py, POINTER/FORM/CITE/STEP5 blocks).
* Adtributor check; T07's false citation and stale red line; T08's citation defect; `report.py` task-list gap and its fix.
* Early review (five lenses) of T07/T08: 26 findings, 5 confirmed (2 applied, withholding-2 = Q4), 5 refuted, 16 nits; dispositions in work/review-t08/TRIAGE.md.
* T12's top-cut defect (T12 wrote every segment of a ratio dimension; committed contract 3.1/9.5 says the largest `top_segments` plus `(other)`):
  found by reading the COMMITTED contract; revised in a private copy by one reviser and checked by two independent verifiers; installed before T14 so that
  no later task or quote builds on the unrevised code. (Fill in: result, defects found by the verifiers, mutation numbers.)
* 2026-12-04 00:53 UTC container restart stopped the build (T14 writer had edited nothing) and the revision (had only read the contract): both relaunched
  or held; the build is held on purpose until the revision is installed (work/HOLD).

## Known limits / unverified (to be repeated in the report in the owner's words)
* The 487 forms exclude five Share-row coincidence forms and loose range forms; cause kinds `release_content`/`other_external`, `segment_holds_movement`,
  four registered lists, D6 and D14 are named only in writer notes; parameters (16 cites, 51 sentences, 10 per dimension, 6 steps) and SECTIONS/SECTION_RULES
  are found by value; the false-reject rate of the 17 word classes is unmeasured (needs the live run and an API key); the oracle differs from the contract in
  23 places (the contract text wins); slice 1 is not merged, so copies may need re-basing; the "(9.1)" texts and Q1 to Q4 are recorded assumptions.
* T13: null rates not re-measured; real exports not tried; k_weeks other than 3 and 4 and zero-value series not tried; a one-day-window pair to `find_onset`
  not tried.
* Per task: T00 (7 items); T01 M56; T02; T03 (eight class choices); T04 (year 9999); T05 (first-total-row); T06; T07 (`Gates.range` placeholder; 17 of 23
  blocker codes come later); T08/T09; T10 (3 of 115 changes not refused; Errno texts are Linux's; no model/key); T11 (D38 an equivalent mutant; swap of ratio
  windows not asserted; the reversal reading is a default); T12 (mix shift with no rate moving not run through the command; real exports; W0; retention
  ages; hundreds of segments handled by the top cut after the revision).
* Critique items to remember: header-values dictionary is written three times (T08 `tables.mapping_block`, T09 `report._header_values`, `HEADER` in
  test_report.py); T09 `tests/blanks.py` vs T08's private blank table; `render_markdown` hard-coded section tuple; T09 JSON `closed_sets` null and
  `sentences` [] until T24; `report._default` converts only Fraction; "contract N.M" cites whose number exists but means something else; section 10's
  headings and some printed forms are plan defaults (the order of tables is given); status computed in two places (T10 vs report; note to T25); T12's
  effects-line form and the four Questions' words/paths are plan defaults; Step 5 history narrative in other sections may exist (the PROCESS phrases only
  catch some).

## Owner actions (give an example each, as the preferences ask)
* Overturn an assumption: say "Q2: use option X" -> the lead edits final.json["user_decisions"] and the plan prose and re-replays (example text to give).
* Live run (T38): the owner supplies an API key and a spend limit; the steps are in the plan's manual task; nothing was run with a key here.
* Slice 1 mutation-result choice (A/B/C/D) still waiting; slice 1 untouched.

## Cleanup at the end
* Delete the watchdog trigger trig_01LCCAuKpnLjaXwfCFAv3Hc3; check `git status --short` clean; remove work/HOLD when the build is released.
* Rename the chat only when everything is complete: new title = "✅ [done] " + original title, never stacked (title already has it: leave it).

## T12 revision outcome (2026-12-04 02:55 UTC; details in work/after_verify.md)
* Reviser + two independent verifiers (89 min): no major defect; 922 tests pass; 95 hand-made changes, 94 refused. Installed before T14 started.
* Carried to the critique: T12-V1 (a segment literally named `(other)` in a cut dimension, additive AND ratio: location collision and a missing printed
  row; no refusal) and T12-perf (decompose._ratio_split is quadratic: 10 s at 8,000 values).
* New defaults of the revision (the owner may overturn): `(other)` rate_term_pp = SUM of the folded terms (so rows add up to rate_effect_pp); no rank for
  `(other)`; `cuts` entry for ratio dimensions (committed contract 3.4 lists it for additive only); crossed cells of a ratio carry no cut.

## T14 (2026-12-04 05:10 UTC; details in work/after_verify.md)
* T14 writer (44 tests, 111 of 111 hand-made changes refused) found that its whole suite failed on one test of T12: the id pin of the case ledger asserted the last id of the whole ledger (E118), which the
  new families `range` and `looks` move (E141). The writer proposed an amendment; the lead applied it (the test reads only the six families it names), to the sandbox test, to T12's quote and its table row.
  Checks: whole suite 965 passed, ruff clean, the one T12 change that names the test is still refused by it. (Final report: say that the lead amended a finished task's test, why, and how it was checked.)
* DEFECT in T14 (major, found by the lead reading deviation 2 of the writer): the window value of a rate series (ratio headline, funnel headline, later retention) was the MEAN OF THE DAILY RATES; the committed
  contract 4.1 says the sum of the numerators over the sum of the denominators (funnel: users at the last step over users at the first). Measured (work/T14/probe_ratio_window.py, day-1 retention with one spike
  day of installs): the movement entry said -3.32 pp (10.69% to 7.37%) and the range entry -1.57 pp for the same pair of windows. Equal when the daily denominators are equal, which is why no test of the plan
  failed. Revised in a private copy (wf-revise-t14.js: one reviser, then a code verifier and a section reader that do not see its report) and installed before T17, so that the series of later tasks
  (T26/T27 change-log scopes, T33/T34 retention) are built on the pooled value. New contract changes: Analysis.denominators, Computed.denominators, series_range(denominators=) required for a rate
  (no silent fallback).
  OUTCOME (installed 06:45 UTC): the reviser's work verified by two agents that did not see its report (a code verifier: no major defect; a section reader: no major defect, some small points, fixed by the lead in a
  fix round: comments and prose sentences that said more or less than the code does). Tests 44 -> 49 rows (49 tests collected from 20 functions), hand-made changes 111 -> 128 (126 refused, the two others
  are named with their reasons: a hand-built Computed with no denominators reads softly [no run reaches it], and denominators that keep a day over 0 [no range reads them]). The 18 rows that the finished task had
  cut were measured again against the revised code: 67 rows refuse the same 126 changes, the line trace of the seven source files is the same (1,809 of 2,108) and every one of the 299 added or changed executable
  lines runs. A leave-one-out shows 13 of the 49 rows refuse nothing that no other row refuses (kept, not cut further: no set cover computed). Byte-for-byte: the ledger and the report of case A, a day pair and three
  tables with equal daily denominators did not change; the two tables with uneven denominators differ in six range lines each, as they must. My own partial replay T00..T14: 0 differences, 970 passed. Known limits:
  a day with a denominator of 0 withholds the ranges of the windows that hold it (REVISION-T14-D1, carried to the critique); the retention pooled rule is only written for T33/T34; no segment denominators read.

## T15 and the Step 5 follow-up (2026-12-04 06:55 UTC; details in work/after_verify.md)
* T15 (hypotheses): `hypotheses.py` new, edits to `gates.py` and two test files; 57 tests, 91 of 92 hand-made changes refused (the one not refused: `statement` recomputing the actions, which gives the same text
  for every Gates the code makes). One contract change: `hypotheses` takes an `_Event` protocol until T28 adds the Event import. Limits: coverage measured by a line monitor only; the Fit paths for events are not
  reached; `investigate` is also allowed below n_min and is closed by a failed players_tie_out (the literal reading of contract 9.3).
* Step 5 (the evidence text of each task) was rewritten in the present tense for T00..T11 and T13 by a workflow with two verifiers per task, then read by me word by word; the PROCESS rule of check_sections now also
  refuses the history phrases of Step 5 ("on the first run", "after the cuts", "were counted again", ...); 0 problems over T00..T15. Hand edits: T04, T05, T09 (a vague "the row below" named), T01 (a time estimate
  "forty seconds on the machine that built the plan" replaced by the measured 23 s on 4 CPUs).

## T16 (2026-12-04 07:45 UTC; details in work/after_verify.md)
* draft.py: the typed sentence (fourteen fields), closed sets, schema, parse_report, check_sizes, request. 53 test rows (77 before the cut of 24), 160 hand-made changes, 159 refused, 1 equivalent. Four contract changes:
  `Sentence.distinct_cites`; `ClosedSets.ages` (declared ages that an entry holds); `ClosedSets.segments` (`all` + the segments that entries name); parse_report also refuses a text that is not a non-empty string, an answer
  with no sentence and the placement of `action` (as slice 1). Limits: no model call (schema checked only by slice 1's API-subset checker), closed sets with a log/retention/players file only tried on a hand-extended
  ledger, a metric literally named `none` would repeat the enum member (no guard), the prompt prose beyond its pinned fragments untested, branches known only from the mutation matrix.

## Added 2026-12-27 (rebuild after the loss; every item below is for the final report or the owner questions)
* The earlier work (T18-T38 sections, critique, fix run) was lost with the container; the 12-08 backup and the owner's answer "Rebuild everything" were the basis. The oracle exports (examples, word lists, battery, fixtures, case ledger) were REBUILT from the contract text by two independent readers, a reconciler and a verifier; they are not the earlier oracle and were never compared with it.
* Contract counts: line 30 and design say 169 cells, 4 repeats, 165 sentences run; the tables give 170 text cells, 5 repeats, 164 run (CONTRACT.md 14 item 9). The 487 forms = 492 listed forms less 5 coincidence forms. Owner question: correct the sentence or name which repeat is not one.
* Unsettled export records (the contract is silent; the plan used the readers' reading, each marked `unsettled`): players' metric string (`players`), segment default of a bracket (`none` unless a cited entry carries seg=all), D16 free-text Fail 2 cite order, D16 closed-event Fail 2 (`4`->`2` read as the event name), the hidden D8 Pass on a `within` series (no printed text), `expect.relation` of the pause Fail (`inside_range`), tier fixture (-3.10 inferred as one ledger override).
* Fixtures: `weekcohorts` removes entries a two-week ledger does not hold; `tier` has no rule for its values; `within` real run reads n 11 / p_min 0.0833 where the recipe keeps 12 / 0.0769; `tiny` and `within` build no onset entries in the real code; case check.(all) n_not_checkable is 4 at T17 (contract: 3 with a players file).
* tests/schemas.py (T16) is guarded by no test: a checker that returns no problems passes the suite (measured by the T16 writer); a guard would change the 1,188 count; kept as a stated gap.
* T02: 31 of 260 hand-made changes are refused by no test (Word runs joined with a space, a multi-paragraph cell, tracked moves, tab/pipe delimiters, backslash/angle brackets in a name, a text part of exactly the cap); 3 rows look redundant (71 -> 68 tests if cut). T09: gaps listed in its Step 5 (U+DFFF, exactly 40 problem lines, first-call failure re-raise, Attempt not frozen...).
* Mutation records of T00-T17 were measured on the heavy base; only the changes the writers named were re-run (T00 7 of 57, T10 2 + tracer of 115, T17 13 of 117, T16 stage mutant, T09 a few); the rest are NOT re-run (retired by the mutation run of R4 if it happens).
* h-19: check_headers.py and check_imports.py live in the plan, not in the delivered repository; nothing delivered enforces the nine-name rule except tests/test_independence.py (submodules of slice 1).

## Review of T18-T25 (the cut line), 2026-12-28 (work/review-T25/; four lenses, one reviewer and one skeptic each; 42 findings: 20 confirmed, 1 unclear, 21 refuted)
* Fixed (confirmed, code or test): D15 sentence shape not enforced (T23); stderr line forged by a line feed in a file cell; hostile replay file exits 3 not 4; year-0001 header dates exit 3; corrupt deflate stream in a .docx exits 3; bare URL / www / e-mail / $$ in escaped prose; `.part` file written through a planted symlink; `has_brief` call site unpinned; three cuts of tests (blank-character grid 126 -> 14 rows, the replay-format test, one repeated row); recorded outputs of T21 and T25 re-recorded.
* Routed to later tasks (final.json writer_notes, relay.md, CONTRACT.md 14 item 11): free-text notice in the final-text check (T28); where conditions 5 and 7 live and the dead `conditions_on_kept_set` hook (T29); D19 Pass sentence versus the D8 range-phrase rule (T36); event lines of the gate statement must stay code-written or be fenced (T28, from T16's rule).
* Known passes found by the review (the verifier's word lists are closed by design and the contract lists them; a sentence outside a list is not refused). For the owner: add these classes to contract 8.8 or widen the lists. (1) Distribution words other than `accounts for`, `is concentrated in`, `offsets` pass with no share read: mainly, primarily, chiefly, the bulk, entirely, limited to, accounted for, holds, makes up, represents, contributed; and `accounts for` reads only the sign of the share. (2) A conclusion or recommendation (kind describes) needs no figure, so a figure-free plain-word claim ("The fall happened on mobile.") that no entry holds passes if it avoids the word lists. (3) A quotation in a premise sentence need not be verbatim from the brief (only the cause and noise words in it are checked). (4) Agree/disagree synonyms (accurate, supports, reflects, equals, mistaken, corroborates). (5) D2 reads that some cited entry holds a figure, not the role the words give it (base and current swapped, one share quoted as another). (6) Fall verbs outside the D6 list (shrank, slid, slipped, dipped, eased, sank, contracted) pass against a rise. (7) `the only`, `only`, `alone`, `sole` pass until T30, and outside an event sentence even after it. (8) Connectives and evaluation words (hence, therefore, concerning, dramatic, severe). (9) A crossed cell named by one of its two values; `p = ...` written beside p_min. (10) D2 refuses `a fall of 7.99%`, `decreased by`, `7.99% lower` and a second unsigned figure after `or` (the contract's expected false rejects).
* Not fixed, recorded: a metric literally named `none` repeats the schema enum member (known since T16); Provenance can say "Answers: none were used" above a listed model call when the run stops for answers right after the premise call (needs a ledger within about 1,000 characters of the 400,000 limit); two defensive branches no test reaches (verify_figures._event stat guard, verify_gates._headline None); `KIND_RULES` and `figures.read_figure` read only by tests; the premise quote is kept as the model wrote it (after normalisation) so diagnosis.json can hold invisible characters the model emitted (the Markdown escapes them; optional hardening: clean_text on the kept quote); the brief is read twice per run (contract 4.2) so a brief saved during the run can leave an old quote in the ledger (the verifier then drops the sentence); duplicate JSON keys in a model answer: last wins; `--replay` on a FIFO blocks (a pipe from process substitution works and is kept); `--out` that cannot be written is found after the paid calls (the contract lists three cheap checks; the docstring now says so); Not supported prints identical `[D2] S1` lines once per problem (contract 9.1); at the cut line the report lists D1..D19 as verified (contract 9.3) although D10, D13 singling-out and D19 have no code yet.
* Process lesson of the fix run of the cut line: the first replay after the fixes found two defects that the fixers' own checks had not: a re-expanded T24 section quoted T25's `tests/test_cli.py` (30 collection errors at T24's state), and a test string held an absolute scratch path (`/tmp/forged`), which the replay's lint refuses. Also: pytest prints dict differences in hash order, so an excerpt of five such lines was replayable only by luck; the replay tool now fixes `PYTHONHASHSEED=0` and T21's excerpt is in that order. The suite count of the cut line after the fixes is 3,169 (3,251 before: the grid cut and two cut tests).

## Layer 20 (T26: change-log reader, relations, candidates, chance count, coverage), 2026-12-28
* T26: 75 tests + 65 rule rows run, 57 of 57 mutations refused; no earlier file edited. Gate PASS 3,244 passed (work/gate-L20.out); check_imports 13/0; check_sections 117 blocks 0 problems; stale_terms 0; check_final / check_coverage 0 and 0; check_deps 11 hits (the known kind); `contract/check_contract.py` (run with the sandbox interpreter) 45 modules, 223 public names, 0 problems.
* Four contract changes, all in CONTRACT.md 14 item 12: `events.candidates` takes the relations as a fourth argument; `relation.installs_lag` is computed in T26 (T34 edits nothing in `events.py`); the reader also refuses an unknown column and an event with no name; `relation.onset_series` words for a scope of two dimensions or more.
* Cuts (writer, with evidence in `status/T26.result.json`): the seven event-kind rows became one row; the 2026-02-30 and leap-year date rows (`tests/test_periods.py` holds the calendar refusal); four closing assertions of one test (held by the case tests).
* Unverified (T26): tables of three or more dimensions; a segment value that holds `;` or `=` is not told from the separators; the onset direction is not checked in `relations` (callers must pass the headline's direction); `installs_lag` tried on test-written onsets only; nothing calls `relations`, `candidates` or `coverage` from the pipeline yet; `coverage()` of an empty log raises and `candidates()` does not look at the basis (neither is tested); the case shares were checked by a throwaway script, not kept as a test.
* `contract/flow_check.py` cannot run on the light base (it imports `analyst_iv.repair`, which slice 1 on main lacks; slice 2 owns `repair`): T26's update of it is unverified. It is scratch scaffolding, not part of the plan.

## Layer 21 (T27: the log in the pipeline), 2026-12-28
* T27: 82 tests in `tests/test_log_pipeline.py` + 13 rows of `tests/data/rules/events.json` (collected by `tests/test_rules.py`); 58 of 62 hand-made changes refused. Gate PASS 3,335 passed (work/gate-L21.out): 3,244 - 4 + 82 + 13, where the 4 are rows of `test_a_family_that_a_later_step_writes_is_refused_by_name` (parametrized over `NOT_YET`, which lost event, relation, candidates and coverage; no test was edited for it). check_imports 13/0; check_sections 119 blocks 0 problems; stale_terms 0; check_final / check_coverage 0 and 0; check_deps 19 hits, the 8 new ones the known kind (T05/T07/T10 files that T27 re-quotes now import T26's `events` and `readers.changelog`, and T26 is in T27's depends_on); `contract/check_contract.py` 0 problems.
* Two contract changes (CONTRACT.md 14 item 13): `gates.Gates.events` holds one unread `EventGate` per logged event until T28; `computed_table._SHARES` gains `(relation, scope_share)`.
* Not edited by T27 though final.json listed it: `premise.py` (`read_premise` already takes the id/name pairs and names the cause event); final.json now lists the 7 source files and the 3 test files that T27 re-quotes (`tests/test_report_sections.py`, `tests/test_rank.py`, `tests/test_verify_claims.py`).
* Cuts (writer, evidence in `status/T27.result.json`): the `checks-passed` row of the reference-value test; one assertion that compared the ledger with the list that wrote it (replaced by a check that refuses the old writer); helper `_scope_series` of diagnose.py; the `not rows or` half of one guard. Kept though no change fails it: the rules row D1c (a contract example sentence).
* The 4 changes no test refuses (all recorded, none fixed): two orders that change no entry (the scope-series ranges before the total's; the relations written before the events, because the writers run in the family-list order); a scope share of 0 written with no text (it is under its floor anyway: an equivalent change); relations read for a rate headline (`kind != additive` in `diagnose._with_log` is guarded by no test: it needs a table of about 20 weeks of a rate). For the owner and the critique: the last one is a real gap.
* Unverified (T27): the contract's 165 example sentences were not recounted against the rule files (76 = the lead's figure: 65 of T26 + 11 contract rows); a retention headline through a run; an event whose scope names two dimensions through the pipeline; a log of 30 events; a ledger near 400,000 characters; the ramp reading of `experiment_ramp_overlaps` and the onset direction for a series that moved the other way were not compared with another reading; the writer ran the 35 pipeline test files one at a time (another writer shared the sandbox), the whole suite was run by the lead's gate (3,335 passed).
* T27's deviations that later tasks must know (all in relay.md 'From T27'): `_unread_gate` is a stopgap for T28; the case now has a log, so any later test that counts the case's entries, ids after the first scope-series range or the looks must use the log-aware values (looks m 4, k 2 with the log); installs onsets, once they exist, must be passed to `events.relations` in `_with_log` (T34).

## Layer 22 (T28: the rival, the gate and the six event gate states), 2026-12-28
* T28: 78 new tests in `tests/test_gate_states.py` + 2 new in `tests/test_end_to_end.py` (the writer's 87 counts all 9 of that file) + 76 rule examples; 64 of 65 hand-made changes refused. Gate PASS 3,415 passed (work/gate-L22.out): 3,335 + 78 + 2, checked per file against the pre-T28 versions of the 5 test files (old total 3,335, no hidden change of count). check_imports 13/0; check_sections 120 blocks 0 problems; stale_terms 0; check_final / check_coverage 0 and 0; check_deps 23 hits, the 4 new of the known kind (T15 `hypotheses.py`, T07/T08/T10 files re-quoted by T28 now import T26's `readers.changelog`; T26 added to T28's depends_on); `contract/check_contract.py` 0 problems.
* Five contract changes (CONTRACT.md 14 item 14): `EventGate.line` is a prompt-safe one-liner and the printed gate line is `tables.gate_line` only; `hypotheses.fit` reads the event's relation; the notice is keyed on `action == product_action`; `hypotheses` imports `Event`; new public names.
* **Open (found while checking T28, for the critique and the owner):** no check ties kind `acts` to the action `product_action` (contract 3.x says it must); `KIND_RULES` is read by no check; a run accepts kind `acts` with `provide_data`, and the T28 test `test_an_acts_sentence_of_another_action_needs_no_notice` relies on that. The writer's stated reason for keying the notice on the action ('every recommendation is kind acts') is wrong; the keying itself follows D17 and is safe under either kind.
* final.json: T28 `depends_on` gains T26; `modifies_existing` gains the 4 test files T28 re-quotes (`tests/test_report_sections.py`, `tests/test_log_pipeline.py`, `tests/test_verify_reasons.py`, `tests/test_harness.py`); before-copy in work/patches/L22/.
* The 1 change no test refuses: 'the blocker counts any rival, not acquisition alone' is equivalent in every run this slice can make (acquisition is the first rival of every event and always cannot say while new players are not read); T34/T35 make it reachable.
* Cuts (writer): the notice-text test (held by the kept-action test and the end-to-end notice test). Kept after a deselect test: the distinguishing-prediction, the entries-order and the fits tests.
* Unverified (T28): no real model call (a free-text action as a model words it was never tried against the word lists); fits that read retention, installs or lifecycle and the file sets B and C are not run (T34/T35, every such prediction is `cannot_say`); conditions 5 and 7 are printed, not checked against a kept draft (T29); a rival whose fit is `fits` only through a hand-built `Fit`; `new_players_not_read` not pinned on a ratio headline or a day pair; the wording of the condition-2 FAIL line, line 6 (failing fits only), the multi-rival line 7 and 'needs an investigate sentence for <scope>' is this plan's own, not the contract's; the writer ran the 6 touched test files (296 tests) after the last change, the whole suite was run by the lead's gate (3,415 passed).
