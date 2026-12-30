### Mutation evidence

While each task was built, small changes were made by hand to its finished code (a comparison flipped, a clause dropped, a constant moved), the task's tests were run against each change on a copy of the tree, and the change was undone. This is a [mutation check](#glossary-and-labels). A change that makes a test fail is *refused* (the glossary says *caught*). A change that passes every test is *not refused*: either no input can tell it from the original (an equivalent change), or a behaviour has no test. The changes were chosen by hand for each task and are not exhaustive; the table says what was tried, not that nothing else could slip through. The counts are the ones that Step 5 of each task states, read from the same records.

Over 38 tasks, 3,874 changes were tried: 3,783 refused and 91 not refused. Of the 91, 16 are called equivalent by their own note; the other not-refused changes are listed below with the reason that the task's own note gives. 21 tasks have at least one change that no test refuses.

| Task | Title | Changes tried | Refused | Not refused | Tried on |
| --- | --- | --- | --- | --- | --- |
| [T00](#task-t00--scaffold-package-ci-job-independence-guard) | Scaffold: package, CI job, independence guard | 57 | 57 | 0 | earlier base, some repeated here |
| [T01](#task-t01--case-files-moved-into-tests-with-an-md5-guard) | Case files moved into tests with an md5 guard | 56 | 55 | 1 | earlier base |
| [T02](#task-t02--the-door-ledger-readers-and-inputs) | The door: ledger, readers and inputs | 260 | 229 | 31 | earlier base |
| [T03](#task-t03--parameters-and-the-location-grammar) | Parameters and the location grammar | 75 | 73 | 2 | earlier base |
| [T04](#task-t04--periods-and-the-run-header) | Periods and the run header | 193 | 192 | 1 | earlier base |
| [T05](#task-t05--breakdown-reader-and-the-four-live-data-checks) | Breakdown reader and the four live data checks | 174 | 170 | 4 | earlier base |
| [T06](#task-t06--additive-contribution-shares-and-the-crossed-cells) | Additive contribution, shares and the crossed cells | 90 | 90 | 0 | earlier base |
| [T07](#task-t07--the-case-ledger-and-the-data-gate) | The case ledger and the data gate | 221 | 213 | 8 | earlier base |
| [T08](#task-t08--tables-printed-by-code) | Tables printed by code | 89 | 89 | 0 | earlier base |
| [T09](#task-t09--report-markdown-and-json-writer-with-the-fence-and-the-repair-loop-it-reads) | Report: Markdown and JSON writer, with the fence and the repair loop it reads | 170 | 155 | 15 | earlier base, some repeated here |
| [T10](#task-t10--the-pipeline-without-the-model-and-the-first-command) | The pipeline without the model and the first command | 115 | 112 | 3 | earlier base, some repeated here |
| [T11](#task-t11--ratio-effects-reversal-and-the-funnel-by-exact-shapley) | Ratio effects, reversal and the funnel by exact Shapley | 99 | 98 | 1 | earlier base |
| [T12](#task-t12--ratio-and-funnel-through-the-pipeline) | Ratio and funnel through the pipeline | 95 | 94 | 1 | earlier base |
| [T13](#task-t13--the-onset-rule) | The onset rule | 54 | 54 | 0 | earlier base |
| [T14](#task-t14--rank-the-usual-range-looks-and-the-range-table) | Rank, the usual range, looks and the range table | 128 | 126 | 2 | earlier base |
| [T15](#task-t15--typed-hypotheses-allowed-actions-and-range-views) | Typed hypotheses, allowed actions and range views | 92 | 91 | 1 | earlier base |
| [T16](#task-t16--the-typed-sentence-closed-sets-and-the-draft-schema) | The typed sentence, closed sets and the draft schema | 160 | 159 | 1 | earlier base, some repeated here |
| [T17](#task-t17--the-premise-task-quote-check-schema-and-entries) | The premise task: quote check, schema and entries | 117 | 117 | 0 | earlier base, some repeated here |
| [T18](#task-t18--check-1-evidence-and-the-rule-row-harness) | Check 1 (evidence) and the rule-row harness | 67 | 65 | 2 | its own build |
| [T19](#task-t19--check-2-figures-and-quotations-d2-to-d4) | Check 2: figures and quotations (D2 to D4) | 120 | 120 | 0 | its own build |
| [T20](#task-t20--check-4-part-a-the-claims-engine-and-the-first-eleven-word-lists) | Check 4, part A: the claims engine and the first eleven word lists | 124 | 124 | 0 | its own build |
| [T21](#task-t21--check-4-part-b-verdict-fit-share-agree-words-and-the-lemma-tables) | Check 4, part B: verdict, fit, share, agree words and the lemma tables | 72 | 72 | 0 | its own build |
| [T22](#task-t22--check-3-binding-kinds-and-the-table-of-72) | Check 3: binding, kinds and the table of 7.2 | 76 | 76 | 0 | its own build |
| [T23](#task-t23--checks-5-and-6-gates-premise-agreement-reasons-and-actions) | Checks 5 and 6: gates, premise agreement, reasons and actions | 86 | 86 | 0 | its own build |
| [T24](#task-t24--report-model-sections) | Report model sections | 77 | 77 | 0 | its own build |
| [T25](#task-t25--the-six-checks-composed-the-model-steps-and-the-offline-end-to-end-cut-line) | The six checks composed, the model steps and the offline end to end (cut line) | 50 | 50 | 0 | its own build |
| [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage) | Change-log reader, relations, candidates, chance count and coverage | 69 | 69 | 0 | its own build |
| [T27](#task-t27--the-log-in-the-pipeline-events-relations-coverage-and-the-log-blockers) | The log in the pipeline: events, relations, coverage and the log blockers | 63 | 59 | 4 | its own build |
| [T28](#task-t28--the-rival-the-gate-and-the-six-event-gate-states) | The rival, the gate and the six event gate states | 65 | 64 | 1 | its own build |
| [T29](#task-t29--reasons-free-text-actions-and-the-order-rule) | Reasons, free-text actions and the order rule | 78 | 75 | 3 | its own build |
| [T30](#task-t30--event-frames-d13-slots-singling-out-and-the-absence-form) | Event frames (D13): slots, singling-out and the absence form | 117 | 117 | 0 | its own build |
| [T31](#task-t31--players-reader-and-lifecycle-flows) | Players reader and lifecycle flows | 54 | 53 | 1 | its own build |
| [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair) | Lifecycle in the pipeline: players tie-out and the day pair | 69 | 69 | 0 | its own build |
| [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) | Retention reader and cohorts: cell states, intervals, range, contrast and installs | 109 | 109 | 0 | its own build |
| [T34](#task-t34--retention-in-the-pipeline-families-the-headline-mode-and-the-installs-timing) | Retention in the pipeline: families, the headline mode and the installs timing | 86 | 81 | 5 | its own build |
| [T35](#task-t35--contrast-fits-the-premises-retention-reading-and-the-gate-states-on-file-sets-b-and-c) | Contrast fits, the premise's retention reading and the gate states on file sets B and C | 43 | 43 | 0 | its own build |
| [T36](#task-t36--retention-words-and-binding-the-retention-replay-and-the-last-cleanup) | Retention words and binding, the retention replay and the last cleanup | 180 | 179 | 1 | its own build |
| [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks) | README, the root README row and three shell checks | 24 | 21 | 3 | its own build |
|  | **All tasks** | **3,874** | **3,783** | **91** |  |

The changes of [T00](#task-t00--scaffold-package-ci-job-independence-guard) to [T17](#task-t17--the-premise-task-quote-check-schema-and-entries) were tried on a larger base that the plan was first written against, before it was moved onto slice 1 as it stands on main. On the final tree only some of them were tried a second time (the tasks [T00](#task-t00--scaffold-package-ci-job-independence-guard), [T09](#task-t09--report-markdown-and-json-writer-with-the-fence-and-the-repair-loop-it-reads), [T10](#task-t10--the-pipeline-without-the-model-and-the-first-command), [T16](#task-t16--the-typed-sentence-closed-sets-and-the-draft-schema), [T17](#task-t17--the-premise-task-quote-check-schema-and-entries)); the counts of the others are those of the earlier base, and nothing in this document says that the same changes would be refused by the tests of the final tree. A mutation run over the final tree, made by a tool and not by hand, would replace them; it is listed under what is not verified.

The others, 20 tasks, were tried when their own task was built, on the tree as that task left it ("its own build" in the table), and later tasks changed that tree. 5 of them created a source file that a later task changes ([T19](#task-t19--check-2-figures-and-quotations-d2-to-d4), [T20](#task-t20--check-4-part-a-the-claims-engine-and-the-first-eleven-word-lists), [T22](#task-t22--check-3-binding-kinds-and-the-table-of-72), [T23](#task-t23--checks-5-and-6-gates-premise-agreement-reasons-and-actions), [T25](#task-t25--the-six-checks-composed-the-model-steps-and-the-offline-end-to-end-cut-line)): for those the plan does not show that the refused changes are still refused after the later change.

#### Changes that no test refuses

Each entry is the change, then the note of the task on why no test refuses it.

**T01** (1 of 56):

- `case_numbers.py: the lag window L 14 -> 15 days`: no test of this task runs case_numbers.py, a reference script that the task which deletes it runs against the real modules, so a changed constant is first seen there; its report on the case was compared once, byte for byte, with the original's.

**T02** (31 of 260):

- `errors: InputError is an Exception and not a ValueError`: a gap, a small one: every test catches the error as InputError, so its base class is not observed.
- ``errors: `problems` is a positional parameter, not keyword-only``: equivalent for the tests: the one caller passes `problems` by keyword, so the mark guards a call that is not made.
- `errors: the problems are kept as a list, not a tuple`: a gap: the tests read the length and two items of `problems`, not its type.
- `errors: an error given no problems lists one`: a gap: no test reads `problems` of an error that was raised without any.
- `vocab: the trust levels are in another order`: a gap: the order (lowest to highest trust) is read by no module of this task.
- `vocab: percentile and basis_points are units of an entry`: a gap: no row of this task gives a fact one of the two units that a sentence may use and an entry may not.
- `vocab: the type of a trust level drops computed (no effect at run time)`: equivalent: a type alias has no effect at run time, and no type checker is in the gate.
- `ledger: a fact is not frozen`: a gap: no test assigns to a fact.
- `ledger: a fact is not keyword-only`: a gap: every test and every reader builds a fact by keyword.
- `ledger: the entries of a ledger are kept as a list`: a gap: the tests compare the entries of two ledgers with `==` and read them by position, not their type.
- `Word reader: the text part is read up to the cap plus 10 million bytes`: equivalent under the test, which lowers `MAX_PART` to 100 bytes: the change reads more than the cap, still sees that the part is past it and refuses it; only a part of about 20 MB tells it from the code, and the tests avoid one on purpose.
- `Word reader: the text part is read whole, with no cap`: equivalent under the test: what the cap saves is memory, which no test observes, and the length check refuses the whole part all the same.
- `Word reader: a text part of exactly the cap is refused`: a gap: the boundary has no row; the part of the test is 300 bytes against a cap of 100, never exactly 100.
- `Word reader: the cap is 2,000,000 bytes`: a gap: the test lowers `MAX_PART` to 100, so the value of the module (20,000,000) is read by no test.
- `Word reader: an unsupported compression is not refused (NotImplementedError let through)`: a gap: no test sends a zip whose compression method the standard reader does not support.
- `Word reader: an encrypted file is not refused (RuntimeError let through)`: a gap: no test sends an encrypted zip.
- `Word reader: a tracked move from is not looked for`: a gap: no row holds a tracked move; the rows hold an insertion and a deletion.
- `Word reader: a tracked move to is not looked for`: a gap: no row holds a tracked move; the rows hold an insertion and a deletion.
- `Word reader: the refusal of tracked changes leaves out the fix`: a gap: the rows match the start of the message, not the words that say what to do.
- `Word reader: the refusal of hidden text leaves out the fix`: a gap: the rows match the start of the message, not the words that say what to do.
- `Word reader: the text of a paragraph is not cleaned`: a gap: no Word file of the tests holds a control, invisible or no-break character.
- `Word reader: the runs of a paragraph are joined with a space`: a gap: every paragraph of the tests is one run, and Word splits a paragraph into runs at each change of format, so this is the gap most likely to matter.
- `Word reader: the paragraphs of a cell are joined without a line break`: a gap: no cell of the tests holds two paragraphs.
- `Word reader: a document with no body is read as a body`: a gap: no test sends a file with no body; the change turns the refusal `has no text` into a TypeError.
- `Word reader: a fact has a label`: a gap: the rows of the Word reader read the file, the trust and the value of a fact, not its label.
- `table reader: the tab is no delimiter`: a gap: the tab entry has no row of its own, and the semicolon row shows the check but not this entry; the scan that held `_DELIMITERS` to slice 1's is gone.
- `table reader: the pipe is no delimiter`: a gap: the pipe entry has no row of its own, and the semicolon row shows the check but not this entry; the scan that held `_DELIMITERS` to slice 1's is gone.
- `table reader: a delimiter in a header of several columns is refused`: a gap: no header of the tests has a first column whose name holds a semicolon, a tab or a pipe, so the condition that only a one-column header is judged is read by no row.
- `door: a less-than sign is allowed in a name`: a gap: no row has a name with a less-than sign; the quote row shows the set, not each of its members; the scan that held `_FORGEABLE` to slice 1's is gone.
- `door: a greater-than sign is allowed in a name`: a gap: no row has a name with a greater-than sign; the quote row shows the set, not each of its members; the scan that held `_FORGEABLE` to slice 1's is gone.
- `door: a backslash is allowed in a name`: a gap: no row has a file name with a backslash (a folder named with one is read); the quote row shows the set, not each of its members; the scan that held `_FORGEABLE` to slice 1's is gone.

**T03** (2 of 75):

- ``locations.py: parse compares the order of the keys with `<=` in place of `<`.``: an equivalent change: a repeated key is refused before the order of the keys is compared, so the two comparisons refuse exactly the same texts.
- ``parameters.py: the note of the `n_min` row is emptied.``: prose that no test of this task reads: a note guards no computation, and the block that prints it belongs to a later task.

**T04** (1 of 193):

- `header: a number may be empty`: an equivalent change: an empty text still reaches int(), which refuses it, so the same refusal is given in the same words.

**T05** (4 of 174):

- `columns: a ratio or a funnel table is told apart the other way round`: a line that only the task that reads ratio and funnel tables reaches: that task replaces it, and no test of this task sends such a table
- `columns: a ratio or a funnel table is refused in other words`: a line that only the task that reads ratio and funnel tables reaches: that task replaces it, and no test of this task sends such a table
- `columns: a ratio or a funnel table is read as an additive one`: a line that only the task that reads ratio and funnel tables reaches: that task replaces it, and no test of this task sends such a table
- `parts_sum_to_total: the first of two total rows counts, not the last`: not observable: a repeated total row fails rows_complete, which withholds the same families and allows the same action, so which of the two rows the sum is compared with is left open

**T07** (8 of 221):

- `label: the dimension comes before the name`: equivalent: no family has both a dimension and a name or a step, so the two parts are never in one label
- `facts: the writers run in the order of the table, not of the families`: equivalent for now: the five writers are listed in the order of the families; a writer added out of order is refused by the order assertion once its family has entries
- `facts: the funnel is no longer refused`: not refused by design: the tests take the fields to refuse from the table itself, so a deleted row drops its own test; the table is checked against the grammar, not against the dataclass
- `gates: the range of the headline is read from its entries`: a placeholder: no entry of the range family exists yet, so nothing reads it
- `gates: the events given are the events of the gates`: no event is read yet: an empty tuple of events is given and an empty tuple comes back
- `table: the input that clears check_not_checkable is another`: not printed: the blocker of an unread check names the input of the check's own entry
- `table: the text of history_short is worded differently`: prose of a code that no step produces yet; the step that produces it tests its text
- `table: the text of retention_no_history is worded differently`: prose of a code that no step produces yet; the step that produces it tests its text

**T09** (15 of 170):

- `write_outputs: the two files are renamed through Path.replace, not os.replace`: an equivalent change: Path.replace calls os.replace, so the test that makes os.replace fail sees no difference between the two spellings
- `fence: the last surrogate, U+DFFF, is not replaced`: a gap: no row holds U+DFFF; the rows use U+D800 and U+D83D, so the lower end of the range is pinned and the upper end is not, here or in any later task
- `fence: the name keeps its non-ASCII characters (and a lone surrogate) as they are`: a gap: no row has a name that is not ASCII, so the escape of `json.dumps(name)`, which also keeps a lone surrogate in a file name out of the prompt, is pinned by no test, here or in any later task
- `feedback_block: the instruction to return the whole corrected answer is cut to one sentence`: prose, not behaviour: the words of the instruction to the model are pinned by no test, here or in any later task; whether a model returns the whole corrected answer is what a live call shows
- `DATA_HANDLING: the rule that the end marker must carry the digest of the opening one is left out`: prose, not behaviour: the tests of the draft and of the premise (later tasks) assert that the paragraph is in the system prompt and not what it says; whether a model follows it is what a live call shows
- `_feedback_lines: a list of exactly 40 lines is cut as well`: a gap: the row has 41 problems, so a list of exactly 40 is a boundary that no test holds, here or in any later task
- `run_with_repairs: an attempt records only the problems the model can fix`: a gap: no row reads `Attempt.problems` of a loop that has a problem the model cannot fix; the rows read the result and the lines sent, here or in any later task
- `run_with_repairs: attempts are numbered from 0`: a gap in this task: no row reads `Attempt.number` of a loop's attempt; `test_premise.py` (a later task) refuses it
- `run_with_repairs: on_attempt is never called`: a gap in this task: no row passes `on_attempt`, so the line that calls it is not run; `test_premise.py` (a later task) refuses it
- `run_with_repairs: a failure of the first call is reported as a failed repair round`: a gap: no row makes the first call fail, so the line that raises that failure as it is is not run, here or in any later task
- `run_with_repairs: the failure of the proposer is not chained to the error that is raised`: equivalent for every test: the message is the same, and only the `__cause__` of the error differs, which no test reads
- `Attempt: not frozen`: a gap: nothing assigns to an attempt and no row tries, here or in any later task
- `_with_feedback: only the first problem line is put in the block`: a gap: the one row that reads the block holds one problem line, and the rows that send many lines read `feedback_sent`, not the block, here or in any later task
- `blanks: the soft hyphen is not in the table`: equivalent for the tests: the table is the input of the hostile rows, and a smaller table only makes them weaker, which no test of a test input can see
- `blanks: the tags range is not in the table`: equivalent for the tests: the table is the input of the hostile rows, and a smaller table only makes them weaker, which no test of a test input can see

**T10** (3 of 115):

- `diagnose.prepare: the gate entries are not appended to the ledger`: no event is logged yet, so gate_facts returns no entry; the first task with a change log (T27) is the first to see this line
- `diagnose.prepare: any breakdown with no aggregation in the header is asked about, not only an additive one`: only a ratio or a funnel breakdown can tell the two apart, and none can be run before the tasks that write their entries
- `diagnose.prepare: the ratio, effect, funnel and daily results of the analysis are not handed to Computed`: an additive headline leaves the first three empty and no entry of this task is made from the daily series; the tasks that write those families are the first to see this

**T11** (1 of 99):

- `decompose.py: Shapley: the factors that moved keep the base value`: equivalent to the code: the weight of a set of the other factors is the weight of its complement, so giving the factors that moved the base value and the others the current value sums to the same figure over all the sets

**T12** (1 of 95):

- `report: the Funnel section comes before Where`: none can: a funnel table is summed to its total, so no run has both a split and a funnel, and a section is written only when it has something in it; the order of the two is not seen in any report

**T14** (2 of 128):

- `computed_table.py: total_ranges leaves a rate's range out, in silence, when the run holds no denominators`: no run reaches it: `prepare` fills the denominators from the same analysis as the daily rates, so a rate's series always has them; only a `Computed` built by hand with the rates of a rate and no denominators shows the difference (the code raises a `KeyError` there) and no test builds one
- `decompose.py: the denominators keep a day whose denominator is 0, which has no rate`: an equivalent change as far as any output goes: `series_range` reads the denominators of the days of `daily` only, and a day over 0 is not in `daily`, so the entry that is kept is never read

**T15** (1 of 92):

- `the statement recomputes the actions instead of reading the stored ones`: equal for every gates that compute_gates returns, which stores allowed_actions(gates): the printed line and the stored actions are the same text, so no test can tell them apart without a Gates built by hand with other actions

**T16** (1 of 160):

- `` `_one_of` returns `value in options`, without the test that the value is a string ``: equivalent: every list that `_one_of` reads holds strings only, so a value that is no string is outside it with or without the `isinstance` test

**T18** (2 of 67):

- `a ledger recipe starts from the case, whatever its base`: none: ratio is the only recipe with another base, and it cannot be applied until the relation entries exist (its remove matches nothing and raises before the base matters)
- `the five quotes of the case get no paragraph number (paragraph_of is empty)`: none: nothing reads paragraph_of before the premise sentences of a later task do

**T27** (4 of 63):

- `the ranges of the scope series come before the total's`: none: no range is given with the run before the log's, so the order of the two groups changes no entry
- `relations are read for a ratio headline`: none: no test joins a daily ratio series with a log, so no run reaches the clause with a rate headline that is beyond all earlier changes (a test of T36 does)
- `a scope share of 0 is written as an entry with no text`: none: a share of 0 is under its floor and is written without a text in any case, so the entry is the same
- `the relations are written before the events`: none: the writers run in the order of the family list, so the order of their table changes nothing

**T28** (1 of 65):

- `the blocker counts any rival, not acquisition alone`: none: the change gives the same entries in every run this slice can make, since acquisition is the first rival of every event that has rivals and it always cannot say while the new players are not read

**T29** (3 of 78):

- `the prompt leaves out the order of an investigation`: none: the test that repeated the sentences of the prompt was cut (F2): the prompt is English that no check reads, and the test failed with every rewording (the whole suite passes with this sentence and three others out of the prompt)
- `the prompt does not say what the scope of a typed test is`: none: the test that repeated the sentences of the prompt was cut (F2): the prompt is English that no check reads, and the test failed with every rewording (the whole suite passes with this sentence and three others out of the prompt)
- `the prompt does not say which relation an expect holds`: none: the test that repeated the sentences of the prompt was cut (F2): the prompt is English that no check reads, and the test failed with every rewording (the whole suite passes with this sentence and three others out of the prompt)

**T31** (1 of 54):

- `In lifecycle._flows, the identities field no longer asserts that the size of the earlier set equals retained plus churned.`: an equivalent change: retained (earlier and later) and churned (earlier and not later) split the earlier set whatever the data, so no players file can fail that identity; the line stays because the contract asserts both identities.

**T34** (5 of 86):

- `the retention split of 7-day cohorts counts cohorts that are none of the three windows`: left unrefused: no test of the run reads a table of 7-day cohorts, so a cohort that is none of the three windows never meets the filter
- `the premise reads the change of the last declared age and not the first`: left unrefused: no test declares two ages and reads the brief against the second
- `the retention split takes a blank cell as a row`: no run can tell it apart: the state filter that follows leaves out the same blank cells
- `the headline's range is read from the range of any age`: left unrefused: no test declares two ages for a retention headline and reads its range
- `an interval with one withheld end is printed with its figure`: no run can tell it apart: the two ends of an interval are always withheld together

**T36** (1 of 180):

- `prompt: the reversal form is not taught as written`: none: the test that repeated the sentences of the prompt was cut (F2): the prompt is English that no check reads, and the test failed with every rewording

**T37** (3 of 24):

- ``README.md: write `Holm and Benjamini-Hochberg` in lower case``: not caught on purpose: check 2 compares without regard to case, so a method written in lower case still counts as named
- `` README.md: change the status from `The live run has not happened` to `The live run has happened` ``: not caught: no check reads the status prose; a test that matched it would only repeat the README
- `README.md: change the count of tests in the status line (4,136 to 400)`: not caught: no check reads the number of tests; a test that matched it would only repeat the README
