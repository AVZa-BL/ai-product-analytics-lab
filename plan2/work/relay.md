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
