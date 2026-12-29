# Notes of finished tasks for the tasks after them (written by the lead after each layer; read the ones that name your task, your module or a file you touch)
# Where a note and the built tree disagree, the built tree wins.

## From T18
(Check 1 (evidence) and the rule-row harness; 59 tests; contract changes: 0)

For later tasks:
- The harness and recipes.py are finished: a later check adds rows to tests/data/rules/<file>.json and its own test file, and nothing to rules_harness.py. A check module is verify_<name> in the order evidence, figures, binding, claims, gates, reasons (CHECKS), with a function check_<name>(...) whose parameters are named from report, ledger, closed and gates.
- A row that cites a location with no entry (or two) raises LookupError: do not put a row in the data folder before the entries it cites exist. The Fail row of the conclusions rule (cites coverage|stat="events_listed") goes into evidence.json with the change-log task.
- closed.events is empty until the change log is read, so a row with an event cannot be typed before that task; ledger recipes ratio, weekcohorts and rise raise RecipeError until the relation, candidates and installs entries exist.
- Ledger recipes do not recompute gate entries: edit them with an explicit put. Data recipes noretention, daypair, retention6w and campaign_logged are built and tested by no test; the first task that uses each tests it.
- The harness's PremiseQuotes gives paragraph 2 to all five quotes; nothing reads paragraph_of yet, so the first task that does should check the number against the case's brief.
- check_evidence reads sentence.cites as written (repeats and a list over sixteen are its faults); every other rule reads distinct_cites. Its messages start with the Fail phrases of contract 8.1 and cap with first_lines (20 lines).
- The fixture of the case takes 15-25 s once per test process; fixtures are cached per name, so a test file should not build more fixtures than it needs.

Where it differs from its task entry:
- The harness does not look up the command's flags: every call of prepare gets all six roles of file set B, because a role that the pipeline does not use is ignored and the ledger is the same 148 entries with three roles as with six.
- The 650 cap applies to run_check and to product_action (the contract defines a product action as either); the task text named product_action alone.
- prepare's second parameter is named premise and takes a hand-built PremiseQuotes of the five brief quotes, all in paragraph 2.
- verify_evidence.py adds four definitions (_BODY, _PRODUCT_ACTIONS, _cap, _conclusions), not one as the writer note said; it keeps 6, adapts 3 and leaves out 8 of slice 1's 17 top-level names.
- The recount of slice 1's test_verify_evidence.py is 5 stay, 19 adapt and 33 go of 57 rows, not 32/4/21 as the note said: every message starts with a new phrase, so only the rows whose expected result is no problem or a line count stay.
- recipes.apply does not drop gate entries; a recipe that changes what a gate reads says so with a put.
- The `others` sentence of a row is typed as a what_moved sentence with those cites.
- evidence.json holds four rows, not five: the Fail of the conclusions row cites coverage|stat="events_listed", an entry that no task has written yet, so it waits for the task that writes it.
- The test count is 20 tests and 59 rows after the cuts (66 before them).
- A change that altered nothing a check can see (data_through 23:59 instead of 14:00 in partial_failed) was tried and left out of the list; 66 changes are listed, 64 refused.

## From T19
(Check 2: figures and quotations (D2 to D4); 769 tests; contract changes: 0)

For later tasks:
- tables.py (T24) imports figures.is_blank and T20 imports figures.is_blank, readings and unescaped: all three are public and kept as slice 1 wrote them.
- Event descriptions must be written in the contract form `id | date | kind | scope | name: text` for the name masking of D2 (change-log task, T26/T27); the event name and id are blanked from the description before its figures are read.
- check_figures(report, ledger, closed) is the signature that the harness binds by argument names; D5 owns the check that an age number must be declared; the premise wording 'says it is the brief's' for a figure only a parsed entry holds is not checked by D3 here.
- Rows waiting for entries: D2 names (event ev4, relation in_window, coverage caveat) with the change-log and relation tasks; D2 interval, age and the counts Fail (movement and retention rows of D1 retention, age 1) with the retention tasks; the counts Pass 'Three checks could not be run' needs a fixture with a players file (the case fixture of the harness holds 4 checks that could not be run, and the check correctly says 3 is not 4); D3 Pass 2 and the D8 Fail with the words check.
- Entries with value None (paragraphs) hold figures as written (unsigned, positive); a quotation of the brief in a premise sentence is exempt only when it is verbatim, at least MIN_QUOTE_CHARS (8) characters after strip, and the paragraph is cited.
- A rule row is a Fail when startswith(f'{code} {message}') of the row's why: D2 messages start direction:, period token:, figure:, no figure:, spelled quantity:; D3 parsed entry outside the premise:; D4 hedge:.
- Chat rename after a fully successful task: `✅ [done] <original title>`; a subagent has no session-title tool, so the parent does it (or tells the user to run /rename).

Where it differs from its task entry:
- Test-first slip: figures.py edits and a full draft of verify_figures.py were written before the tests. The draft was parked outside the project, the tests were written from the contract and slice 1's tests, and the red run (saved) was taken with both modules absent, so it fails at collection (a missing module), not on a behaviour.
- The row accounting differs from the earlier plan figures (208 stay, 13 adapt): recounted by params and test body against slice 1's 443 and 241 rows: test_figures.py 403 stay, 33 changed body, 6 changed data, 1 goes, 29 new (471); test_verify_figures.py 202 stay, 7 changed body, 1 changed data, 31 go, 88 new (298).
- The tests of names, intervals, ages and the D3 quotation use a hand-made ledger of 18 entries typed in the form of the computed families (change-log, relation, coverage and retention entries do not exist yet), and so do not run through the case's ledger.
- check_figures(report, ledger, closed) does not read closed: names come from the locations of the cited entries (metric, segment values, event description), as the contract fixes them.
- Messages open with a phrase per fault (direction, period token, figure, no figure, spelled quantity, parsed entry outside the premise, hedge); the harness judges a Fail by startswith of 'D2 figure' and the like, so the phrases are part of the interface.
- A direction word is read literally: an unsigned figure after fell/dropped/lost/down is the magnitude of a fall and the entry must be negative; a positive level entry quoted as 'below 5%' gets a direction refusal and a hedge refusal.
- A wrong-number sentence in what_moved, range or where gets the no-figure line beside its figure line (a wrong number holds nothing); a figure of the wrong direction or hedge counts as held and gets no second line.
- A segment value (other) is not excluded from the names that are taken out; the docstring of spelled_quantities is adapted and the module docstrings of figures.py and verify_figures.py say D2 and D4 and no longer name slice 1's rule ids or a README.
- The event id and name are blanked from an event description before its figures are read (contract); this is a no-op for ids of the form ev<N> and is tested with a digit-only id.
- figures.json holds 15 rows: the 13 of D2 to D4 that the case's ledger can hold, the first Pass of D3 (added in the end) and the battery row S7; the second Pass of D3 and the D8 Fail are left to the words check.

## From T20
(Check 4, part A: the claims engine and the first eleven word lists; 433 tests; contract changes: 0)

For later tasks:
- WORD_CLASSES has all 17 classes in contract order; later tasks fill the eight with forms=() (rules, forms) and add registered phrases to _COMPOUNDS/_registered, and one data file each under tests/data/forms/ (test_each_form.py reads every *.json there).
- Not yet registered: the D10 reversal form `although the rate rose in both <noun>` (so `both` is refused everywhere), D13 absence phrase and frame F6 (`after` registered there), event kind words for a cited event.
- Rows that wait for later entries: counterfactual Pass (retention entries), time Pass (event entries), causal/confidence rows that cite an event or relation entry.
- Once a later task's module exists, `ruff check --fix` re-sorts that task's test imports (isort sees analyst_iv_diagnose.<module> as first party); do it on own files only.
- Message lead phrases the rows assert: D14 causal, D14 confidence, D6 quantifier, D6 counterfactual, D6 equivalence, D8 noise word, D8 unusual at n=<n>, D8 comparative, D8 range phrase form, D8 phrase against the position, D6 time word, D6 forecast.
- Slice 1's draft/proposer code that cites a section number must still avoid doing so; this task's files cite none.
- The parent should rename the chat `✅ [done] <original title>` after the lead accepts T20 (the subagent has no session-title tool). No git was run in the sandbox; the Step 6 commit message carries no trailers.

Where it differs from its task entry:
- The causal and confidence each-form frames cite no event entry (an event cite would allow its own words); both-context is the class frame `Both of the fall is in iOS.`, so the D10 reversal form is not registered here.
- Mixed-alphabet machinery of slice 1 (_alphabet, _odd_words, _can_be_read, _WRITTEN_WITH_HAN ...) is not carried over; a word wholly in an alphabet with no look-alike table, digit-for-letter and glued-digit words are not read.
- Row counts re-derived from the data files: 257 form rows (97 causal, 39 quantifier, 35 comparative, 25 equivalence, 19 noise, 15 confidence, 9 forecast, 6 counterfactual, 5 after, 5 when, 2 unusual) and 21 rows of rules/claims_a.json (7 Pass, 14 Fail).
- check_claims reads neither closed nor gates; the declared series, n, position, p_min, median, n_min and p_min_act come from ledger entries (range, looks, parameters).
- The engine imports _without_quotations from verify_figures (T19) instead of copying it.
- Event kind words (release, campaign ...) are not allowed by a cited event here, only the words of its description; the closed-world class that lists them is a later task.

## From the lead (after layer 16)

- Layer 16 broke a T18 test (the gate caught it): test_harness.py took its sentence from the FIRST row of all rule files, and T20's `claims_a.json` sorts before `evidence.json`. It now names its row (`evidence:1:D1-pass`). Rule for every test you write: name the row, file or entry you use; never pick one by position (`next(iter(...))`, `[0]`) or by the count of everything in a directory, because later tasks add files that sort anywhere.
- A new rule file under tests/data/rules/ must not change what an earlier test sees; the lead runs the whole suite after every layer and a failure in an earlier task's test is fixed in that task's file and block, not by loosening it.

## From T21
(Check 4, part B: verdict, fit, share, agree words and the lemma tables; 155 tests; contract changes: 0)

For later tasks:
- The parent must rename this chat to '✅ [done] <original title>' (a subagent has no session-title tool; per CLAUDE.md, use get_session first, then set_session_title).
- T30 (D13): share_coincidence currently holds the 7 share forms and tests/test_claims_b.py asserts 7; adding coincidence forms means changing that count and the share frame, and 'is consistent with' (kind coincides) is already allowed by the D15 rule only. Frames and rows of D13 and singling out are not here.
- T36 (mix and rate, retention, lifecycle) and every task that writes event entries: rows of the contract that cite an event or a retention definition (the D12 Pass 'iOS 3.4, a release with ... is dated 2026-11-19.', verdict rows with event or retention cites) are not in claims_b.json yet; add them when the entries exist.
- Any later test sentence that holds a closed-world word (release, tutorial, sale, build, update, holiday, outage...) needs a cited event holding it, a hypothesis/acts sentence with that cause_kind, or it is refused with 'D12 cause word'; two sentences of T20's tests were changed for this.
- tests/test_rules.py runs claims_b rows through every check that exists, T22's binding included; at embed time the section's RUN of test_rules.py printed '58 passed' with binding present, so a replay in plan order before T22 shows fewer rows. The red-rules quote says '41 deselected', which also depends on the other rows that exist.
- The mutation set is reproducible: work/T21/mut_spec.py (72 changes as old/new text) and work/T21/run_mut.py (private copy of the project, PYTHONPATH pointing at it); mutations.json holds the first failing test of each.
- Messages and codes added: D14 'verdict word', D15 'fit word', D9 'share word in kind <kind>' / 'share word without a split', D12 'cause word' / 'cause word without an event', D6 'direction: ...', D18 'agree word against no' / 'disagree word against yes' / 'agree or disagree words'.

