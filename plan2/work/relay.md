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
