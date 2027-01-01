### Mutation evidence

While each task was built, small changes were made by hand to its finished code (a comparison flipped, a clause dropped, a constant moved), the task's tests were run against each change on a copy of the tree, and the change was undone. This is a [mutation check](#glossary-and-labels). A change that makes a test fail is *refused* (the glossary says *caught*). A change that passes every test is *not refused*: either no input can tell it from the original (an equivalent change), or a behaviour has no test. The changes were chosen by hand for each task and are not exhaustive; the table says what was tried, not that nothing else could slip through. The counts are the ones that Step 5 of each task states, read from the same records. [Q37](#q37-are-the-closing-lists-of-the-limits-of-each-task-and-of-the-mutation-evidence-kept) asks whether the per-task lists of this part are kept.

Over 38 tasks, 3,921 changes were tried: 3,831 refused and 90 not refused. Of the 90, 16 are called equivalent by their own note; the other not-refused changes are listed below with the reason that the task's own note gives. 21 tasks have at least one change that no test refuses.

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
| [T18](#task-t18--check-1-evidence-and-the-rule-row-harness) | Check 1 (evidence) and the rule-row harness | 69 | 67 | 2 | its own build |
| [T19](#task-t19--check-2-figures-and-quotations-d2-to-d4) | Check 2: figures and quotations (D2 to D4) | 155 | 155 | 0 | its own build |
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
| [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) | Retention reader and cohorts: cell states, intervals, range, contrast and installs | 113 | 113 | 0 | its own build |
| [T34](#task-t34--retention-in-the-pipeline-families-the-headline-mode-and-the-installs-timing) | Retention in the pipeline: families, the headline mode and the installs timing | 86 | 81 | 5 | its own build |
| [T35](#task-t35--contrast-fits-the-premises-retention-reading-and-the-gate-states-on-file-sets-b-and-c) | Contrast fits, the premise's retention reading and the gate states on file sets B and C | 46 | 46 | 0 | its own build |
| [T36](#task-t36--retention-words-and-binding-the-retention-replay-and-the-last-cleanup) | Retention words and binding, the retention replay and the last cleanup | 184 | 183 | 1 | its own build |
| [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks) | README, the root README row and three shell checks | 23 | 21 | 2 | its own build |
|  | **All tasks** | **3,921** | **3,831** | **90** |  |

The changes of [T00](#task-t00--scaffold-package-ci-job-independence-guard) to [T17](#task-t17--the-premise-task-quote-check-schema-and-entries) were tried on a larger base that the plan was first written against, before it was moved onto slice 1 as it stands on main. On the final tree only some of them were tried a second time (the tasks [T00](#task-t00--scaffold-package-ci-job-independence-guard), [T09](#task-t09--report-markdown-and-json-writer-with-the-fence-and-the-repair-loop-it-reads), [T10](#task-t10--the-pipeline-without-the-model-and-the-first-command), [T16](#task-t16--the-typed-sentence-closed-sets-and-the-draft-schema), [T17](#task-t17--the-premise-task-quote-check-schema-and-entries)); the counts of the others are those of the earlier base, and nothing in this document says that the same changes would be refused by the tests of the final tree. A run over the final tree, made by a tool and not by hand, is reported after these lists ([_Mutation run over the finished tree_](#mutation-run-over-the-finished-tree)); it does not replace these counts, since it does not make the changes that these records name.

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

**T18** (2 of 69):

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

**T36** (1 of 184):

- `prompt: the reversal form is not taught as written`: none: the test that repeated the sentences of the prompt was cut (F2): the prompt is English that no check reads, and the test failed with every rewording

**T37** (2 of 23):

- ``README.md: write `Holm and Benjamini-Hochberg` in lower case``: not caught on purpose: check 2 compares without regard to case, so a method written in lower case still counts as named
- `` README.md: change the status from `The live run has not happened` to `The live run has happened` ``: not caught: no check reads the status prose; a test that matched it would only repeat the README


### Mutation run over the finished tree

The changes of the table above were made by hand, task by task. After the last task, a tool made changes by rule to the whole package instead, one small step at a time, in the 42 modules of `src/analyst_iv_diagnose`. Its operators are these: a comparison flipped, `and` put for `or` and the reverse, a number moved by one, `+` put for `-` and the reverse, a condition replaced by true and by false, a `not` removed, a returned value replaced by `None`, a call dropped, one element deleted from a list, and an `X` appended to a text that the code compares. It generated 12,380 changes and kept 11,135 of them: at most four on one source line (`--per-line 4`, different operators first, chosen by a fixed seed), so 1,245 were left out. For each change it ran the tests that execute the changed line, on a private copy of the tree, and the project itself was never touched. A change that makes one of them fail is *killed*. A change that none of them noticed *survived*, and each survivor was run against the whole suite next, because a test that only reads a value built elsewhere is not selected for the line that builds it.

| End state of a change | Changes |
| --- | --- |
| Refused by a failing test (the first run of the selected tests, the run of the whole suite, or a whole-suite run of a line no test reaches alone) | 10,385 |
| Refused by a time-out of the selected tests (a loop that never ends) | 3 |
| Refused by an import error (no test file of the selected tests could be imported) | 81 |
| Survived, judged a gap, and now pinned by a new test | 273 |
| Survived, judged equivalent | 286 |
| Survived, judged unreachable | 71 |
| Survived, judged unpinned text | 4 |
| Survived, judged a gap, and left without a test | 32 |
| **All changes tried** | **11,135** |

An *import error* is a change to a line that runs when its module is loaded, after which the test files that import the module could not even be collected: the change is detected, but no test asked a question about the changed behaviour, and the tool counts it apart from a kill. A *time-out* is a change under which the selected tests do not end, which is also a detection and not a test of a value. Both are shown apart in the table and left out of the first share below. 7 of the changes killed by a test are on lines that no test reaches in its own process, because only a test that runs the command as a subprocess does; the whole suite killed them.

**What the 666 survivors were.** Each was read by an agent, whose verdict a second agent then tried to refute, and the second changed the verdict of a minority, in both directions. 286 are *equivalent*: no input and no caller can tell them from the original (for example a flag of a record class that nothing writes to, or a value that its readers compare only with true or false). 71 are *unreachable*: the changed line runs only under a guard that no entry point of the package can make true. 4 are *unpinned text*: a sentence of the prompt that the command sends to a model, which no test reads on purpose (a test of it would repeat the prose and fail with every rewording). The other 305 are *gaps*: behaviour that no test executed, although the code is right. Of these 161 would change a result that reaches the output (a verdict, a number, a set of entries), 63 a text or a layout, and 81 a detail of a message or of a limit.

**The tests added.** 273 of the gaps are now pinned by 24 new test files, `tests/test_pins_<module>.py`, with 211 tests in all, quoted in [T36](#task-t36--retention-words-and-binding-the-retention-replay-and-the-last-cleanup), the last task that changes code. The rule for what became a test was: every gap of the kind *result* or *format*, and a *minor* gap when it pins a boundary or a limit, a reference value, a fence or security property, an error category, the written-out order of a list, or a name that other code reads. By kind, 161 are *result*, 62 *format* and 50 *minor*. Each test passes on the code as it stands, since the code was right, and each of the changes was run against its file, on a private copy of the finished tree, and failed it; every test of the files fails under at least one of the changes named for it, so none of them repeats another. This check is the one that the tests needed, since a test written for a change that survives cannot otherwise be told from one that does nothing.

32 gaps have no test. 20 of them are on the line of a record class whose flag (`frozen`, `kw_only` or `slots`) was changed: what the change alters is the error that an assignment would raise, and nothing in the package makes that assignment. 12 are a detail that the contract does not fix (how many cells a reason names, the width of an excerpt, the wording of a prompt) where a test could only pin a quirk of the code. The flags of record classes are 152 survivors in all: 110 judged equivalent, 22 unreachable and 20 a gap, and the batches of the classification did not always label alike the same kind of flag.

**What the run shows, and what it does not.**

- It shows that 93.3% of the changes tried were refused by a failing test before the new tests were added, and 95.7% with them; counting the time-outs and the import errors as refused too, 96.5% with them. After the new tests, 393 changes are refused by nothing, and the lists below name each one. It is a share of the changes that these operators can make, and not a share of the behaviour that is tested.
- The operators are those above. A change of another kind (two arguments swapped, a branch added, a list put in another order, a value moved by more than one, a missing case) is not made, so the suite can still miss a fault that none of the operators can imitate.
- At most four changes were kept on one line, so a line with more than four has some variants untried; 1,245 are in that position.
- The verdicts *equivalent*, *unreachable* and *unpinned text* are readings of the code by agents, two for each change. Their reasons are not delivered, since each is long and none is written for a reader of the plan; the changes are listed below, so that a reader can judge them again. A wrong verdict hides a gap.
- The tool is not part of the plan and nothing in the repository runs it. The run was made once, on the tree as the last task leaves its source, before the new tests were added; the new tests were run against the changes named for them and not against a second full run. *What would check it:* run a mutation tool over the finished package (`mutmut` or `cosmic-ray`, for example) with the whole suite, and read each survivor.

The end states of the changes in each module (tried, killed, time-outs, import errors, survivors, pinned by the new tests, and left with no test):

```text
module                    tried  killed time-out  error survived  pinned  left
cli.py                       86      85        0      0        1       1     0
cohorts.py                  388     351        0      0       37      16    21
computed_table.py           633     617        0      0       16       6    10
decompose.py                359     335        0      0       24       2    22
diagnose.py                 364     325        0      0       39      24    15
draft.py                    394     377        0      2       15       3    12
errors.py                     1       0        0      0        1       0     1
events.py                   116     108        0      0        8       1     7
fence.py                      2       2        0      0        0       0     0
figures.py                  368     310        0     25       33       7    26
gates.py                    747     725        0      0       22       7    15
header.py                   170     160        0      0       10       0    10
hypotheses.py               465     422        0      4       39      20    19
inputs.py                    89      85        0      0        4       0     4
ledger.py                    59      54        0      0        5       0     5
lifecycle.py                 41      39        0      0        2       0     2
locations.py                321     313        0      0        8       0     8
parameters.py               108     106        0      0        2       0     2
periods.py                   68      64        0      0        4       0     4
premise.py                  137     127        0      1        9       1     8
problems.py                   7       3        0      0        4       0     4
quality.py                  530     490        0      0       40      15    25
quotes.py                    26      22        0      4        0       0     0
rank.py                     134     124        0      0       10       1     9
readers/breakdown.py        135     130        0      0        5       0     5
readers/changelog.py        124     118        0      0        6       0     6
readers/docx.py              75      67        0      0        8       5     3
readers/players.py           62      61        0      0        1       0     1
readers/retention.py        135     128        0      0        7       1     6
readers/table.py             75      69        1      0        5       3     2
readers/text.py              19      16        0      2        1       0     1
repair.py                    43      35        0      0        8       1     7
report.py                   396     377        0      0       19       9    10
tables.py                   781     751        0      1       29      11    18
verify.py                    26      22        2      0        2       0     2
verify_binding.py          1128    1037        0     14       77      53    24
verify_claims.py           1317    1191        0     28       98      44    54
verify_evidence.py           82      82        0      0        0       0     0
verify_figures.py           399     367        0      0       32      15    17
verify_gates.py             161     150        0      0       11       7     4
verify_reasons.py           557     533        0      0       24      20     4
vocab.py                      7       7        0      0        0       0     0
all                       11135   10385        3     81      666     273   393
```

The changes that no test kills after the new tests, one line each: the module, the line and the column, the operator and what it changed, in the tool's own names.

**Equivalent: no input and no caller can tell the change from the original.** (286 changes.)

```text
cohorts.py:35:18 int 3->4   3  ->  4
cohorts.py:42:18 bool True->False   True  ->  False
cohorts.py:42:32 bool True->False   True  ->  False
cohorts.py:51:18 bool True->False   True  ->  False
cohorts.py:51:32 bool True->False   True  ->  False
cohorts.py:77:18 bool True->False   True  ->  False
cohorts.py:77:32 bool True->False   True  ->  False
cohorts.py:93:18 bool True->False   True  ->  False
cohorts.py:93:32 bool True->False   True  ->  False
cohorts.py:276:42 int 7->8   7  ->  8
cohorts.py:381:18 bool True->False   True  ->  False
cohorts.py:415:21 boolop And->Or   weeks and not rest  ->  weeks or not rest
cohorts.py:452:63 int 0->1   0  ->  1
cohorts.py:456:17 int 0->1   0  ->  1
cohorts.py:496:50 cond comp-True   part is not None  ->  True
computed_table.py:50:18 bool True->False   True  ->  False
computed_table.py:50:32 bool True->False   True  ->  False
computed_table.py:121:37 int 1->0   1  ->  0
computed_table.py:163:32 boolop And->Or   loc.kind == "parameters" and loc.keys["stat"] == "value"  ->  loc.kind == "parameters" or loc.keys["stat"] == "value"
computed_table.py:283:17 bool False->True   False  ->  True
computed_table.py:284:18 bool True->False   True  ->  False
computed_table.py:470:13 int 0->1   0  ->  1
computed_table.py:539:13 int 0->1   0  ->  1
computed_table.py:809:28 boolop And->Or   cell.wilson_base and cell.wilson_current and cell.newcombe  ->  cell.wilson_base or cell.wilson_current or cell.newcombe
decompose.py:35:18 bool True->False   True  ->  False
decompose.py:35:32 bool True->False   True  ->  False
decompose.py:51:18 bool True->False   True  ->  False
decompose.py:51:32 bool True->False   True  ->  False
decompose.py:62:18 bool True->False   True  ->  False
decompose.py:62:32 bool True->False   True  ->  False
decompose.py:80:18 bool True->False   True  ->  False
decompose.py:80:32 bool True->False   True  ->  False
decompose.py:93:18 bool True->False   True  ->  False
decompose.py:93:32 bool True->False   True  ->  False
decompose.py:101:18 bool True->False   True  ->  False
decompose.py:101:32 bool True->False   True  ->  False
decompose.py:111:18 bool True->False   True  ->  False
decompose.py:111:32 bool True->False   True  ->  False
decompose.py:125:18 bool True->False   True  ->  False
decompose.py:125:32 bool True->False   True  ->  False
decompose.py:215:44 cmp In->NotIn   i in moved  ->  i not in moved
decompose.py:571:21 int 0->1   0  ->  1
diagnose.py:238:7 cond if-True   table is not None  ->  True
diagnose.py:364:50 cond ifexp-True   kind == "rate"  ->  True
diagnose.py:381:68 elem delete-0   (*computed.ranges, *ranges)  ->  (*ranges,)
diagnose.py:387:60 cond ifexp-True   head.onset is not None  ->  True
diagnose.py:410:41 elem delete-0   (windows.before, windows.base, windows.current)  ->  (windows.base, windows.current)
diagnose.py:428:27 cond ifexp-False   column is None  ->  False
diagnose.py:429:67 cond ifexp-False   cell.cohort_size  ->  False
diagnose.py:603:48 int 0->1   0  ->  1
draft.py:123:32 bool True->False   True  ->  False
draft.py:179:32 bool True->False   True  ->  False
draft.py:191:32 bool True->False   True  ->  False
draft.py:220:32 bool True->False   True  ->  False
draft.py:235:32 bool True->False   True  ->  False
draft.py:243:32 bool True->False   True  ->  False
errors.py:20:8 call pass   super().__init__(message)  ->  pass
events.py:29:75 int 0->1   0  ->  1
events.py:33:18 bool True->False   True  ->  False
events.py:33:32 bool True->False   True  ->  False
events.py:52:18 bool True->False   True  ->  False
events.py:52:32 bool True->False   True  ->  False
events.py:64:18 bool True->False   True  ->  False
events.py:64:32 bool True->False   True  ->  False
figures.py:75:18 bool True->False   True  ->  False
figures.py:75:32 bool True->False   True  ->  False
figures.py:265:9 int 173->174   0x00AD  ->  174
figures.py:267:9 int 1564->1565   0x061C  ->  1565
figures.py:271:8 elem delete-6   ( (0x00AD, 0x00AD), # soft hyphen (0x034F, 0x034F), # combining gra...  ->  ( (0x00AD, 0x00AD), # soft hyphen (0x034F, 0x034F), # combining gra...
figures.py:271:9 int 8203->8204   0x200B  ->  8204
figures.py:272:8 elem delete-7   ( (0x00AD, 0x00AD), # soft hyphen (0x034F, 0x034F), # combining gra...  ->  ( (0x00AD, 0x00AD), # soft hyphen (0x034F, 0x034F), # combining gra...
figures.py:272:9 int 8234->8235   0x202A  ->  8235
figures.py:273:9 int 8288->8289   0x2060  ->  8289
figures.py:276:8 elem delete-11   ( (0x00AD, 0x00AD), # soft hyphen (0x034F, 0x034F), # combining gra...  ->  ( (0x00AD, 0x00AD), # soft hyphen (0x034F, 0x034F), # combining gra...
figures.py:276:9 int 65279->65280   0xFEFF  ->  65280
figures.py:278:17 int 65528->65529   0xFFF8  ->  65529
figures.py:279:8 elem delete-14   ( (0x00AD, 0x00AD), # soft hyphen (0x034F, 0x034F), # combining gra...  ->  ( (0x00AD, 0x00AD), # soft hyphen (0x034F, 0x034F), # combining gra...
figures.py:279:9 int 113824->113825   0x1BCA0  ->  113825
figures.py:280:8 elem delete-15   ( (0x00AD, 0x00AD), # soft hyphen (0x034F, 0x034F), # combining gra...  ->  ( (0x00AD, 0x00AD), # soft hyphen (0x034F, 0x034F), # combining gra...
figures.py:280:9 int 119155->119156   0x1D173  ->  119156
figures.py:304:37 int 7->8   7  ->  8
figures.py:394:36 int 0->1   0  ->  1
figures.py:419:58 int 1->0   1  ->  0
figures.py:454:19 int 1->0   1  ->  0
figures.py:465:18 bool True->False   True  ->  False
figures.py:465:32 bool True->False   True  ->  False
figures.py:603:7 cond if-False   not math.isfinite(points.value)  ->  False
figures.py:718:86 cond comp-True   match["word"]  ->  True
gates.py:268:18 bool True->False   True  ->  False
gates.py:268:32 bool True->False   True  ->  False
gates.py:278:18 bool True->False   True  ->  False
gates.py:278:32 bool True->False   True  ->  False
gates.py:289:18 bool True->False   True  ->  False
gates.py:289:32 bool True->False   True  ->  False
gates.py:298:18 bool True->False   True  ->  False
gates.py:298:32 bool True->False   True  ->  False
gates.py:318:18 bool True->False   True  ->  False
gates.py:318:32 bool True->False   True  ->  False
gates.py:382:70 cond comp-True   check.action  ->  True
gates.py:621:34 cond comp-True   fit.predicts == "new_players_move_with_movement"  ->  True
gates.py:633:15 return return-None   return "retention"  ->  return None
gates.py:639:19 return return-None   return "ratio"  ->  return None
header.py:52:18 bool True->False   True  ->  False
header.py:52:32 bool True->False   True  ->  False
header.py:66:18 bool True->False   True  ->  False
header.py:66:32 bool True->False   True  ->  False
header.py:74:18 bool True->False   True  ->  False
header.py:74:32 bool True->False   True  ->  False
header.py:94:18 bool True->False   True  ->  False
header.py:94:32 bool True->False   True  ->  False
header.py:103:18 bool True->False   True  ->  False
header.py:331:15 return return-None   return False  ->  return None
hypotheses.py:102:18 bool True->False   True  ->  False
hypotheses.py:102:32 bool True->False   True  ->  False
hypotheses.py:198:18 bool True->False   True  ->  False
hypotheses.py:198:32 bool True->False   True  ->  False
hypotheses.py:210:18 bool True->False   True  ->  False
hypotheses.py:210:32 bool True->False   True  ->  False
hypotheses.py:384:22 cond ifexp-False   rival  ->  False
hypotheses.py:532:30 cmp Lt->LtE   percent < 0  ->  percent <= 0
hypotheses.py:532:32 int 0->1   0  ->  1
hypotheses.py:664:7 cond if-False   age is None  ->  False
inputs.py:86:32 bool True->False   True  ->  False
inputs.py:100:32 bool True->False   True  ->  False
ledger.py:33:32 bool True->False   True  ->  False
ledger.py:63:32 bool True->False   True  ->  False
ledger.py:80:32 bool True->False   True  ->  False
lifecycle.py:25:18 bool True->False   True  ->  False
lifecycle.py:25:32 bool True->False   True  ->  False
locations.py:368:12 int 1->0   1  ->  0
locations.py:373:18 cmp Lt->LtE   equals < 0  ->  equals <= 0
locations.py:373:20 int 0->1   0  ->  1
locations.py:379:16 cmp Lt->LtE   rank < last  ->  rank <= last
parameters.py:35:32 bool True->False   True  ->  False
periods.py:25:18 bool True->False   True  ->  False
periods.py:25:32 bool True->False   True  ->  False
periods.py:63:18 bool True->False   True  ->  False
periods.py:63:32 bool True->False   True  ->  False
premise.py:172:15 return return-None   return 0  ->  return None
premise.py:251:21 int 1->0   1  ->  0
quality.py:60:18 bool True->False   True  ->  False
quality.py:60:32 bool True->False   True  ->  False
quality.py:72:18 bool True->False   True  ->  False
quality.py:72:32 bool True->False   True  ->  False
quality.py:390:20 int 0->1   0  ->  1
quality.py:390:61 int 0->1   0  ->  1
quality.py:428:63 int 0->1   0  ->  1
quality.py:431:19 cmp Gt->GtE   day > last  ->  day >= last
quality.py:508:93 bool True->False   True  ->  False
quality.py:516:33 boolop And->Or   row.numerator is not None and row.denominator is not None  ->  row.numerator is not None or row.denominator is not None
quality.py:517:26 str append-X   "numerator"  ->  "numeratorX"
quality.py:517:56 str append-X   "denominator"  ->  "denominatorX"
quality.py:646:17 arith Add->Sub   compared += 1  ->  compared -= 1
quality.py:664:33 cond ifexp-False   isinstance(period, date)  ->  False
rank.py:23:18 bool True->False   True  ->  False
rank.py:23:32 bool True->False   True  ->  False
rank.py:37:18 bool True->False   True  ->  False
rank.py:37:32 bool True->False   True  ->  False
rank.py:46:18 bool True->False   True  ->  False
rank.py:46:32 bool True->False   True  ->  False
rank.py:57:18 bool True->False   True  ->  False
rank.py:57:32 bool True->False   True  ->  False
rank.py:125:19 return return-None   return False  ->  return None
readers/breakdown.py:32:18 bool True->False   True  ->  False
readers/breakdown.py:32:32 bool True->False   True  ->  False
readers/breakdown.py:45:18 bool True->False   True  ->  False
readers/breakdown.py:45:32 bool True->False   True  ->  False
readers/changelog.py:108:37 boolop And->Or   start is not None and kind is not None and pairs is not None  ->  start is not None or kind is not None or pairs is not None
readers/docx.py:38:18 bool True->False   True  ->  False
readers/docx.py:38:32 bool True->False   True  ->  False
readers/docx.py:62:8 elem delete-3   ( zipfile.BadZipFile, zlib.error, # a damaged deflate stream: the a...  ->  ( zipfile.BadZipFile, zlib.error, # a damaged deflate stream: the a...
readers/players.py:35:11 cond if-True   text not in days  ->  True
readers/retention.py:33:18 bool True->False   True  ->  False
readers/retention.py:33:32 bool True->False   True  ->  False
readers/retention.py:48:18 bool True->False   True  ->  False
readers/retention.py:48:32 bool True->False   True  ->  False
readers/retention.py:82:11 cond if-True   cell is not None  ->  True
readers/table.py:38:18 bool True->False   True  ->  False
readers/table.py:38:32 bool True->False   True  ->  False
readers/text.py:56:43 str append-X   "\n\t"  ->  "\n\tX"
report.py:153:42 cond ifexp-True   _holds(ledger, "movement")  ->  True
report.py:237:11 return return-None   return False  ->  return None
report.py:274:15 return return-None   return []  ->  return None
report.py:324:15 return return-None   return []  ->  return None
report.py:559:58 bool True->False   True  ->  False
tables.py:181:36 cmp LtE->Lt   code <= 0xFFFF  ->  code < 0xFFFF
tables.py:181:39 int 65535->65536   0xFFFF  ->  65536
tables.py:369:7 cond if-False   text == "passed"  ->  False
tables.py:369:22 str append-X   "passed"  ->  "passedX"
tables.py:523:39 cond ifexp-False   computed  ->  False
tables.py:601:46 cond ifexp-True   stat == "share_of_change"  ->  True
tables.py:710:19 boolop Or->And   low is None or high is None  ->  low is None and high is None
tables.py:712:43 boolop Or->And   low.withheld or high.withheld  ->  low.withheld and high.withheld
tables.py:884:68 elem delete-1   [*entry.text.split(" | ", 4), "", "", "", "", ""]  ->  [*entry.text.split(" | ", 4), "", "", "", ""]
tables.py:884:80 elem delete-4   [*entry.text.split(" | ", 4), "", "", "", "", ""]  ->  [*entry.text.split(" | ", 4), "", "", "", ""]
tables.py:905:26 boolop Or->And   in_window.withheld or moved.withheld  ->  in_window.withheld and moved.withheld
verify_binding.py:209:18 bool True->False   True  ->  False
verify_binding.py:222:18 bool True->False   True  ->  False
verify_binding.py:394:18 cond ifexp-False   sentence.age is None  ->  False
verify_binding.py:878:18 bool True->False   True  ->  False
verify_binding.py:900:11 cond if-False   self.seg is None  ->  False
verify_binding.py:905:23 cond ifexp-False   self.seg is None  ->  False
verify_binding.py:967:47 int 1->0   1  ->  0
verify_binding.py:971:45 boolop Or->And   given["n"] or "0"  ->  given["n"] and "0"
verify_binding.py:1134:28 elem delete-0   (reading.sentence.segment, "all")  ->  ("all",)
verify_binding.py:1134:52 elem delete-1   (reading.sentence.segment, "all")  ->  (reading.sentence.segment,)
verify_binding.py:1139:15 cond ifexp-False   seg is None  ->  False
verify_binding.py:1182:44 elem delete-1   (sentence.segment, "all")  ->  (sentence.segment,)
verify_binding.py:1188:51 cond ifexp-True   event.kind  ->  True
verify_binding.py:1272:35 cmp Lt->LtE   close < 0  ->  close <= 0
verify_binding.py:1272:37 int 0->1   0  ->  1
verify_binding.py:1273:41 int 1->0   1  ->  0
verify_claims.py:177:18 bool True->False   True  ->  False
verify_claims.py:177:32 bool True->False   True  ->  False
verify_claims.py:194:16 str append-X   "release"  ->  "releaseX"
verify_claims.py:195:15 str append-X   "update"  ->  "updateX"
verify_claims.py:196:14 str append-X   "patch"  ->  "patchX"
verify_claims.py:197:16 str append-X   "rollout"  ->  "rolloutX"
verify_claims.py:198:15 str append-X   "launch"  ->  "launchX"
verify_claims.py:199:16 str append-X   "version"  ->  "versionX"
verify_claims.py:200:17 str append-X   "redesign"  ->  "redesignX"
verify_claims.py:201:19 str append-X   "onboarding"  ->  "onboardingX"
verify_claims.py:202:17 str append-X   "tutorial"  ->  "tutorialX"
verify_claims.py:203:16 str append-X   "feature"  ->  "featureX"
verify_claims.py:204:13 str append-X   "ship"  ->  "shipX"
verify_claims.py:205:15 str append-X   "deploy"  ->  "deployX"
verify_claims.py:206:13 str append-X   "push"  ->  "pushX"
verify_claims.py:207:14 str append-X   "build"  ->  "buildX"
verify_claims.py:208:16 str append-X   "go live"  ->  "go liveX"
verify_claims.py:211:20 str append-X   "acquisition"  ->  "acquisitionX"
verify_claims.py:212:20 str append-X   "advertising"  ->  "advertisingX"
verify_claims.py:213:24 str append-X   "store featuring"  ->  "store featuringX"
verify_claims.py:216:17 str append-X   "campaign"  ->  "campaignX"
verify_claims.py:217:18 str append-X   "promotion"  ->  "promotionX"
verify_claims.py:218:13 str append-X   "sale"  ->  "saleX"
verify_claims.py:219:14 str append-X   "offer"  ->  "offerX"
verify_claims.py:220:17 str append-X   "discount"  ->  "discountX"
verify_claims.py:221:19 str append-X   "live event"  ->  "live eventX"
verify_claims.py:224:16 str append-X   "holiday"  ->  "holidayX"
verify_claims.py:225:15 str append-X   "season"  ->  "seasonX"
verify_claims.py:226:15 str append-X   "payday"  ->  "paydayX"
verify_claims.py:229:12 str append-X   "sdk"  ->  "sdkX"
verify_claims.py:230:24 str append-X   "tracking change"  ->  "tracking changeX"
verify_claims.py:231:16 str append-X   "logging"  ->  "loggingX"
verify_claims.py:232:12 str append-X   "bug"  ->  "bugX"
verify_claims.py:233:13 str append-X   "bots"  ->  "botsX"
verify_claims.py:234:18 str append-X   "telemetry"  ->  "telemetryX"
verify_claims.py:235:26 str append-X   "definition change"  ->  "definition changeX"
verify_claims.py:238:15 str append-X   "outage"  ->  "outageX"
verify_claims.py:239:13 str append-X   "news"  ->  "newsX"
verify_claims.py:240:19 str append-X   "competitor"  ->  "competitorX"
verify_claims.py:385:60 elem delete-15   ( "hazard", "survival", "churn faster", "lifetime", "left the game"...  ->  ( "hazard", "survival", "churn faster", "lifetime", "left the game"...
verify_claims.py:485:66 elem delete-1   (_alternatives(words), *more)  ->  (_alternatives(words),)
verify_claims.py:553:63 int 127232->127233   0x1F100  ->  127233
verify_claims.py:553:72 int 127488->127489   0x1F200  ->  127489
verify_claims.py:834:44 cond ifexp-True   value  ->  True
verify_claims.py:867:60 cond comp-True   entry is not None  ->  True
verify_claims.py:1187:49 boolop And->Or   family_of(entry.location) == "gate" and _stat(entry) == "unread"  ->  family_of(entry.location) == "gate" or _stat(entry) == "unread"
verify_claims.py:1189:38 cond comp-True   name  ->  True
verify_claims.py:1236:45 int 0->1   0  ->  1
verify_claims.py:1255:51 cmp GtE->Gt   f.start >= after.end  ->  f.start > after.end
verify_claims.py:1264:55 arith Mult->Div   entry.value * sign  ->  entry.value / sign
verify_claims.py:1280:55 arith Mult->Div   entry.value * sign  ->  entry.value / sign
verify_claims.py:1293:7 cond if-False   not hits  ->  False
verify_figures.py:150:12 int 1->0   1  ->  0
verify_figures.py:151:14 int 1->0   1  ->  0
verify_figures.py:152:10 int 1->0   1  ->  0
verify_figures.py:153:13 int 1->0   1  ->  0
verify_figures.py:156:69 cmp Lt->LtE   sign < 0  ->  sign <= 0
verify_figures.py:156:71 int 0->1   0  ->  1
verify_figures.py:224:24 cmp Lt->LtE   figure.value < 0  ->  figure.value <= 0
verify_figures.py:264:27 cmp Lt->LtE   other.value < 0  ->  other.value <= 0
verify_figures.py:287:19 int 0->1   0  ->  1
verify_figures.py:287:62 cmp Gt->GtE   len(fields) > 1  ->  len(fields) >= 1
verify_figures.py:416:62 cmp Lt->LtE   _DIRECTION[word] < 0  ->  _DIRECTION[word] <= 0
verify_figures.py:416:64 int 0->1   0  ->  1
verify_figures.py:438:68 cmp Lt->LtE   _DIRECTION[word] < 0  ->  _DIRECTION[word] <= 0
verify_figures.py:438:70 int 0->1   0  ->  1
verify_figures.py:505:59 elem delete-1   (f"{figure.text} to {after.text}", None)  ->  (f"{figure.text} to {after.text}",)
verify_figures.py:518:24 elem delete-1   (words, None)  ->  (words,)
verify_gates.py:73:7 cond if-True   sentence.action in _MENDING_ACTIONS  ->  True
verify_gates.py:115:23 cmp Lt->LtE   view.n < N_MIN  ->  view.n <= N_MIN
verify_reasons.py:88:88 bool True->False   True  ->  False
verify_reasons.py:97:18 bool True->False   True  ->  False
verify_reasons.py:133:39 cond ifexp-True   sentence.event  ->  True
verify_reasons.py:340:15 return return-None   return "statement"  ->  return None
```

**Unreachable: the changed line runs only under a guard that no entry point of the package can make true.** (71 changes.)

```text
cohorts.py:362:7 cond if-False   now is None or week_earlier is None  ->  False
cohorts.py:362:19 boolop Or->And   now is None or week_earlier is None  ->  now is None and week_earlier is None
cohorts.py:363:15 bool False->True   False  ->  True
cohorts.py:363:15 return return-None   return False  ->  return None
cohorts.py:460:88 bool False->True   False  ->  True
cohorts.py:479:88 bool False->True   False  ->  True
computed_table.py:232:40 cond ifexp-True   computed.movements  ->  True
decompose.py:234:78 bool True->False   True  ->  False
decompose.py:474:84 bool True->False   True  ->  False
decompose.py:616:81 bool True->False   True  ->  False
diagnose.py:600:71 bool True->False   True  ->  False
gates.py:743:72 cond ifexp-True   unseen  ->  True
hypotheses.py:270:42 cond ifexp-True   brief  ->  True
hypotheses.py:276:69 cond ifexp-True   read.detail  ->  True
hypotheses.py:636:8 elem delete-0   { "rate_before", "rate_from", "change_pp", "low", "high", "interval...  ->  { "rate_from", "change_pp", "low", "high", "interval_level", "days_...
hypotheses.py:637:8 elem delete-1   { "rate_before", "rate_from", "change_pp", "low", "high", "interval...  ->  { "rate_before", "change_pp", "low", "high", "interval_level", "day...
hypotheses.py:638:8 elem delete-2   { "rate_before", "rate_from", "change_pp", "low", "high", "interval...  ->  { "rate_before", "rate_from", "low", "high", "interval_level", "day...
hypotheses.py:639:8 elem delete-3   { "rate_before", "rate_from", "change_pp", "low", "high", "interval...  ->  { "rate_before", "rate_from", "change_pp", "high", "interval_level"...
hypotheses.py:640:8 elem delete-4   { "rate_before", "rate_from", "change_pp", "low", "high", "interval...  ->  { "rate_before", "rate_from", "change_pp", "low", "interval_level",...
hypotheses.py:641:8 elem delete-5   { "rate_before", "rate_from", "change_pp", "low", "high", "interval...  ->  { "rate_before", "rate_from", "change_pp", "low", "high", "days_eac...
hypotheses.py:641:24 elem delete-6   { "rate_before", "rate_from", "change_pp", "low", "high", "interval...  ->  { "rate_before", "rate_from", "change_pp", "low", "high", "interval...
inputs.py:86:18 bool True->False   True  ->  False
inputs.py:100:18 bool True->False   True  ->  False
locations.py:57:18 bool True->False   True  ->  False
locations.py:57:32 bool True->False   True  ->  False
locations.py:65:18 bool True->False   True  ->  False
locations.py:65:32 bool True->False   True  ->  False
parameters.py:35:18 bool True->False   True  ->  False
premise.py:84:18 bool True->False   True  ->  False
premise.py:84:32 bool True->False   True  ->  False
premise.py:96:18 bool True->False   True  ->  False
premise.py:96:32 bool True->False   True  ->  False
problems.py:23:18 bool True->False   True  ->  False
problems.py:23:32 bool True->False   True  ->  False
problems.py:42:18 bool True->False   True  ->  False
problems.py:42:32 bool True->False   True  ->  False
quality.py:249:38 cond ifexp-True   header.retention  ->  True
quality.py:249:60 int 1->0   1  ->  0
quality.py:344:59 elem delete-0   (1, 7, 30)  ->  (7, 30)
quality.py:344:59 int 1->0   1  ->  0
quality.py:344:63 elem delete-2   (1, 7, 30)  ->  (1, 7)
quality.py:387:36 cond ifexp-False   table.cohort_grain == "week"  ->  False
quality.py:387:36 cond ifexp-True   table.cohort_grain == "week"  ->  True
quality.py:387:55 cmp Eq->NotEq   table.cohort_grain == "week"  ->  table.cohort_grain != "week"
quality.py:387:63 str append-X   "week"  ->  "weekX"
readers/breakdown.py:76:49 bool True->False   True  ->  False
readers/changelog.py:24:18 bool True->False   True  ->  False
readers/changelog.py:24:32 bool True->False   True  ->  False
readers/changelog.py:40:18 bool True->False   True  ->  False
readers/changelog.py:40:32 bool True->False   True  ->  False
readers/changelog.py:81:49 bool True->False   True  ->  False
readers/retention.py:77:50 bool True->False   True  ->  False
report.py:107:32 bool True->False   True  ->  False
report.py:146:22 cond ifexp-False   diagnosis.gates is None  ->  False
report.py:237:11 bool False->True   False  ->  True
report.py:255:7 cond if-True   sentence.section == "recommendations"  ->  True
report.py:557:51 bool True->False   True  ->  False
tables.py:884:64 int 4->5   4  ->  5
tables.py:971:55 cond ifexp-True   detail  ->  True
verify.py:49:18 bool True->False   True  ->  False
verify.py:49:32 bool True->False   True  ->  False
verify_binding.py:246:58 cmp Gt->GtE   len(fields) > 2  ->  len(fields) >= 2
verify_binding.py:246:60 int 2->3   2  ->  3
verify_binding.py:896:8 call pass   found.sort(key=lambda c: c.keys.get("metric") != self.sentence.metric)  ->  pass
verify_binding.py:896:54 cmp NotEq->Eq   c.keys.get("metric") != self.sentence.metric  ->  c.keys.get("metric") == self.sentence.metric
verify_binding.py:1200:20 cond ifexp-False   event is None  ->  False
verify_claims.py:756:35 elem delete-1   ("provisional", "not_yet_observable")  ->  ("provisional",)
verify_claims.py:914:61 elem delete-0   (None, float(match[stat]))  ->  (float(match[stat]),)
verify_figures.py:316:58 int 1->0   1  ->  0
verify_gates.py:113:51 cond comp-False   c.action == "provide_data"  ->  False
verify_gates.py:113:76 str append-X   "provide_data"  ->  "provide_dataX"
```

**Unpinned text: a sentence of the prompt that the command sends to a model, which no test reads on purpose.** (4 changes.)

```text
figures.py:572:29 int 40->41   40  ->  41
figures.py:577:25 int 40->41   40  ->  41
repair.py:34:8 call pass   super().__init__("; ".join(violations))  ->  pass
tables.py:748:23 cond ifexp-True   len(extra) == 1  ->  True
```

**Gap with no test: behaviour that no test executes, left untested because a test could only pin a detail that the contract does not fix.** (12 changes.)

```text
decompose.py:350:66 cond comp-True   key == "all"  ->  True
premise.py:46:8 elem delete-0   [ "You read one brief that a person wrote about a metric that moved...  ->  [ "The brief is given in one data block, one line for each paragrap...
premise.py:57:8 elem delete-3   [ "You read one brief that a person wrote about a metric that moved...  ->  [ "You read one brief that a person wrote about a metric that moved...
quality.py:256:11 cond comp-False   cell.dim is None and cell.age == age and (cell.cohort_start, cell.c...  ->  False
quality.py:256:70 elem delete-1   (cell.cohort_start, cell.cohort_end)  ->  (cell.cohort_start,)
tables.py:615:32 cond ifexp-False   crossed  ->  False
tables.py:725:15 return return-None   return []  ->  return None
tables.py:810:15 return return-None   return []  ->  return None
tables.py:897:15 return return-None   return []  ->  return None
verify_binding.py:1264:58 int 30->31   30  ->  31
verify_binding.py:1292:72 int 30->31   30  ->  31
verify_binding.py:1309:48 int 30->31   30  ->  31
```

**Gap with no test: a flag of a record class (`frozen`, `kw_only`, `slots`) changed; what it changes is the error of an assignment that nothing in the package makes.** (20 changes.)

```text
diagnose.py:104:18 bool True->False   True  ->  False
diagnose.py:104:32 bool True->False   True  ->  False
diagnose.py:115:18 bool True->False   True  ->  False
diagnose.py:115:32 bool True->False   True  ->  False
diagnose.py:124:18 bool True->False   True  ->  False
diagnose.py:124:32 bool True->False   True  ->  False
draft.py:123:18 bool True->False   True  ->  False
draft.py:179:18 bool True->False   True  ->  False
draft.py:191:18 bool True->False   True  ->  False
draft.py:220:18 bool True->False   True  ->  False
draft.py:235:18 bool True->False   True  ->  False
draft.py:243:18 bool True->False   True  ->  False
ledger.py:63:18 bool True->False   True  ->  False
ledger.py:80:18 bool True->False   True  ->  False
repair.py:38:18 bool True->False   True  ->  False
repair.py:38:32 bool True->False   True  ->  False
repair.py:48:18 bool True->False   True  ->  False
repair.py:48:32 bool True->False   True  ->  False
repair.py:56:18 bool True->False   True  ->  False
repair.py:56:32 bool True->False   True  ->  False
```