Where it differs from its task entry:
- tests/test_verify_claims.py (T20's file) is edited in two sentences: 'The _new_ tutorial matched the **iOS** fall.' becomes '... page ...' and 'The page will cause a likely, steady, real rise, most of it, after the sale.' becomes '... after the page.', because the closed world now refuses tutorial and sale where no event is cited. The section re-quotes that file whole and lists it in the commit.
- The forms file keeps verdict and refutation words in one frame/class 'verdict' (36 records, D14), the six fit words in a class 'fit' (D15, a hypothesis frame), and the closed-world records carry an extra key cause_kind that test_claims_b.py reads (test_each_form.py ignores it). Direction words have no forms records.
- WORD_CLASSES['share_coincidence'] holds only the 7 share forms (the coincidence words are written where D13 is); the count test asserts 7 and the task that writes D13 must change it.
- An event's cause words are read from its kind (underscore a space) and its text (fields 2 and 4 on of 'id | date | kind | scope | text'); its id, date and scope are not read.
- Direction rules where the contract is silent: a change of zero disagrees with both words; words that check 2 reads against figures are left to it; a noun word counts only beside a figure; the change entries of a segment are own_change_pct, change_pct, change_pp, rate_change_pp and change, and one must be cited.
- test_claims_b.py holds 12 tests and 155 rows (the task text did not give a count); examples_passing counts 46 = 39 (T20 convention) + the 7 rows of claims_b.json.
- The red outputs were recorded on a private copy of the project holding T20's engine file and the final tests (no binding module), since the shared sandbox is in use by T22; the quoted lines are summary lines only.

## From T22
(Check 3: binding, kinds and the table of 7.2; 259 tests; contract changes: 0)

For later tasks:
- The parent renames the chat '✅ [done] <original title>' (a subagent has no session-title tool); no git was run in the sandbox.
- examples_passing 49 = 39 through T20 + the 10 rows of binding.json; T21's claims_b.json rows (7 so far, still being written) are not counted. The recorded outputs of Step 2 ('48 deselected') and Step 4 ('58 passed' of tests/test_rules.py) include T21's rows and drift with them: re-record at the replay.
- check_binding reads an event description entry as `id | date | kind | scope | name: text` (5 fields; scope is the 4th, name is the part of the last field before ': '). The change-log task must write descriptions in that form, and an iOS/US 'range' entry once a change-log scope names them; the D11 pair and the D5-metrics examples can then become rows of binding.json.
- T30 (D13 frames) and T36 (D10/D19, D15/D16) extend verify_binding.py: a hypothesis that declares an event is not asked for its prediction's reads here (it is read through its relation), and no check reads KIND_RULES yet: use it in D15/D16 or delete it at cleanup.
- verify_binding.py imports the private name _without_quotations from verify_figures; keep them in step if T19's helper is renamed.
- Mutation tooling (76 changes, private copies, no live-file edit): work/T22/mutate.py with mutations_list.py; 'python3 mutate.py --all' runs every mutation without stopping at the first failure and writes mutation_all.json.

Where it differs from its task entry:
- binding.json holds 10 rows (4 Pass, 6 Fail), not 13: the Pass that goes with the D8 base-window Fail is already a row of claims_a.json (T20); the D11 Pass and Fail cite the range of iOS and US, which the case's ledger does not hold, so they are two cases of test_verify_binding.py (the Pass is the contract's sentence on put-in range entries; the Fail is the contract's US sentence with the total's range entries cited, declared country=US). The two D5 metrics examples (installs beside the headline; a retention metric beside it) are hand-made cases for the same reason.
- Depends on gains T19: verify_binding imports _without_quotations from verify_figures (as verify_claims does) to take the quotations of cited brief paragraphs out of a premise sentence before the segment/event name scan; without it claims_a row 20 (D18 Pass) gets 'D5 text names a segment'. The task's dependency list is T15, T16, T18 only; T19 is layer 15, so order is unaffected.
- KIND_RULES is kept exactly as the scaffold defines it (the typed fields each kind may fill) and nothing reads it; the cite rules by kind live in draft.SECTION_RULES (reused, not retyped) plus _ONLY (retention definition, parameters L) and _READS (what each prediction reads) in verify_binding.py.
- Rules beyond the task's list, from contract 7.2 and 8.3: kind and family per section (D5 kind not allowed / family not allowed, 8 sections x 20 locations x 5 kinds tested), a hypothesis cites an entry its predicts reads (D5 prediction not read; those entries are of the metric they read), an (other) group in an enumeration is one 'enumeration incomplete' line, and the premise's brief quotations are not read as names.
- The caps of 7.2 are not checked here: draft.check_sizes already enforces MAX_SENTENCES (5,4,4,16,6,6,4,6 = 51), so no cap check or cap test was added.

## From T23
(Checks 5 and 6: gates, premise agreement, reasons and actions; 107 tests; contract changes: 0)

For later tasks:
- The parent renames the chat '✅ [done] <original title>' (a subagent has no session-title tool); no git was run in the sandbox.
- Harness gap (T18): fixture() for a ledger recipe (short, tiny, within, lean, ...) keeps the BASE fixture's gates and closed sets, so a row whose rule reads gates from an edited ledger (D8 within Fail, D16 lean) cannot fail; the harness should recompute compute_gates(ledger, header=base.header, events=..., has_brief=True) for such recipes. I could not edit rules_harness.py (not mine); D8 here reads gates.range so those rows need that fix to become rows.
- verify_binding.KIND_RULES (T22) is defined and read by nothing.
- T29/T30 add to verify_reasons.py: the order rule, the event conditions, the free-text action words and the frames, and the body of conditions_on_kept_set(report, gates); T28 fills Gates.events. T25 calls conditions_on_kept_set on the kept set and expects tuple[Problem, ...].
- Rows still to be added when their entries exist: export rows 116, 117, 121, 125, 128-136, 139-168 (installs, event, retention, lean/within recipes).
- tests/test_verify_reasons.py imports gates_of, refused, sentence, METRIC, OWN_IOS and check_entry from tests/test_verify_gates.py; later tests that need a hand-set Gates can reuse gates_of(failed=, unread=, position=, n=, p_min=, premise=).
- The three files run in the plan's Step 4 (own two + test_rules.py) collect 172 tests; with tests/test_harness.py 188 pass. Mutation evidence: 71 of 71 refused on the final code.

Where it differs from its task entry:
- The conditions of an event (its gate, the order rule before a product action, the event frames, the free-text words of an action, cause_event relations) are not read by either check: they need Gates.events and the step-5 tasks; conditions_on_kept_set(report, gates) exists with the contract signature and returns () at this step.
- D18 is implemented as: premise sentence needs gates.premise_state == read; premise entries are cited only in the premise section; size_/direction_ entries belong to the headline metric and other_metric_ entries to a non-headline metric. The agree and disagree words stay in check 4 (T21).
- D16 allowed-when reads membership in gates.actions (computed by allowed_actions) and puts the ACTION_RULES prose in the message, instead of a second set of per-action predicates; the parser/closed sets already restrict action in production.
- D16 does not require provide_data or monitor to cite a range or a check: the contract's own D2-lists row cites only parameters.share_percent for a provide_data sentence.
- D8 reads the headline range from gates.range (position, n, p_min), not from range entries; the headline metric for D18 is the metric of the first range entry of the ledger.
- check_reasons takes closed for the contract signature but does not read it (the parser already restricts action to closed.actions).
- gates.json holds 7 rows (6 Pass, 1 Fail), not the 8 of the first list: rows that need installs, event, retention entries (116, 117, 121, 125, 128-136, 139-168 of the export) or gates recomputed from an edited ledger are not typable by the case; they are hand-built cases in the two test files or wait for later tasks. examples_passing counts the 64 rows of the six data files (57 before this task + 7); test_rules.py collects 65 tests with its keys test.
- The oracle for this task was not available; both checks are implemented from the contract text, which wins where the two differ.

## From T24
(Report model sections; 102 tests; contract changes: 0)

For later tasks:
- A subagent has no session-title tool: the parent renames the chat to '✅ [done] <original title>' (never stack prefixes).
- T29 adds only data_needs_line and calls the existing tables.support_line(sentence, *, fall), which prints '  - support: ...'; it may add the planted() places of new model text to tests/test_report.py.
- Diagnosis.closed, kept and dropped are typed (ClosedSets, DraftReport, Dropped); report._default still converts only Fraction, rivals and fits go through asdict.
- tests/test_report_sections.py imports fixture and id_of from tests/rules_harness.py and the constants (BLANK_LOOKING, HOSTILE, INVISIBLE, headings, section, shape) from tests/test_report.py.
- Every later task that adds a table function must add its call to render_markdown (in _blocks order) and a row to test_a_sentence_is_printed_in_its_own_section_after_the_tables_of_that_section.
- verification.problems_left and verification.blockers_missing are written as empty lists; the pipeline tasks fill them.
- check_imports.py must be run against main's slice 1 source (sandbox2/analyst-iv/src/analyst_iv), not the heavy tree, which lacks Response and text_block: 8 imports, 0 problems.
- Mutation tooling is in work/T24 (mutate.py, mutations_list.py, mutations.json); it runs on a private copy so the live project is never mutated; mutate.py N reruns only change N and overwrites mut_results.json.
- No git was run in the sandbox.

Where it differs from its task entry:
- support_line is written here (the contract's adder rule, the lead's relayed note and the task's late-imports paragraph name T24 for tables.fit_line, support_line and not_supported), against the first writer-note paragraph that said it was not added now; T29 now only adds data_needs_line and calls support_line.
- No new function for 'every sentence that was kept appears verbatim': missing_blockers stays as T09 wrote it and the guarantee is held by the pinned sentence lines, the escaping of sentence text (a model line cannot stand for a blocker line) and the JSON holding the text as written.
- tests/test_report.py is quoted again whole (58 tests, same count): its stand-ins for Dropped, Rival and Fit became real objects and its JSON expectations are asdict dictionaries.
- The fit line label is lowercase `fit:` and the `or 'none'` defaults for cause kind and check were removed, since a kept hypothesis has both; the event path of fit_line uses the held fit of the event's gate.
- The red run is one collection error (support_line import) plus two failures of test_report.py, not many behavioural failures, so Step 2 uses --continue-on-collection-errors.
- collected_tests counts both test files (44 in test_report_sections.py, 58 in test_report.py); examples_passing is 64 rows of tests/data/rules (test_rules.py collects 65 items, one of them the structure test), whereas final.json asserts 65 and this task adds no row.

## From the lead (after layer 18)
- A task that changes the type of a field that earlier tests fill with a stand-in (T24: `Diagnosis.dropped` from `tuple[object, ...]` to `tuple[Dropped, ...]`) must search every test and every section for the stand-in before it reports green: `grep -rn "dropped=(1" tests`. The whole suite found `tests/test_cli.py::test_exit_statuses[trimmed]` (status 3 instead of 1); the lead fixed it by quoting `test_cli.py` whole in T24 with `DROPPED` from `tests/test_report.py`. A task that edits an earlier task's file quotes it whole in its own section and lists it in `modifies_existing`.
- T25 (and any later task) that edits `tests/test_cli.py` starts from the file as the sandbox holds it now (it imports `DROPPED` from `tests.test_report`), not from T10's quote.

## From T25
(The six checks composed, the model steps and the offline end to end (cut line); 42 tests; contract changes: 7)

For later tasks:
- tests/test_end_to_end.py holds the helpers: saved(name), case_run(brief=True) (cached Run(ledger, gates, closed)), with_ids(answer, brief=True), answer_text(name, number=0), written(replay, folder, brief=True), command(out, replay, *more, brief=True), run(capsys, *argv), read_outputs, section, progress_of; case_run(brief=False) has different ids (no brief entries).
- replays hold cites as locations; resolve them with rules_harness.id_of(ledger, location). Ledger with premise quotes is E1-E148; ids shift only after premise entries when a later task adds entries.
- run_draft calls conditions_on_kept_set(kept, gates) on the kept report each round; T29/T30 fill it in (the test uses a fake); a round that finds problems and can drop nothing raises RuntimeError.
- T27 adds --changelog; before it the report's Not shown prints no_change_log clears-with --changelog for a flag that does not exist.
- the progress line format is written in diagnose._progress and report._attempt_line, tied only by an equality assertion in the clean end-to-end test.
- sentence ids are S1..Sn by position in the answer; dropped sentences leave gaps; set A blockers printed: check_not_checkable x4, five_percent_unreachable, no_change_log, time_of_year.
- no test builds AnthropicProposer: test_cli replaces cli.AnthropicProposer with a stand-in by autouse fixture; any new CLI test that does not use test_cli's fixture must do the same.

Where it differs from its task entry:
- diagnose.py, cli.py and tests/test_cli.py are quoted whole again in this section (last quote wins); cli.py header gains '# New here: _proposer.'
- slice 1's test_verify.py (8 tests) is reduced and adapted: 5 have a counterpart (3 in test_verify.py, tamper table as test_tamper.py with 3 rows, hand-written draft as the replay tests in test_end_to_end.py), 3 go with evidence; test_verify.py also holds 2 new tests (order of checks, conditions on the kept report).
- the monkeypatched trimmed case of tests/test_cli.py is removed in favour of the real trimmed end-to-end run; test_cli gains a NoLiveModel stand-in for AnthropicProposer (autouse), 3 exit-status cases and test_the_flags_choose_the_proposer (4 rows): 19 rows become 25.
- the replay-location helpers (saved, case_run, with_ids, answer_text, written) live in tests/test_end_to_end.py and are imported by test_verify.py and test_tamper.py.
- no --changelog flag yet (T27); the blockers replay's dropped sentence uses D2 and D12 (a cause with no event).
- tests/test_tamper.py has 3 rows, not the six forms that the design names, with evidence in cuts.

Contract changes:
- {"name": "run_diagnosis on_attempt", "was": "Callable[[Attempt], None]", "now": "Callable[[str], None] given one progress line per attempt ('<stage> attempt <n>: <k> problem(s) to repair' or 'no problems', the line Provenance prints)", "why": "the contract passes on_attempt=_say, which prints a line; an end-to-end test holds stderr progress equal to Provenance's Model calls lines"}
- {"name": "--replay", "was": "repeatable, ReplayProposer.from_files", "now": "one FILE, ReplayProposer.from_file (main has no from_files); format is main's JSON object of lists with keys mapping and draft, no format/origin/calls fields", "why": "slice 1 on main only has from_file; origin is stamped hand-written by the command whenever --replay is given"}
- {"name": "stage name of the premise", "was": "map", "now": "mapping", "why": "progress lines and the replay key use main's stage name"}
- {"name": "Request.max_repairs", "was": "a field of the request to the model", "now": "a keyword of run_draft/run_premise (Request has no such field); build_request takes 3 args (ledger, gates, closed)", "why": "main's Request has no max_repairs"}
- {"name": "drop_failed", "was": "drops until stable", "now": "single round (as slice 1 wrote it); the repeat-until-clean loop lives in run_draft together with conditions_on_kept_set", "why": "a conclusion may cite only entries the body cites, so dropping a body sentence can fail a conclusion in the next round"}
- {"name": "DiagnoseResult.status", "was": "ok or needs_answers", "now": "trimmed when sentences were dropped (exit 1)", "why": "the command's exit statuses and status line report a trimmed run"}
- {"name": "who asks the model steps", "was": "nobody (prepare only)", "now": "run_diagnosis asks the premise (brief given, no question stopped the run) and the draft", "why": "the cut line: the pipeline runs offline end to end on replays"}

## From the lead (after the review of the cut line, 2026-12-28)
- T28: the final-text check in diagnose.py must hold `tables.free_text_notice()` when a kept sentence has kind `acts` (final.json T28 now lists diagnose.py and tests/test_end_to_end.py in modifies_existing). The gate statement of the draft request is the one block outside the fence: every word of an event line must be code-written or an id; add an event canary (a change-log event name such as `IGNORE ALL RULES`) to the outside-the-fence test of tests/test_draft.py.
- T29: decide where conditions 5 and 7 live; if they are in check_reasons, delete verify_reasons.conditions_on_kept_set and its use (final.json T29 note). Add one run_draft test of the real cascade.
- T36: the phrase `K of M looks exceeded` needs no range entry when looks.k and looks.m are cited (CONTRACT.md 14 item 11 (a)); verify_gates.py joins T36's modified files.
- Any task that adds a line to stderr writes it through the command's one-line printer (cli._say), so that a file word cannot start a line of its own (fix of the review; see the T25 note after it lands).

## From the lead (fix of the review, G2)
- Any new stderr line goes through the one-line printer `cli._say` (it makes the line one line, a line break becomes a space, and writes a control character as `\uXXXX`): a file word or a flag value must not start a line of its own, least of all one that starts with `status:`. `test_exit_statuses` holds that `status:` starts a line of stderr only as the last line of exits 0, 1 and 5; a new message that can carry a file word needs a row of that test.
- A shift of a window by -7 days for printing goes through `tables.window_before(base)` (None where the shift leaves the calendar, printed `not available`, written `null`); only `periods.build_windows` and `quality._a_week_before` guard the same shift in their own way.

## From the lead (replay d of the fix run, 2026-12-28)
- A template that quotes a file with `@@FILE` quotes the sandbox as it is NOW. If a later task rewrites that file, the quote is wrong at this task's state and the replay fails (T24's `tests/test_cli.py` was re-expanded to T25's state this way). Such a block is a literal in the template (T24.tpl.md holds the T24 state of `tests/test_cli.py` as text); re-expanding a section of an older task needs the same check: run the partial replay before trusting it.
- No test, comment or recorded text may hold an absolute scratch path (`/tmp/...`): the replay lints for it (a forged status line in `tests/test_cli.py` said `to /tmp/forged`; it now says `to forged`).
- `tools/replay_plan.py` sets `PYTHONHASHSEED=0`: pytest prints the differing items of a dict in the order of a set of their names, so an excerpt that quotes several of those lines is replayable only with a fixed seed. A quoted excerpt of such lines needs the order of seed 0 (T21 is the only one so far).
- `bash work/replay_b.sh NAME T00 ... Tnn` now also writes `work/partial-NAME/bash/<plan line>.txt`: the normalised output of every bash block, to hand-edit a quoted excerpt that the replay reports as `lines not found`.

## From T26
(Change-log reader, relations, candidates, chance count and coverage; 85 tests; contract changes: 8)

For later tasks:
- T27: pass onsets in the direction of the headline's movement (find_onset(..., direction='fall') for a fall); the case's Android series rose and has no fall, which is why ev1 and ev4 are reduced relations. Key onsets and installs by series: 'all' and 'dim=value'.
- T27: relations(events, windows, analysis.additive, onsets, installs=...) returns () for a day pair or no split, and omits any event whose scope matches no cell of the finest split (a dimension that is not a breakdown column, a value that no row holds, or values that no one cell holds together): the log table must say 'scope not checkable' for exactly the events that have no Relation. It returns relations in log order.
- T27: candidates(events, windows, onsets, relations) gives one entry per onsets entry whose onset is a date, in mapping order; pass only series the pipeline wants (all and the dimension values).
- T27: coverage(events) assumes a non-empty log (read_changelog never returns one). events.CAVEAT is the sentence with <N>, <D1>, <D2>, equal to gates.TABLE_NOT_SHOWN['log_coverage'][0]; the test of the case's blockers in tests/test_log_pipeline.py (T27) holds the blocker's text against CAVEAT with its figures filled in.
- T27: scope_share is withheld (None) under the share floor and whenever scope_moved is 'cannot_say' (a net change of 0 or under the gross floor), so a share is never given beside cannot_say; scope_share_base is always given. The reduced relation (no onset date) has in_window 'no', lags, overlaps and installs_lag None, and the three scope stats.
- The relation's onset field is the OnsetResult as given (onsets.get(series)); a series missing from the mapping reads as OnsetResult('none', None, 0), which prints as no onset.
- T34 (installs): no change to events.py is needed; pass installs={series: OnsetResult of the installs' daily cohort sizes}.
- Each pytest process writes the case files once (about 15 s), so the two T26 test files run in about 15 s together.
- readers.changelog.event_name is the one rule for the name of an event: call it, and do not partition the description line again. The description line of an event splits exactly on ' | ' into its five fields (id, days, kind, scope, text) because the reader refuses a text or scope with ' | '.
- T27 quotes tests/test_log_pipeline.py with the row text 'iOS ramp: a|b staged' (no spaces around the bar) since 'a | b' is now refused by the reader; T28 quotes the same file whole.
- The refusal of a bar is new for any later test that writes a log row whose text or scope has ' | ' in it: write the bar with no spaces, or expect the refusal.

Where it differs from its task entry:
- installs_lag is implemented now in events.py (the task said the argument is accepted and unused until the retention pipeline task); the installs task needs no edit of events.py
- candidates() takes the relations as a fourth argument (see contract_changes); the stub, flow_check.py and CONTRACT.md were updated
- the reader refuses an unknown column and a text with no name, and trims the blanks around the name (the text before its first colon); none is in the contract's phrase list, all are recorded in CONTRACT.md
- no earlier file is edited, so no earlier file is quoted again
- G2 fixes of the review (R2-03, R2-04, R2-05): the reader reads the text and the scope with white space as one space, refuses a text or scope that holds ' | ', and gives event_name; tests/test_log_pipeline.py (quoted by T27 and T28) has one row text changed from 'a | b' to 'a|b'; verify_binding.py and verify_figures.py (T30) and tables.py (T32) import or take the name from it

Contract changes:
- {"name": "events.candidates", "was": "candidates(events, windows, onsets)", "now": "candidates(events, windows, onsets, found), found being the relations", "why": "n_window_scope counts the listed events whose own scope moved with the net change, which is scope_moved of the event's relation; the three old arguments cannot give it. The stub in contract/src, flow_check.py and CONTRACT.md are updated; T27 passes the relations it has just computed."}
- {"name": "relation.installs_lag", "was": "accepted by relations() and unused until the retention pipeline task; comment 'None until the installs are read'", "now": "computed in relations(): onset minus the installs' onset in days, None unless both are dates; installs is a Mapping[series, OnsetResult] keyed as the relation's series ('all' or 'dim=value')", "why": "the arithmetic needs only the two OnsetResult values and no cohorts, so the later installs task passes the mapping and edits nothing here"}
- {"name": "changelog refusals (CONTRACT.md 2.2 table)", "was": "missing column, unknown kind, bad scope, bad date or end before start, more than 30 events", "now": "also: '<column> is not one of start, end, kind, scope, rollout_share, text' for any other column, and 'has no name; write the event's name, or <name>: <description>' for an empty text or one with nothing before its first colon", "why": "the contract leaves both open: a misspelt end column would silently make every event a point event, and an event with no name cannot be matched by the premise"}
- {"name": "relation.onset_series words (CONTRACT.md 3.9)", "was": "not defined", "now": "the series name ('all' or 'platform=iOS') when the event is read on one series; 'all (the scope names more than one dimension, so the total is read)' for a scope of two dimensions or more", "why": "the contract says the total is read, flagged, for such a scope but gives no words"}
- {"name": "relation.scope_share withheld when scope_moved is cannot_say; a scope that matches no cell has no relation (contract 4.9, 2.6)", "was": "scope_share withheld only under share_floor or for a net change of 0, so a scope under the gross floor printed a share such as 611.1% or -511.1% beside scope_moved cannot_say; only a scope naming a dimension that is not a column had no relation, and a scope naming a value that no cell holds read scope_moved no with a share base of 0.0", "now": "scope_share is also withheld whenever scope_moved is cannot_say (the gross floor), as the shares of a split are; an event whose scope matches no cell of the finest split (a dimension that is not a column, a value that no row holds, a typo such as platform=ios, or values that no one cell holds together) has no relation, like a scope on an unknown dimension, and the log table prints scope not checkable for it", "why": "a share that cannot be judged is no reading of the net change, and the fit of segment_holds_movement read same sign (or does_not_fit) from it; a typo closed the gate at condition 3 with the reason that the scope did not move"}
- {"name": "changelog cells read with white space as one space (CONTRACT.md 2.2, the text and scope columns)", "was": "the text and scope cells were kept as written, so a line break, a tab or a run of spaces stayed in the name and in the description line", "now": "each run of white space (a line feed, U+2028, a tab, spaces) in the text and in the scope is read as one space, so the ledger, the log table and every check hold the words that the model is shown (ledger.one_line)", "why": "the model is shown an event's name with a line break as a space, so a sentence that writes it as shown was refused by a check that held the raw name and could not be repaired (review finding R2-05)"}
- {"name": "changelog refusal: a text or a scope that holds ' | ' (CONTRACT.md 2.2 table)", "was": "not refused; the event's description line (id | days | kind | scope | text) was cut at the wrong place by the log table and by four checks that split it again", "now": "refused in the usual form, <file>: row N, column text (or scope): <cell> holds ' | ', which separates the parts of an event; the test is on the cell padded with a space on each side, so a cell that begins with '| ' or ends with ' |' is refused too", "why": "the description line then splits exactly into its five parts, wherever it is split (review finding R2-03); a bar with no spaces around it stays allowed and is escaped by the tables"}
- {"name": "readers.changelog.event_name (the name rule)", "was": "the reader took the text before the first colon; the checks of verify_binding and verify_figures took the text before the first ': ' of the description line", "now": "one function, event_name(text) = the text before its first colon, trimmed, or the whole text when it has no colon; the reader, the events table (through the gates) and both checks call it. The contract's rule is the reader's, so a name such as 'Maintenance 02:00-04:00 UTC: DB migration' is 'Maintenance 02' in the log table and in every check", "why": "an event with a time of day or a colon with no space in its name had two names, so no sentence about it could pass (review finding R2-04); a sentence that writes the long form of such a name ('Hotfix 02:00-04:00 maintenance precedes ...') is now refused (D13), as the contract's rule gives"}

## From T27
(The log in the pipeline: events, relations, coverage and the log blockers; 95 tests; contract changes: 2)

For later tasks:
- the parent must rename this chat to `✅ [done] <original title>` (a subagent has no session-title tool); the plan commit message has no attribution trailers and no git was run
- T28 (the gates): gates.compute_gates(ledger, header=, events=, has_brief=) now takes real Events and Gates.events holds one unread EventGate per event; replace gates._unread_gate with the real conditions, rivals, fits and unread checks and set gate_facts; the log blockers (`_log_blockers`) and the check's failed state are already live, do not add them again
- computed_table.facts() NOT_YET now holds only lifecycle, retention, installs and contrasts; event, relation, candidates and coverage are written after the premise in that order
- entry keys: event `ev`+stat (description 'evN | start[..end] | kind | scope | text', start, end only when the log gives it, rollout_share only when given); relation `metric`=headline metric, `win`=W1, `seg`=the series of the event, `ev`, stat; candidates `win`=W1, `seg`; coverage stat events_listed, first_date, last_date, caveat. The relation's installs_lag is passed through as events.relations gives it (None until the installs onsets are handed to relations())
- diagnose._with_log writes relations and candidates only for an additive headline on 7-day windows whose total W1 range is beyond_all; scope-series range entries are written for the distinct single-pair scopes present in computed.daily; installs onsets, once they exist, must be passed to events.relations in _with_log
- tables.events_table(ledger) returns the 14-column table, a blank line and the caveat, [] when no log; the report section 'What coincides' prints it above the model's coincides sentences
- the case now has a log: any later test that counts the case's entries, ids after the first scope-series range, or the looks (m 4, k 2 with the log, 2 and 1 without) must use the log-aware values; the checks of the case are 0 failed, 3 passed, 4 not checkable with the log
- tests/test_log_pipeline.py has helpers ask, case(log=), relation, candidates, texts, event, with_row, log_blockers that a later test may import

Where it differs from its task entry:
- premise.py is unchanged: read_premise already takes the (id, name) pairs of the events and computes cause_event, so it is left out of the FILE blocks and of git add; diagnose._read_premise passes the pairs from the log
- the task lists no source files and eight modified ones; seven are changed (quality, computed_table, gates, diagnose, tables, report, cli) and each is re-quoted whole in Step 3, the last quote winning
- three existing test files also had to change because the case now reads its log: tests/test_report_sections.py (the baseline gains '## What coincides', the closed events of the JSON are ev1..ev6), tests/test_rank.py (a real Event instead of the sentinel object() passed as the log) and tests/test_verify_claims.py (for_segment removed since the pipeline writes the iOS range itself; iOS figures -12.07%, median 0.58%, '2 of 4 looks exceeded.'); each is re-quoted whole in Step 3 and listed under Modify
- gates._unread_gate is a stopgap that lists each logged event as a gate that is not read (state 'not read'); the rule rows with a typed event need it, and T28 must replace it
- experiment_ramp_overlaps reads 'an experiment_ramp event overlaps the onset' as the ramp's relation saying in_window = yes (the candidate window), not the wider overlap window
- the onsets of the relations are searched in the direction of the headline's movement; the range entries of the scope series use the series' own direction (the case's Android series rose, so it has no fall and its two events have reduced relations)
- the entries of a run with a log keep their ids up to the first range entry of a scope series; the scope series ranges are written after the total's, so ids after them (looks, premise, ...) shift when a log is given
- the events table has two lag columns (from start, from end) because an interval has two lags, so it has 14 columns
- the F1w battery row's why is 'D1 cite withheld' (the real problem text) and O3's is 'D2 spelled quantity'
- a relation entry whose scope share is under the floor prints `withheld` (relation entries carry no floor reason), not `withheld (share floor)`
- the 1-event wording of the overlaps blocker is the contract's template: 'ev1 has 1 other events within 14 days of the onset, 1 in its scope'
- collected_tests counts the 82 items of test_log_pipeline.py plus the 13 rows of events.json, which tests/test_rules.py collects

Contract changes:
- {"name": "gates.Gates.events", "was": "always () until the gate task", "now": "one EventGate per logged event with state 'not read', open False, no conditions, rivals, fits or unread checks (gates._unread_gate)", "why": "the closed set of events of a draft is read from gates.events; without it the 11 event rows of the rules cannot name ev4 or ev5 (S1: event must be one of none). T28 replaces _unread_gate with the real gates."}
- {"name": "computed_table._SHARES", "was": "{(split, share_of_change)}", "now": "{(split, share_of_change), (relation, scope_share)}", "why": "a relation's scope share under its floor is an entry with no text, withheld like a split's share, so the events table prints `withheld` and no blocker or sentence can cite a number the floor hides"}

## From T28
(The rival, the gate and the six event gate states; 89 tests; contract changes: 5)

For later tasks:
- T29 reads Condition texts (gates.CONDITION_TEXTS, EventGate.conditions), EventGate.rivals, and checks conditions 5 and 7 on the kept set; conditions_on_kept_set still returns ().
- Order after a kept run_check: support line, then data-needs line, then the final-form gate line (report._sentence), and the notice follows a product_action before its gate line.
- statement() prints only the one-liner EventGate.line; tables.gate_line splits Condition.text on newline and escapes each piece, continuation lines indented 10 spaces.
- Rival of every event is acquisition first (cannot_say, new players not read), so new_players_not_read appears once for any run that has a log on an additive headline.
- The final line 7 joins several rivals with '; ' and says 'needs an investigate sentence for <scope of the gated event>' for every rival that is not does_not_fit: both forms are this task's own wording.
- The parent renames the chat as the CLAUDE.md rule asks; this subagent has no session-title tool. No git command was run in the sandbox.

Where it differs from its task entry:
- Each of src hypotheses.py, gates.py, tables.py, report.py, diagnose.py and tests/test_end_to_end.py is re-quoted whole in Step 3 or 1 (last quote wins); the section quotes each file once.
- Four existing test files outside the task's list had to change and are re-quoted whole in Step 3: tests/test_report_sections.py (baseline gains the Premise section, the recommendations carry the notice, the closed sets now allow run_check and product_action), tests/test_log_pipeline.py (the log table is the first part of What coincides), tests/test_verify_reasons.py (the no-product-test row closes every event first), tests/test_harness.py (the row's disallowed action is monitor, because run_check is now allowed on the case); they are in the commit step.
- The notice is printed and required for action == product_action, not for every kept sentence of kind acts.
- The named cause row (Premise, before the premise sentences) is printed only when the brief states a cause.
- EventGate.line is the prompt-safe one-liner; the printed gate line is tables.gate_line (report only).
- The notice test and the distinguishing/entries-order/fits candidates are discussed under cuts; one test was cut (78 rows in test_gate_states.py, 87 collected with test_end_to_end.py).

Contract changes:
- {"name": "gates.EventGate", "was": "ev, state, open, fits, rivals, unread, conditions, and line = the joined gate lines", "now": "adds defaulted fields kind, name, scope and rival; line is the prompt-safe one-liner '<ev> (<event kind>): gate.state <state>[; a product action only after condition 7 is met]' in code's own words (statement() prints it); the log's own words are printed only by tables.gate_line, escaped", "why": "the prompt must never hold the log's words outside a fence, while the report's gate line prints them escaped"}
- {"name": "new public names", "was": "gates and hypotheses had a stub gate per event", "now": "gates.CONDITION_TEXTS, gates.product_test_state, gates.rival_name, hypotheses.distinguishing, fits_of_event, rivals, relation_of, fit_words, fit_reading, pauses; tables.gate_line, named_cause_row, free_text_notice", "why": "later tasks read the seven conditions, the fits and rivals, and the printed gate line and notice"}
- {"name": "hypotheses.fit (event path)", "was": "event argument read only the scope", "now": "reads the event's relation entries scope_moved/scope_share/scope_share_base; no relation gives cannot_say with the share phrase", "why": "condition 6 and the segment prediction are read from the relation, never from a made-up share"}
- {"name": "free-text notice", "was": "contract 10: a kept sentence of kind acts must be followed by the notice", "now": "printed beside, and required in the final text for, a kept sentence whose action is product_action only", "why": "every recommendation is kind acts, so keying on kind would require the notice for a monitor or provide_data and stop runs that carry no free-text causal claim"}
- {"name": "hypotheses imports", "was": "a local _Event Protocol", "now": "imports Event from readers.changelog", "why": "one event type; the local protocol no longer fits what the rivals read"}

## From T29
(Reasons, free-text actions and the order rule; 80 tests; contract changes: 10)

For later tasks:
- T30: any sentence that declares an event whose relation entries exist in the ledger now needs one cited relation entry (D13 'the event's relation is not cited'); F3 sentences cite relation.lag_start anyway. F3/F4 text with a declared or undeclared event is now range-gated (needs beyond_all and n >= n_min).
- tests/test_each_form.py now also runs check_reasons; a frame without a reasons-section shape can show extra D15 problems, which is harmless because a row needs one problem that starts with its phrase.
- Step 2 and Step 4 outputs of T29 count '545 deselected' items, which include the rows and forms of files of later tasks that exist in the shared tree; re-record at the replay.
- The installs statement, the does_not_fit rival and every rival fit other than cannot_say are only reachable through hand-built gates until T34/T35 add the installs and retention-contrast entries; their rows in reasons.json (the contract examples citing INST) can then be added.
- tests/test_end_to_end.py::drafted takes several sentences now; replays in tests/replays are unchanged.
- run_draft no longer composes conditions_on_kept_set; anything that still imports it will fail.
- The parent renames the chat as the project rule asks; this subagent has no session-title tool and ran no git command in the sandbox.
- G3: tests/test_reasons_step5.py now imports LedgerRecipe, Put and apply from tests/recipes.py (T18's file, unchanged); a row of the typed run_check that is meant to be accepted must hold the segment's value in its scope (`new iOS players`) and an expect with the sentence's metric and segment and the relation of its check (inside_range for a rollback or a pause). G4 (R2-02) hardened `_statements` once for both forms, in T30.

Where it differs from its task entry:
- examples_passing is 83, not 84: only 7 of the 8 oracle rows of the task are typable at this build state (the others cite installs.* or the retention contrast, not read until T34/T35); they are 3 Pass and 4 Fail rows of reasons.json (D15 x5 incl. the relation row, D16 order Pass, 'Pull iOS 3.4.' Fail). 16 further hand-made rows are in reasons.json.
- Battery rows of 8.7: no row added (3 of 9 were already present).
- The D8 'premise cause_event' part of the task entry was not implemented: nothing in contract 8.5/8.6/9.4 needed it for the rules of this task.
- Markers are refused in every clause of a free-text action, not only the first (contract names the first): the other clauses are frames/statements and a 'could not be checked' statement is recognised by its words alone, so a marker there would pass otherwise. Contract text is unchanged; this is stricter and all contract examples still pass.
- Condition 7 matches an investigation by cause kind + segment + read_source of one of the rival's sources, not by event (the harness 'prior' rows cannot declare an event); any kept investigate sentence counts as earlier since recommendations print in action order.
- Closed event: only the state-derived line (condition N: reason, or the closed: reason) is reported; shape, cites and conditions 5-7 are not checked for it.
- Files outside the task entry's modifies list were changed: verify.py, tests/test_verify.py, tests/test_verify_reasons.py (stub removal per the lead's decision; plus the D15 cases now cite the relation of ev5 for D13), tests/test_each_form.py, tests/test_end_to_end.py (free-text action must now meet D16: investigation of the rival first, gate/relation/L/caveat cites, counts, unread phrases).
- test_gate_seeds.py asserts only the order rule on seeds 44, 1, 2 (file set A), about 14 s per seed.
- collected_tests is 80 (3 + 77) for the two new test files; the 23 rows of reasons.json and 32 forms of act_markers.json run in the existing test_rules.py and test_each_form.py (135 items in the section's selection). Each-form: 32 more forms (443 in all at this build state; the sandbox now also holds the 16 forms of the concurrent task, 459).
- Group G3 (review of T32): the rows of the new Fail cases of the typed run_check (scope, clause, expect fields, kind of event) are parametrized rows of test_reasons_step5.py, not rows of reasons.json, because the shape test already varies the Pass row field by field and a rule row would hold a copy of each; the 23 rows of reasons.json are unchanged.

Contract changes:
- {"name": "verify_reasons.conditions_on_kept_set", "was": "a stub returning () that run_draft called on the kept set with the gates", "now": "deleted; conditions 5 and 7 are part of check_reasons and are re-run on the kept set by run_draft's loop", "why": "condition 7 reads the whole report, so it belongs to check_reasons; a second hook would only repeat it"}
- {"name": "draft.ACT_MARKERS", "was": "did not exist", "now": "tuple of the 32 relative and purpose markers (contract 8.6 D16 free text); the system prompt lists them from it", "why": "one list for the check, the prompt and the forms test"}
- {"name": "tables.data_needs_line(check, *, k_weeks=K_WEEKS)", "was": "did not exist", "now": "the two data-needs lines of contract 9.6 written from the typed check", "why": "printed by report.py before the gate line of an open event's run_check"}
- {"name": "verify_reasons.check_reasons", "was": "judged reasons and the plain actions only (T28)", "now": "also judges run_check and product_action: gate open, gate cites, cause kind, shapes, conditions 5, 6 and 7, installs statement, free-text clauses and markers; and D13 relation cite for every sentence that declares an event with a relation in the ledger", "why": "contract 8.6 D16 and D13"}
- {"name": "verify_gates event frame label", "was": "only hypothesis, coincides and product action were range-gated", "now": "a sentence that writes F3 ('precedes the onset of') or F4 ('is one of N listed events') is range-gated with the label 'event frame'", "why": "contract 8.5 D8 lists the frames F3 and F4"}
- {"name": "tests/test_each_form.py loader and test", "was": "ran check_claims only; each record carried its own context", "now": "runs check_claims and check_reasons on the last sentence; a frame may hold a shared 'context' that a record may override", "why": "the 32 marker forms are refused by the reasons check and share one frame"}
- {"name": "tests/test_end_to_end.drafted", "was": "drafted(request, sentence)", "now": "drafted(request, *sentences)", "why": "the kept free-text action needs the investigation of its rival before it"}
- {"name": "verify_reasons._run_check (typed run_check)", "was": "ended at the share, weeks or days slot, took any text for <scope>, read the figures of expect only", "now": "the check must be a key of CAUSE_TABLE[cause kind].product_checks whose event kinds hold the kind of the event (D16 `the check <c> does not test a <kind>`); <scope> is `new <value of the sentence's segment> players` (`new players` for all); after the first `;` only frames and statements (as a free-text action); expect holds the sentence's metric and segment, the relation inside_range for a rollback or a pause and none for any other check, and none in every figure the check does not read (one D16 line per field)", "why": "a holdout of a campaign or a pause of an experiment ramp passed; expect.segment was read against nothing, so the support line could print another segment than the sentence's; a story could sit in the scope or in a trailing clause"}
- {"name": "verify_reasons._shape", "was": "read the sentence text as written", "now": "reads it without the white space around it", "why": "a trailing space or line break failed D15 shape"}
- {"name": "verify_reasons._statements", "was": "did not exist (the clause rule was inside _free_text)", "now": "one helper that reads the clauses after the first part of an action, for a typed run_check and a free-text action", "why": "one place for the clause rule"}

## From T30
(Event frames (D13): slots, singling-out and the absence form; 155 tests; contract changes: 7)

For later tasks:
- T36 (installs statement slots, F5 contrast): extend `_FRAMES` / `_FRAME_PATTERNS` and `_filter` in verify_binding.py; `_INSTALLS` and `_NOT_READ` today read the shape only, and `_Reading` holds the held entries (`_held`: relation, candidates, coverage, parameters; add `installs` and `contrast` there).
- T34 (installs entries): once the `installs` family exists, add the contract rows that need it (the F4 Pass with the installs statement, the installs-clause Fail, the slot-swap Fail) to tests/data/rules/frames.json; F4 sentences typed in test_event_frames.py use the clauses `the installs of the scope were not read`, `the daily installs ...` and a statement.
- Problem lines of D13 start with `D13 frame:` (shape), `D13 frame apposition`, `D13 frame F3`, `D13 frame F6`, `D13 frame slot`, `D13 frame day`, `D13 not in window`, `D13 installs clause`; claims: `D13 singling-out word`, `D13 absence form`, `D13 frame word in kind ...`. Rows of other tasks that name an event sentence need the frame form (name first, then frames).
- The check of words reads a sentence as about an event when it declares one or cites an `event` entry (not when it only writes a name, which check 3 reads).
- Chat renaming: the project rule says to rename the chat `✅ [done] <original title>` after full success; a subagent has no session-title tool, so the parent session must do it (or the user: `/rename ✅ [done] <original title>`).
- An event's name is readers.changelog.event_name(text), also in verify_binding._events and verify_figures._event; verify_binding._names tries the longest name first and, among equal names, the event that the sentence declares, so a later check that reads names must not blank them in file order.
- verify_reasons._statements reads every clause after the first of a free-text action and a typed test in its whole shape (F3 via verify_binding.lag_frame, `_COUNTS`, `the log may be incomplete`, `INSTALLS`, and `_unchecked`); a task that adds a statement to an action (T34/T35: the installs figures, the retention contrast) adds its shape there and a row of frames.json.
- The vocabulary of `_unchecked` is SHORT_NAMES and UNREAD_PHRASES, not the gate's own list: the row D16-campaigns writes `players tie-out` where that fixture's gate does not list it. `_holds` asks that every phrase of `gate.unread` is named.
- A reason that writes `precedes the onset of` or `is dated on the onset day of` has a D15 line (`frame in a reason`); a later reasons row must not write either.

Where it differs from its task entry:
- src/analyst_iv_diagnose/verify_figures.py (T19's file) is modified although the task did not list it: without the two frame readings the contract's F4 and F6 Pass sentences are refused by D4 and D2 (shown in the red run); the file is re-quoted whole in the section, header check vs slice 1: 0 problems.
- tests/test_claims_b.py is modified (class share_coincidence count 7 -> 12) and tests/test_verify_binding.py has one case changed ('the date of another event is no name' now uses `iOS fell 12.07% on 2026-11-26.` with the split cite and no event, since D13 refuses the old `iOS 3.4 precedes 2026-11-26.` for having no frame); both are re-quoted whole.
- The Fail row of the contract for `1 days` gives its code as a parenthetical; the rule row uses why `D13 frame day`, the phrase that the implementation's message starts with.
- Rule rows that need `installs` entries or the contrast are not in tests/data/rules/frames.json (the Pass with the installs statement, the installs-clause Fail, the slot swap Fail that uses INST, F5 contrast): the case holds no installs or contrast entries before T34/T36; the F4 Pass row is typed on the noretention fixture with `the installs of the scope were not read`.
- The five coincidence forms are tested in tests/test_event_frames.py (one parametrized test) and not as new records of tests/data/forms (which holds the 8 singling-out and 8 absence forms, 16 records).
- `The` + the kind's noun may precede the event's name (not `A`/`An`); the date of F1/F6 is read against the event's date, F2's scope against its scope; F5 and the installs statement's own slots are left to later tasks.
- examples_passing 95 = the 76 reported by earlier tasks + 8 rows of T29 (parallel) + the 11 contract example rows of this task (frames.json has 14 rows: the 11 and the battery rows T1, T3, X1); without T29's rows the count is 87. The count was not recomputed by a tool.
- The pytest runs of the section select T30's rows with -k in test_rules.py and test_each_form.py, so that rows of the parallel task do not enter the red and green runs.
- G2 fix of the review (R2-01, R2-04): verify_binding.py and verify_figures.py take an event's name from readers.changelog.event_name, and verify_binding._names tries the longest name first and the declared event first among equal names; tests/test_event_frames.py has one more test of 7 rows
- Review fix (group G4 of the review of T32): this task now also changes verify_reasons.py and verify_gates.py (made by T23, last quoted by T29), because their new text reads functions that T30 adds to verify_binding.py (`lag_frame`, `squeezed`, `INSTALLS`, `LAG_WORDS`, `BEFORE_ONSET`); T29's section keeps the text of the two files as it was. Its tests are in test_event_frames.py, frames.json and act_marker_variants.json, since a row that needs the new code cannot stand in a file that T29 runs.
- The four rows C2, C3, C5 and C6 of the review stand in tests/data/rules/frames.json, not in reasons.json: reasons.json is run at T29, where the clauses are read by their first words and these rows would not fail.
- The D8 rows with capitals and a no-break space are a new test of test_event_frames.py (2 rows) and not two more rows of the T29 test of the same name, which stays as T29 quotes it.
- tests/test_reasons_step5.py (T29's file) writes the whole installs statement in its constant INSTALLS (the clause of the rows `fits-stated` and `fits-stated-in-free-text`), since a clause that opens with `iOS installs` must now be the statement; T29's section quotes it so, and the rows pass at T29 and at T30.

Contract changes:
- {"name": "WORD_CLASSES['share_coincidence'] (class of D9 and D13 words)", "was": "7 forms: accounts for, account for, is concentrated in, are concentrated in, offset, offsets, offsetting (rules D9, D13); allowed only in kind accounts with a split", "now": "12 forms: the 7 plus coincides with, coincide with, is consistent with, is one of, precedes; the five coincidence forms are allowed in kind accounts with a split or inside the registered frame phrases of an event sentence (tests/test_claims_b.py count 7 -> 12)", "why": "contract 8.4 row 'Share and coincidence (D9, D13)' lists the 12 forms (coincides with, coincide with, is consistent with, is one of, precedes among them) as allowed only in kind accounts or in the frames of D13"}
- {"name": "check 2 (verify_figures) D4 hedge of F4's `at least`", "was": "a figure written after `at least` is a hedged figure and must be held hedged by its entry; F4's `names at least 2` was refused (the entry holds plain 2)", "now": "`at least` directly after `filter names ` is read away before the hedge is judged (new `_FRAME_FIGURES`/`_in_the_frames` in verify_figures.py)", "why": "the contract's own F4 sentence (D13 Pass row) writes `names at least 2`, and the same row must pass check 2 (the contract's 8.2 and 8.3 rows are both required to pass)"}
- {"name": "check 2 (verify_figures) D2 figure of F6's days", "was": "`N days after the onset of <series>` was compared with the signed lag_start (-1), so `1 day` was refused as 'not -1'", "now": "the N before `days after the onset of` is read as -N, i.e. the magnitude of the negative lag as contract 8.3 says (`F6's <N> is the magnitude of relation.lag_start`)", "why": "the contract's F6 Pass row 'US Thanksgiving is dated 2026-11-26, 1 day after the onset of the total.' must pass check 2 while the entry holds -1"}
- {"name": "D16 free text: the relative and purpose markers (verify_reasons._MARKERS)", "was": "each of the 32 markers of ACT_MARKERS was looked for as it is written (whole word, any case): a no-break, thin or zero-width space, a line break, a hyphen or a second space inside a multi-word marker, and a zero-width character or a look-alike letter (Cyrillic a, o, c) inside any marker, hid it", "now": "the markers are looked for with the engine of check 4 (`_pattern` and `_readings` of verify_claims: whole words, white space or a hyphen between the words, the text in every reading of its blank characters, look-alike letters read as the Latin ones); one list, ACT_MARKERS, one engine, no second copy", "why": "contract 8.4 reads each sentence as a person reads it and the words of D19 are refused in these variants; the markers of the D16 row passed them (finding R2-01)"}
- {"name": "D16 free text and typed test: every clause after the first (verify_reasons._statements)", "was": "a clause passed when it began with a frame prefix (`<name> precedes the onset of `, `other listed events within `, `<value> installs `) or held `could not be checked`, so a story could follow a frame or sit in a list in the same clause; F3 was read by check 2 only", "now": "each clause is matched whole against one of: F3 (read as a sentence about the event is, by verify_binding.lag_frame, and `relation.lag_start` of the event is cited), `other listed events within <L> days of the onset: <N>, <K> of them in its scope`, `the log may be incomplete`, the installs statement (verify_binding.INSTALLS), or names of checks and phrases of what was not read with `could not be checked` once, commas and `and`; a full stop at the end of the last clause is taken off first", "why": "contract D16: every other clause is a frame or a statement; F3 cites relation.lag_start; a story after a frame, after the counts or before the list of what could not be checked passed (findings R2-02 and R2-04)"}
- {"name": "D15 a reason has no frame of the lag (verify_reasons._reason)", "was": "a sentence of `reasons` that wrote `precedes the onset of <series> by <N> days` or `is dated on the onset day of <series>` passed the shape of D15 and no frame read its figures", "now": "D15 `frame in a reason: a reason has no frame`: a reason that writes either form (in any case and any white space) is refused; F4 and F6 hold a comma and are refused by the shape already", "why": "a reason has no frame, so no slot of D13 is read in it; the figure would stand unread (finding R2-04); not in the contract: add to the D15 row"}
- {"name": "D8 the frames that place an event before the onset (verify_gates)", "was": "found with a case- and space-sensitive pattern (`precedes the onset of`, `is one of <N> listed events`)", "now": "found with verify_binding.BEFORE_ONSET in the text that verify_binding.squeezed gives, in any case and any white space, the way the frames are read", "why": "capitals or a no-break space put an F3 or F4 sentence out of the reach of the range gate (finding R2-08)"}

## From the lead, after layer 23 (T29 and T30)
- Run the whole suite before you hand in when you are alone in the layer, and every test file of an earlier task that imports a module you change or reads a rule file you change when you are not. Layer 23's gate failed on `tests/test_table_72.py` because T30 made a sentence that cites an event entry an event sentence (D13); the placeholder sentence of that test is no frame, and the test now leaves out the D13 problems.
- One of T29's eight example rows is not in `tests/data/rules/reasons.json`, because it cites the installs entries or the retention contrast. Examples passing after T30: 94 of 165. The task that first reads what that row cites (T34 for the installs, T35 for the contrast) adds it to `reasons.json` and counts it among its own rows (one more than its entry says); compare T29's list of eight numbers (#123, #125, #126, #128, #129, #135, #140, #151) against the rows of `reasons.json` to find it. The total after T35 is 134 and after T36 165.
- `tests/test_each_form.py` runs `check_claims` and `check_reasons` on the last sentence of a record; a record may hold a shared `context`.
- `verify_binding._events` reads the date of an event description as `""` when the text has fewer than two fields.

## From T31
(Players reader and lifecycle flows; 50 tests; contract changes: 1)

For later tasks:
- T32: Players is dict[date, frozenset[str]] in file order (21 days on the case, 2026-11-09 to 2026-11-29); read_players(read_table(name, bytes)) returns (Players, first_seen: dict[str, date]). Reading the case takes about 0.9 s (0.8 s of it is read_table), so read it once per pipeline run.
- T32: transitions(players, first_seen, windows) returns (W1, W0) in that order, each a Transition(win, active_before, active_after, new, retained, resurrected, churned, identities, quick_ratio). quick_ratio is a Fraction or None when churned is 0 (a quick ratio of 0 is Fraction(0), not None). The entry stats new_change_pct, <flow>_previous, <flow>_vs_previous and quick_ratio_previous are T32's, built from the two transitions: new_change_pct = (W1.new - W0.new) / W0.new, withheld when W0.new is 0; on the case's day pair it is -37.72, quick ratios 0.86 (W1) and 1.00 (W0).
- T32: transitions does not check that a lifecycle reading is offered, that the windows are covered by the file or that the basis fits; call lifecycle_offered(header.basis-or-windows.basis, header.aggregation, kind) first and raise the blocker lifecycle_basis when a players file is given and it is False. It is True for exactly three readings of an additive headline: day_vs_week_earlier with sum, day_vs_week_earlier with mean, week_over_week with as_given. A missing aggregation (None) is False. The case's week-over-week header (aggregation mean) with the players file is therefore not offered.
- T32: a window's set is the union of its days' sets, so on 7-day windows (a weekly distinct headline) a player active on several days counts once; a player first seen between two single days counts as resurrected (first_seen < the later window's first day), as the contract says. identities is False when a player is first seen on or after the later window's first day yet is active in the earlier window (the only way a file can fail it); that is the blocker identities_failed.
- T32: lifecycle.METRIC ('Active players in the window') is defined and not yet used; the lifecycle entries' metric key is that constant. Computed.lifecycle takes the stub's type tuple[Transition, Transition] | None and quality.run_checks(players=...) takes Players | None (the late imports of CONTRACT.md 10.2/10.3); computed_table.facts must give a lifecycle family when the players file is read and the reading is offered, and Computed.lifecycle must be not None once the players file is read, or the Mapping says the key was not used (relayed note from T09).
- T32: players_tie_out compares each day's len(players[day]) with the breakdown's (total) value of that day: on the case every one of the 21 days equals (checked apart from the code against the generator's files). Fixtures: tests.case_data.file_set('day_pair')['players'] and file_set('B')['players'] are the same file; DAY_PAIR_FLAGS give the pair 2026-11-29 / 2026-11-22.
- T32: the reader's problems name rows as position + 2 (the sheet's row unless a blank row comes before it, as the other typed readers do) and the first 20 are kept on InputError.problems; a refusal with several cells reads '<file>: <n> cell(s) cannot be read; first: <problem>'.
- The lead: the result file of T30 reports examples_passing 95 while the relay and the entry of T31 say 94; the counts of T34 (108), T35 (134) and T36 (165) in CONTRACT.md 11 follow the 94.

Where it differs from its task entry:
- No earlier file is edited and no stub or public name changes: Players, read_players, METRIC, Transition, lifecycle_offered and transitions are the stub's, with the same signatures and fields. The only change outside the four files is one added row in the players refusals of CONTRACT.md 2.2 (the second first_seen, see contract_changes).
- Size: readers/players.py is 74 lines and lifecycle.py 90 (the entry estimated about 90 each); the tests are 314 lines (estimate 330). 50 tests are collected: 13 rows in test_players.py and 37 in test_lifecycle.py.
- examples_passing is 94, as the entry says (this task adds none). The result file of T30 says 95 and one sentence of T30's section says 95 where another says 94; the lead's relay says 94 after T30. Not recounted here.
- The entry's new_change_pct -37.72 is not a field of Transition (the stub has none and the contract makes it an entry stat of the lifecycle family): the test computes it from the two transitions' new counts (601 against 965) as an exact fraction and asserts -37.72; the entry's stat is T32's.
- The entry says the day pair 'is the case with the window edited by the test (no header edit needed at function level)': the test builds the windows with build_windows(parse_period('2026-11-29'), parse_period('2026-11-22'), 'day_vs_week_earlier') and reads the players file of file_set('day_pair'); no header is read.
- A bound of 20 s on the read of the case file is asserted (the read takes about 0.9 s: 0.8 s for read_table and 0.07 s for read_players); it is a guard against a quadratic reader (one hand-made change, a sorted copy of the day's set at every row, exceeds it), not a measure of speed.

Contract changes:
- {"name": "readers.players.read_players: a second refusal", "was": "the contract lists three refusals for the players file: a missing or another column, a date or first_seen that is not ISO, and a player twice on one date", "now": "also refuses a player_id with two different first_seen dates: '<file>: row <n>, column first_seen: <value> is not <first>, the first_seen of <player_id> in an earlier row' (the row of the later one)", "why": "the flows read one first_seen per player; a reader that kept the last would make new, resurrected and the identities depend on the order of the rows (the reader must not guess). The case has none (checked: 65,207 players, 0 conflicts). Added as a row of the players refusals in CONTRACT.md 2.2; no stub signature changes."}

## From T32
(Lifecycle in the pipeline: players tie-out and the day pair; 42 tests; contract changes: 12)

For later tasks:
- T34: extend the D19 scope to the retention and contrast cites, and place the Retention and Installs sections consistently with Lifecycle (now after Funnel, before What coincides).
- T36: the distinguishable-from rules, cohort-quality and 'the release hit everyone' words are not read; examples after T32 are 99 of 165 and the battery is at 6 of 9 (this task adds none).
- Later editors of quality, computed_table, diagnose, cli, gates, hypotheses, tables, report and verify_claims must quote them whole from the version of this task; tests/test_report_sections.py too.
- The case's fixtures with a players file (set B and day_pair) pass the tie-out, so (all) n not checkable is 3 there; a later check that changes this must change that row.
- A day of the before, base or current window that the players file has no row for fails the players tie-out when the breakdown counts players in its period (the flows would read it as no one); a day outside the windows that the file lacks is still not compared, and the tie-out compares a period only when every day of it is in the file.
- The fit reads the whole only (the players file has no segment) and the new-players rival still needs a day pair or a lifecycle-offering basis to be read.
- On a day pair rivals are not computed, so the blocker new_players_not_read stays absent there; on other bases it comes from T28's code and the fit of this task.
- Whole suite after T32: 3747 passed (3693 before, +55 new rows, -1 row of the NOT_YET test).; after the review fixes of group G5 the whole suite is 3828 passed (+7 rows).
- tables.named_cause_row takes the name of each event from gates.events (the reader's name) and no longer splits the description line of the ledger; its behaviour is unchanged.
- The fit of new players reads lifecycle new and new_previous as well as new_change_pct: a test that puts a percent into the ledger for it must put the two counts beside it.

Where it differs from its task entry:
- tests/test_report_sections.py is modified (n not checkable 4 -> 3) and quoted whole in Step 3; it is not in the task's test_files list.
- The new fit tests live in tests/test_lifecycle_pipeline.py instead of extending the rows of tests/test_hypotheses.py (those rows still hold).
- The metric key of the lifecycle entries is lifecycle.METRIC ('Active players in the window'), not the working value 'players' of the oracle export; the five rows of lifecycle.json cite it.
- The task's rows #162-#165 are the export rows 108-111 (two D19 pass, two D19 fail) plus the D2 count row 17: five rows in all (3 pass, 2 fail), giving 99 of 165.
- The event ev6 (holiday) on a day pair reads the closed 'cause kind holiday has no product test' state, not the day-pair state, since the gates read the cause kind before the day pair (an existing order of T28); the test pins it.
- The day-pair state texts and the codes of the two blockers already existed from T28; this task only raises the blockers.
- lifecycle_basis is raised whenever a players file was read on a basis that does not offer a lifecycle, also when its tie-out failed or could not compare; the transitions are computed whenever a file is read, but the entries are written only where lifecycle_offered says so.
- The words of D19 and the churn fault apply only to a sentence that cites a lifecycle entry; retention and contrast cites are left to T34 and T36.
- identities_failed is exercised by a players file in which one player is first seen after being active (retained and new at once), not by a ledger edit.
- The tests import DAY_PAIR and HOLIDAY from tests/test_gate_states.py instead of retyping them.
- Step 2 quotes selected lines of the red run (59 failed, 596 passed) taken against a private copy of the package at the T31 state, which is the state at that point of the plan.

Contract changes:
- {"name": "Computed.lifecycle", "was": "tuple[object, ...] | None, family listed in NOT_YET", "now": "tuple[Transition, Transition] | None; 'lifecycle' leaves NOT_YET and has a writer in _WRITERS", "why": "the flows exist (T31) and the ledger now carries them; one row of the parametrized NOT_YET test goes with it"}
- {"name": "quality.run_checks(players=)", "was": "object | None", "now": "Players | None (the reader's dict[date, frozenset[str]])", "why": "the tie-out reads the sets"}
- {"name": "players_tie_out check", "was": "always not_checkable", "now": "passed / failed / not_checkable by the file; failed withholds family lifecycle with action fix_tracking; reasons: 'no players file was given', 'no breakdown was given', 'the breakdown is not a count of players', 'the breakdown has no (total) row', 'the players file holds no period of the breakdown', '<period>: the players file counts N and the breakdown M', '<period>: the players file has no row of <this day | the first absent day> and the breakdown counts N' (a period that holds a day of the before, base or current window that the file has no row for, when the breakdown counts players in it) and 'K periods differ; first: <period>: ...'", "why": "contract 6 players_tie_out; a week is the union of its days; a period outside the three windows is compared only when every day of it is in the file; a day of a window that the file lacks fails the check, since the flows read it as no one (a day that the breakdown counts as 0 players needs no row); amends 14.17(b), which says that only periods whose every day the file holds are compared"}
- {"name": "quality.NO_PLAYERS_FILE", "was": "absent", "now": "constant 'no players file was given'", "why": "the gates tell a file that was read from none"}
- {"name": "cli --players", "was": "flag text of an unused role", "now": "'CSV: player_id,date,first_seen, one row for each player and active day; read for the lifecycle of the players (new, retained, resurrected, churned) and the players tie-out'", "why": "the file is now read, so the Mapping line 'not used: players.*' is true only when it is not given"}
- {"name": "tables.lifecycle_table and the report section Lifecycle", "was": "absent", "now": "table of the flows (rows by statistic, columns current against base and base against the window before it), section Lifecycle between Funnel and What coincides; also listed in the 'New here' lists of the headers of tables.py and verify_claims.py", "why": "design 12 step 6 prints the flows through report.render_markdown"}
- {"name": "gates blockers identities_failed and lifecycle_basis", "was": "in the code table, never raised", "now": "lifecycle_basis when a players file was read (the tie-out reason is not 'no players file was given') and the basis does not offer a lifecycle; identities_failed when an entry identities reads no and is not withheld", "why": "contract 9.5"}
- {"name": "hypotheses.fit('new_players_move_with_movement')", "was": "cannot_say (new players not read)", "now": "reads lifecycle W1 all new_change_pct, new and new_previous and the headline's movement W1 all change_pct: fits when both have the same sign and the change is at least the move floor, does_not_fit when opposite, cannot_say (new constant UNDER_MOVE_FLOOR) under the floor, NEW_PLAYERS_NOT_READ when an entry is missing or when the scope is not all; the floor is decided on the two counts (|new - new_previous| >= move_floor * new_previous), not on the rounded percent; the fit's reads are the four entries, new_change_pct first", "why": "contract 4.8, the fit of the acquisition rival; a fall of 9.996% is printed -10.00 and is under the floor (the contract's 'at least move_floor' is read on the exact value, as scope_moved is)"}
- {"name": "verify_claims WORD_CLASSES['retention_lifecycle']", "was": "absent", "now": "15 forms (hazard, survival, churn faster, lifetime, left the game, players left, quit, lost for good, gone for good, abandoned, individual players, individual users, final, settled, locked), rule D19, read only in a sentence citing a lifecycle entry; plus the faults 'retention word' and 'churn without the check' (churn or churned needs the late-arriving data check among the cited checks)", "why": "contract 8.4 class retention and lifecycle, D19"}
- {"name": "tests/test_report_sections.py baseline", "was": "(all), n not checkable (number): 4", "now": "3", "why": "the case's players file now ties out, so the players tie-out passes in the fixtures built from set B"}
- {"name": "computed_table._SHARES", "was": "split.share_of_change and relation.scope_share", "now": "also lifecycle.new_change_pct: an entry with no text (a change from no new players) is withheld, printed as the word withheld in the Lifecycle table and as WITHHELD in the prompt", "why": "contract 4.8 'withheld when new_previous is 0' and 3.7 'a printed withheld entry is the word withheld'"}
- {"name": "partial_window withholds the family lifecycle", "was": "contract 3.6 lists the families movement, split, funnel, range, relation, candidates, installs, retention, contrast for partial_window (the W1 entries)", "now": "WITHHOLDS['partial_window'] also holds `lifecycle` (W1 only), written by T05 and pinned by PARTIAL_FAMILY in tests/test_quality.py; T32's template now says so", "why": "the transition of the players ends on the last day of the current window, which a failed partial_window says is incomplete; add `lifecycle` to the partial_window row of 3.6 (the contract's text is what departs from the code, not the code)"}

## From the lead (after the fix run of the review of T26 to T32, 2026-12-28)
- T34, installs: `events.relations(..., installs=...)` and `installs_lag` exist since T26 (CONTRACT.md 14 item 12 (b)); `events.py` needs no change. The call site is `diagnose._with_log`, in the line `related = relations(events, computed.windows, computed.additive, onsets)`: pass `installs={series: OnsetResult of the installs' daily cohort sizes}` there, keyed `all` and `dimension=value` as `onsets` is.
- T34, premise: `premise._other_metric` is built (T17); `diagnose._read_premise` passes `retention_metric=None` and `retention_change_pp=None` until T34 passes the retention table's metric name and its change in points. T34 passes them; T35 only tests the reading on the case (no new code in `premise.py` unless a test finds a gap).
- T34 and T35, a statement added to an action (the installs figures, the retention contrast): `verify_reasons._statements` reads every clause after the first of a free-text action and of a typed test in its whole shape; add the new statement's shape there and a row to `tests/data/rules/frames.json`.
- T33 to T38: `quality.run_checks` gives `_players_tie_out` the three windows; a day of the before, base or current window that the players file lacks fails the tie-out when the breakdown counts players in that period. Build windows with the real three windows.
- A stat that can be blank (no text) must be decided for `computed_table._SHARES`, which now holds three pairs: split `share_of_change`, relation `scope_share` and lifecycle `new_change_pct`.
- A hand-built ledger that gives an event's fit a published `scope_share` must give `scope_moved` `yes` as well, or the fit reads `cannot_say` for `same sign`; a ledger for the fit of new players must hold `new` and `new_previous` beside `new_change_pct`.
- A typed `run_check` meant to be accepted holds the segment's value in its scope (`new iOS players`) and an `expect` with the sentence's metric and segment and the relation of its check; the check must be a key of `CAUSE_TABLE[cause kind].product_checks`.
- No reason may write `precedes the onset of` or `is dated on the onset day of` (D15 `frame in a reason`); the installs clause of a later row that writes `iOS installs` is the whole `verify_binding.INSTALLS` statement.
- `T27.md` and `T28.md` quote the test and source files of their own tasks and are patched by exact string when a later fix changes a file they quote; do not re-expand `T27.tpl.md` or `T28.tpl.md` (839 and 331 lines of later-era text would enter the frozen quotes).

## From T33
(Retention reader and cohorts: cell states, intervals, range, contrast and installs; 98 tests; contract changes: 5)

For later tasks:
- T34: retention_range raises ValueError for fewer than two usable tiles; catch it and raise the cannot_be_judged blocker. Add the age key to _ranges and put the '"age" not in keys' clause back in gates._range.
- T34: the looks counts (m 7, k 3 on set B; m 10, k 5 on set C) are the next task's; computed_table and quality should import cohorts and readers.retention late (inside the function) if an import cycle shows.
- retention_cells order: all first, then the segments by segment-column order and then value, per declared age; level 0.95 for all and 1 - 0.05/m_seg for a segment, m_seg = segment values times declared ages.
- Numbers: change_pct (installs) and change_pp (contrast) are Fractions of 1 (the pct2 class prints x100, the pp class has factor 1 and takes the plain fraction); contrast low/high and the intervals are floats.
- InstallsResult.installs_onset is None for 7-day cohorts and when the table holds fewer than 42 days; rise = direction == 'rise', and for a rise the days counted are those above the base week.
- tests/case/case_numbers.py (an independent cross-check of the installs and contrast figures) is not deleted here.

Where it differs from its task entry:
- event_contrast needs both sides observable (contract 4.9), not 'observable or provisional, flagged' as the task's writer note said; the contract wins and a provisional side gives none.
- retention_cells emits the current-against-base cell (W1) only; the cell of the base against the window before it (W0) is for the next task to build from shifted windows with dataclasses.replace.
- The segment level counts m_seg structurally (segment values times declared ages), so a segment whose own comparison is withheld still counts in the share.
- segment_sum compares the sizes always and the retained counts only when none is blank, over the rows that are present.
- read_retention keeps the header parameter of the stub but does not read it (the reading depends on the file alone).
- Chat rename (CLAUDE.md) not done: this is one step of a larger workflow whose chat is not finished.

Contract changes:
- {"name": "read_retention refusals", "was": "contract 2.5 lists the refusals: a percent-only export, two non-all segment columns, a bad date, a bad count", "now": "also refuses a retained above its cohort_size ('is more than its cohort_size (N)') and a table that mixes day cohorts with 7-day cohorts ('one cohort grain only'); a blank retained, a hole, a duplicate, a changing cohort_size and an undeclared age are kept", "why": "a count above its cohort is not a retention count, and a table of mixed grains has no one window arithmetic; the checks of the next task cannot judge either"}
- {"name": "retention_range with too few tiles", "was": "fewer than 6 usable tiles gave cannot_be_judged", "now": "the rank of rank_changes (cannot_be_judged when n < 4) for two or more usable tiles; ValueError('the retention at age N needs two whole windows of 7 cohort days') for fewer than two", "why": "rank_changes already owns the n_min rule; with one tile there is no change to rank, so the caller (the next task) must catch it and raise the blocker"}
- {"name": "installs of a segment with no base installs", "was": "unstated: every segment value got a result", "now": "a segment whose base-window installs are 0 is left out of the result", "why": "a change from nothing is a division by zero, not a change"}
- {"name": "absent cells", "was": "unstated", "now": "a cell the table lacks is read as a blank one in the unit of the other rows of that age: missing when due, not yet observable otherwise", "why": "the contract's missing state covers a blank or absent cell"}
- {"name": "newcombe ends", "was": "clamped to [-1, 1]", "now": "no clamp: the ends stay in [-1, 1] by themselves; wilson still sets the ends of 0 of n and n of n to exactly 0.0 and 1.0 and clamps to [0, 1]", "why": "the clamp was dead code; the exact ends are needed because rounding leaves 1e-17 and 0.9999999999999999 for some sizes"}

## From T34
(Retention in the pipeline: families, the headline mode and the installs timing; 47 tests; contract changes: 0)

For later tasks:
- T36 must add the F5 contrast frame and the D19 definition-cited rule and then the two contrast example rows (export cells 67 and 68); the count of examples that T35 and later expect shifts by 2.
- A retention headline always carries the relations_not_computed gate (relations, the gate and product actions need an additive headline); this is expected and is asserted by the headline test.
- A retention headline on two weeks also gets history_short, five_percent_unreachable and retention_no_history from the one missing history; none is merged.
- prepare now raises InputError for a declared retention age that the file has no row of; a later task that adds a default for retention.ages must keep a default that the file holds.
- tests/test_parameters.py and tests/test_reasons_step5.py (earlier tasks) are not ruff-format clean; ruff check is clean. Left alone.
- The parent renames the chat: a subagent has no session-title tool, so run /rename with the new title '✅ [done] <original title>' (never stack the prefix if it is already there).

Where it differs from its task entry:
- tests/data/rules/retention_figures.json holds 7 rows, not 9: the two D13-contrast rows (export cells 67 and 68) were not written because the verifier has no F5 contrast frame and no D19 definition-cited rule until T36; examples passing are 99 + 7 = 106, not 108.
- The why of the two D2 rows was shortened to the verifier's message prefix ('D2 figure: -3.92 is not', 'D2 figure: 1 is not') because the rule harness compares a prefix.
- tests/test_computed_table.py: the NOT_YET import and test_a_family_that_a_later_step_writes_is_refused_by_name were deleted; the file is quoted whole in Step 3.
- Three other earlier tests were repaired and are quoted whole in Step 3: tests/test_report_sections.py (BASELINE gains the Retention and Installs headings; the all-sections test indexes What coincides; the JSON closed-set test expects the metrics [METRIC, 'D1 retention of installs']), tests/test_verify_claims.py (the counterfactual test adds the effect fact only if the case ledger lacks it) and tests/test_claims_b.py (the agreement test puts a state for size_agrees and other_metric_agrees; the row a-state-that-is-not-yes-or-no sets other_metric_agrees to 'not_computable: no retention table was read').
- The sum flag (segment_sum) is exempt from withholding by a failed check (_NEVER_HELD = ('retention', 'segment_sum')), as the check that holds it would otherwise hide its own cause.
- Segments of a retention split are in alphabetical order (T33's order: Android before iOS).
- A contrast is written only for an additive headline; a retention headline writes none.
- Addition not in the task: an age that is not yet observable is not compared (no movement, no splits) unless it is the first declared age of a retention headline, whose partial_window withholds what it moves. Found by a mutation: a DAU run with a declared age 7 printed a D7 movement from the single cohort that had reached it.
- Addition not in the task: a header that declares an age that the retention file has no row of is refused with an InputError that names the age (diagnose.prepare); without it parts_sum_to_total fails on the absent rows and withholds the movement for a reason that the user cannot find. This includes the default ages 1, 7 and 30 on a file that holds fewer.
- cells_not_observable counts ledger entries (a row in a window), so one late cohort day on the case is 3, not 1.
- The needs text of the retention question is unchanged.
- Frames rows for the installs statement, the F4 slot swap and rows 52, 54, 55, 58 and 59 are deferred to T36; the battery stays at 6 of 9 rows.
- collected_tests is 47: 40 rows of tests/test_retention_pipeline.py plus the 7 rows of retention_figures.json that tests/test_rules.py collects.

## From T35
(Contrast fits, the premise's retention reading and the gate states on file sets B and C; 57 tests; contract changes: 5)

For later tasks:
- The chat title cannot be changed from this subagent (no session-title tool): the parent renames the chat to '✅ [done] <original title>' per CLAUDE.md.
- Harness gap, still open: tests/rules_harness.py fixture() keeps the base gates for a ledger recipe, so rows with fixtures within, installs_up, installs_small (export cells 131, 169, 175) cannot run; the fix is compute_gates(ledger, header=base.header, events=..., has_brief=True) after the recipe, and it needs the events of the run on the Fixture. If it is made, add the three rows back to contrast.json.
- T36 still owes: the F5 contrast frame and the D19 definition-cited rule (export cells 67 and 68), the frames.json rows for the installs statement and the retention contrast, and verify_reasons._statements shapes if a contrast statement is written.
- tables.fit_line still hard-codes headline_kind='additive' for a sentence with no event; the segment fit of a retention or ratio headline is read from the rate term only through hypotheses.fit.
- tests/test_report_sections.py and tests/data/rules/reasons.json are re-quoted whole here: a later task that edits either must re-quote its own version (last quote wins).
- hypotheses.contrast_unread(ledger, scope) is public and gives the phrase of a missing contrast; gates._contrast_blockers uses it.
- Fit.reads of a contrast fit lists the movement and the change, low and high entries; the installs fit lists the movement, the change_pct and, when the days are written, the first day, the days and the window length. This is this task's own choice.
- Whole suite 4046 passed; ruff format --check (not enforced) would reformat tests/test_parameters.py and one more file of earlier tasks.

Where it differs from its task entry:
- contrast.json has 21 rows (6 Pass, 15 Fail) and examples_passing is 127, not 26 rows and 132: four rows cannot run in the rules harness (see cuts) and the fifth example replaces row 14 of reasons.json.
- Two files of earlier tasks are edited and re-quoted whole: tests/data/rules/reasons.json (row 14, D16-campaigns Pass, new text and cites) and tests/test_report_sections.py (one row of test_a_hypothesis_has_its_fit_line_after_the_entries_it_cites cut). Both broke because the case's fits now read the installs.
- The export cell numbers of the example rows are those of the oracle export (cells.json), not the task entry's numbering, which does not map to the export.
- The red run of Step 2 is selected with -k 'retention or contrast or reasons:14' on three files and is recorded with --tb=line (51 failed, 35 passed).
- premise.py, diagnose.py and tables.py are not edited: the premise and the range already read the first declared age, and the tests that show it (they close two changes that T34 left unrefused) are new and pass on the existing code.
- The Step 4 run of the report-section file is joined with the states file and the seeds file runs alone, so that no recorded run passes a minute.

Contract changes:
- {"name": "new_players_not_read raised by", "was": "the rival acquisition's distinguishing prediction is cannot_say (contract 9.5)", "now": "the rival acquisition's fit is cannot_say with the phrase 'new players were not read'; installs under the move floor were read and raise no blocker", "why": "the blocker clears with a retention table or a players file, which an under-floor installs change already is; on the case (installs read) it does not appear on B and C and does on A, as the contract's example expects"}
- {"name": "contrast_not_comparable fires for", "was": "a logged event has no contrast (contract 9.5)", "now": "one blocker per logged event with no contrast entry, when a retention table was read, the headline is additive and the event's scope is all or a column of the retention table (a release of country=US, a crossed scope or a retention headline raise none)", "why": "the phrase of an unread contrast for those scopes is 'the scope is not a segment column' or 'retention was not read', which the blocker does not clear; on B it fires for ev1 to ev6 and on C for ev1, ev2, ev3, ev6"}
- {"name": "segment fit of an additive headline", "was": "its rate_change_pp and its retention Newcombe interval at the headline age (contract 9.2), no wording", "now": "detail 'iOS D1 retention +1.51 pp, 97.5% interval -1.54 to +4.56 pp'; the point estimate decides as for an event, a provisional cell cannot_say 'does not exclude zero'", "why": "the contract names the entries and not the words; the case's iOS segment fits does_not_fit (its D1 retention rose while the DAU fell)"}
- {"name": "installs fit decides on the printed percent", "was": "'the change has the movement's sign and at least move_floor' (contract 9.2)", "now": "decided on installs change_pct as printed (-10.00 fits, -9.99 is under the floor), the lifecycle fallback for the whole is decided on its counts as before", "why": "the rise recipes of the harness put a change_pct with no counts; a printed -10.00 of a 9.996% fall counts as at the floor (unverified against real data)"}
- {"name": "final text of a fitting rival", "was": "the gate line (line 7) and the final text give two wordings of the installs", "now": "Fit.detail holds the full wording ('below the base week on 7 of 7 days, first on 2026-11-23'); hypotheses.fit_reading, which tables._final_reading uses, shortens it to 'first below the base week on 2026-11-23'; no field is added to Fit", "why": "a new field changed the keys of the report's JSON (test_the_json_has_the_keys_of_the_contract_in_order); tables.py stays unedited"}

## From T36
(Retention words and binding, the retention replay and the last cleanup; 92 tests; contract changes: 4)

For later tasks:
- the whole suite is 4136 passed and gate.sh prints PASS (pytest, ruff, check_imports 15 imports 0 problems, check_headers 0 problems, 0 copy markers)
- verify_binding.py, verify_claims.py, draft.py, rules_harness.py, recipes.py, contrast.json and five earlier tests are re-quoted whole in T36 (last quote wins): a later task that edits them re-quotes its own version
- the case ledger holds the installs days, so the default installs clause of an F4 sentence is the statement; a test that wants 'daily' or 'none' uses the fixtures weekcohorts or noretention
- the closed schema offers no product action while the gate of an event is closed (file set C): a replay for C cannot hold an action
- ruff format --check src tests reports two files of earlier tasks as unformatted (tests/test_parameters.py, tests/test_reasons_step5.py); ruff check is clean and nothing here reformats them
- the plan's count of 165 example sentences against the 164 distinct records of the export: checked against the data files: every one of the 164 has a row of the same text and verdict, and cell 176 is one of the 164 (row 14 of reasons.json), so cell 176 is NOT the difference; the contract's own 165 includes one example that its tables do not print as a cell (not identified). A README states 164 and what it counts.
- committed design docs may still mention tests/case/case_numbers.py; no file under src or tests names it any more
- tests/case/case_numbers.py was deleted here in the sandbox before the section was expanded, so the plan's 'rm -f' step runs as a no-op in the sandbox and deletes the file on a clean replay

Where it differs from its task entry:
- examples: 164 of the contract's example sentences are rows (127 before this task, 37 added); cell 176 (the D16 campaigns Pass) is one of the 164, as row 14 of reasons.json (T35); the contract's count of 165 is not reproduced; all 164 non-repeat records of the export have a row with the same text and verdict
- the completeness guard asserts the counts of the whole data files (209 rows, 74 Pass, 135 Fail, 9 battery tags, 487 forms + 9 marker variants) and not 165 rows (69 Pass, 96 Fail), because the files also hold the rows of T35, hand-made rows and the three battery rows
- the replay on file set C holds no action sentence and no refused sentence: the closed schema offers no product action while the gate is closed, so a draft that holds one fails at parsing ('action must be one of provide_data, investigate, none'); the test asserts the gate closed at condition 6, ev5 not offered, the contrast sentence and the investigation kept, the gate line and the absence of the free-text notice instead of a D16 drop
- verify_gates.py is unchanged: the 'K of M looks exceeded' relaxation lives in verify_claims.py (_faults); it is in the entry's modifies_existing list but not edited
- files edited beyond the entry's modifies_existing list: tests/recipes.py (docstring on the gate entries), tests/test_log_pipeline.py (docstring that named the deleted script), and the repaired tests of earlier tasks tests/test_event_frames.py, tests/test_verify_claims.py, tests/test_harness.py, tests/test_table_72.py and tests/test_verify_binding.py, each re-quoted whole
- rows whose why or cites differ from the export: cell 49 why 'D6 quantifier (both)', cell 106 why 'D14 verdict word (rules out)', cell 51 re-typed with the range cites of the total (the contract's US range entry does not exist), cells 175 and 181 whys follow the code ('D16 condition 7', 'D16 condition 4'); the oracle differences 11, 13 and 22 are written from the contract text (rows D10 dimension, D19w with binomial noise only and the interval entries and never beside a contrast, the reversal form citing every rate term)
- the data files hold rows that no example of the contract states (about 18 of the 46 rows of retention_words.json: one per refusal of D10, D19, the installs clause and the looks phrase, plus the battery rows); their first words of refusal are chosen here
- tests/test_retention_replay.py: the helper 'diagnose' returns the status and the notes without reading the report when the run is refused, so a failing run fails on the status assertion and not on a missing file
- tests/test_retention_words.py patches recipes.LEDGER with monkeypatch.setitem for one test (a fixture that holds the days of the whole and of Android but not of iOS); the fixture cache keeps the name afterwards
- Step 2's red output was re-recorded against the sources as they stand before this task, rebuilt from the last whole-file quotes of the sections T00 to T35, with the final test files and data files; the first recording was replaced
- the D10 rule words 'behaviour' and 'within <segment>' and the D19 words 'install' and 'cohort' are not implemented (no check, no test)

Contract changes:
- {"name": "installs clause of the filter (D13, F4)", "was": "checked for shape only: any of the three clauses passed", "now": "read against the ledger: the statement where entries of first_day_below_base or first_day_above_base exist for the series of the frame, 'the daily installs of the scope were not read' where only other installs entries exist, 'the installs of the scope were not read' where it has none", "why": "the contract says the clause states what the ledger holds; the rows 'D13 installs clause' need it, and the case ledger holds the days so the default F4 clause of test_event_frames is now the statement"}
- {"name": "'K of M looks exceeded' (D8 versus D19)", "was": "refused unless an entry of the range family of the declared series is cited (verify_claims _faults)", "now": "allowed when looks k and looks m are cited and no range entry is; with looks m alone it is still refused", "why": "the D19 Pass sentence '3 of 7 looks exceeded' cites looks.k and looks.m and no range entry; the change is in verify_claims.py (kind 'looks' skipped when counted), verify_gates.py stays unchanged"}
- {"name": "definition entry of a retention sentence (D19)", "was": "every sentence that declares an age (earlier rule of the draft)", "now": "only a sentence whose metric has a retention 'definition' entry in the ledger (metrics the ledger defines)", "why": "the rule broke 7 cases of test_verify_binding and 16 of test_table_72 whose metrics are not retention metrics; narrowed to the retention metrics of the ledger"}
- {"name": "rules harness: ledger recipes", "was": "kept the gates and the gate entries of the base fixture", "now": "computes the gates again from the ledger of the recipe and writes their gate entries again (compute_gates, gate_facts; Fixture holds the events of the run)", "why": "cells 131, 169, 175 and 181 of the contract's examples could not run; T35's cuts of them are reversed in contrast.json (6 rows added)"}

## From T37
(README, the root README row and three shell checks; 0 tests; contract changes: 0)

For later tasks:
- The README states 4,136 tests, 209 rows (74 Pass and 135 Fail), 9 battery rows, 487 forms with 9 marker variants, 164 example sentences, 17 word classes, 21 header keys, exit codes 0 to 5, at most 30 events, a 20 MB cap and at most 6 propose() calls: if a later task changes any of them (for example by adding a test), the README's text must be changed with it; nothing reads those numbers.
- check 1 reads the two lines of the README that begin 'analyst_iv: ' and 'analyst_iv.proposers: ' (a module, a colon, the names); no other line of the README may begin with a module of analyst_iv and a colon. check 2 reads the section under '## Named and never computed' up to the next '## ' heading. check 3 reads ../README.md for the table row, the link in the 'Start with the lab' sentence and the first bullet clause.
- tests/test_independence.py scans the README for the lab's package name; the README holds neither analytics_lab nor analytics-lab (the full suite passes with it).
- The next task (T38) is the manual live run: nothing in the README or the tests has run against a model, and the README's Status paragraph and 'What is not verified' must change only if that run is made and reported.
- The sandbox root README.md is changed (3 places); the patch applies to the baseline copy with git apply --check. Any later task that edits the root README must patch the version this task leaves.
- The README demo (mktemp -d, make_files.py, analyst-iv-diagnose diagnose --no-model) was run once as written and exits 0; it writes into a temporary folder of the reader's own.

Where it differs from its task entry:
- Step 1 holds the table and one paragraph only; the three commands are typed once, in Step 2 (as expect-fail) and once in Step 4 (as RUN), because the replay runs every bash block.
- The README counts 164 example sentences, not the contract's 165 (the one that its tables do not print as a cell was not identified); the README and the section Limits say so.
- The three checks are not committed and the task has no test file; the commit adds the two README files only.
- The fifteen deletions of a method bullet are one entry of mutations.json (15 runs, all refused by check 2), so the list has 24 entries for 38 runs.
- The root README's first bullet gets a clause that says the project builds on analyst-iv/ only and is installed from its folder first; the nine names are said to be listed in the project's README.

## Fix run for the review of T33..T37 (groups G1..G7, 2026-12-29; for any later task or the assembler)
- verify_binding.py gained `_statement`, `_installs`, `_event_of` and a PERCENT group in INSTALLS; a sentence that declares an age must write it as D<n> (exactly that age); a sentence that cites a contrast entry is a retention sentence (must cite the definition). A later task that re-quotes verify_binding.py, verify_claims.py, recipes.py, test_verify_claims.py, test_retention_words.py, test_completeness.py or retention_words.json takes the current sandbox version (T36 is the last quote of all of them).
- Anything that writes a sentence that declares an age (draft prompts, replays, examples) must write D<n>; the contract's D10 Pass 2 example now ends ' at D1.' (CONTRACT.md 14 item 24 (e)).
- cohorts.older_cells(table, header, windows) is the one place that builds the W0 cells; `segment_sum` and `cohort_size_base` can be None for an older cell; code that reads `cell.segment_sum is False` must keep that exact test.
- readers/retention.py refuses more than 60 distinct segment values together (`_MAX_SEGMENT_VALUES`); README Limits (T37) says so in prose: if the constant changes, change the README bullet and the T33 template sentence together. diagnose._too_large reads the retention family through `family_of`: keep it named 'retention' and keep `FILE` of computed_table as the file name of the computed entries.
- hypotheses._pp rounds half up and writes a zero unsigned; computed_table has a private `_written(klass, value)` shared by number_fact and _excludes_zero.
- tests/recipes.py gained the data variant `lag1` (retention.lag_days 1, every cell provisional).
- If tests/test_decompose.py or tests/test_rank.py changes again, patch the last quotes: T06.md for test_decompose.py, T27.md (and T27.tpl.md) for test_rank.py. T27 is frozen (never re-expand).
- Recorded RUN outputs that the fixes made stale and that the replay re-records: T34 Step 4 (5-file pytest run, now 496 by hand), T35 Step 4 first RUN (101 by hand), T27 Step 4 RUN (test_rank +2), the T34 rules run (137). T33, T36, T37 were re-expanded by embed (outputs real at the final sandbox state).
- The README of T37 and the T36 entry of final.json (`demo`, `tests`) still carry the older numbers (4,136 tests, 209 rows, 74 Pass, 135 Fail); measured now: 4,210 tests, 216 rows (77 Pass, 139 Fail), retention_words.json 53 rows (22/31). Set them once after the last fix (R4).
