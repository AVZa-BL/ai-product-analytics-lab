### What each task could not check

Each built task ends with a list of what it did not check, kept in its result record: 337 items for the 38 built tasks. They are printed here as the records state them, task by task. An item speaks of the plan as it stood at its own task: "yet" means "at this step", and a count inside an item is the count that the task had when it was built; later tasks and fixes changed many of them, and the figures at the end of the build are those of [Verification evidence](#verification-evidence). [T38](#manual-task-t38--live-run-manual) has no list: it is the live run, and nothing in it has been run. [Q37](#q37-are-the-closing-lists-of-the-limits-of-each-task-and-of-the-mutation-evidence-kept) asks whether this part is kept.

Two kinds of change were made to the task records. 22 items are reworded where they described how the task was built and not what is unverified; the facts that they state are unchanged, except that the clauses that named a test of an earlier base, which the plan no longer has, are dropped. 20 items are left out: they said only that the whole suite, a replay or the commit step of the task was not run when the task was built, or that a step was run by hand and has since been run by a replay. The whole suite has since run on the finished tree, and the replays are described under [Replays](#replays). A label that named a group of the fixes after a review (`G3`) is replaced by the review that the fix answered. The 317 items that remain are listed for 38 tasks.

#### T00: Scaffold: package, CI job, independence guard

Section: [T00](#task-t00--scaffold-package-ci-job-independence-guard).

- The CI workflow on GitHub's runners, and `uv pip install --system`, the install form CI uses, were not run. Checked instead: actionlint 1.7.12 exit 0 on the patched file, the YAML parse (10 jobs, the new job present), the `changes` step against 12 simulated events, and git apply in a one-section replay in a fresh copy of the base repository (6 files written, 1 copy, 1 patch, 6 commands, 0 output differences, clean git status, tree equal to the built tree, 27 passed).
- The guard against a real key, a real profile or a real proxy: it met a dummy key and made-up proxies only; it does not cover sendmsg with an address, gethostbyname, getnameinfo or a call of the C-level socket class.
- Scan bypasses: an `importlib.import_module`('referee') or `__import__` passes the import scan; the assignment scan does not follow a slice 1 module through another variable, sys.modules, vars(), patch.dict or monkeypatch.setitem, and does not see an in-place change of a value that slice 1 holds (a list appended to). `import anthropic` in the package's own modules is refused by no scan (the load test blocks the SDK while slice 1's modules load, and nothing else checks it), and the scan for the names of slice 1 reads import statements only.
- Imports (kept from slice 1) was shown to refuse an offending file but not tried against a broken version of itself; mentions (adapted), the scan for the names of slice 1 and the assignment scan were: the second fix run made 27 changes by hand (15 to the scans and their lists, 12 to a copy of the tree), each refused.
- The load test shows that the nine modules load without referee, numpy, scipy, yaml and the SDK, not that every function of them works without them.
- Platforms other than Linux (the USERPROFILE row of the guard reads a variable that Linux does not set), and the versions that uv resolves on another day.
- The whole plan replays: only this section was replayed, alone, on the base repository.

#### T01: Case files moved into tests with an md5 guard

Section: [T01](#task-t01--case-files-moved-into-tests-with-an-md5-guard).

- The replay of the whole plan from a bare checkout (with the CI patch and the environment step of the scaffold) and the whole suite with the other tasks' files were not run for this task. The section alone was replayed on a fresh repository holding the scaffold's files: every block ran, no recorded output differed, the whole-suite line passed (36 tests, ruff clean on src and tests) and the replayed tree equals the built tree for this task's files.
- The md5 sums were obtained and checked only under Python 3.12.13 and 3.13 on Linux; no other version, platform or line-ending setting was tried.
- `case_numbers.py` is pinned by no test: its stdout was compared once with the original script's by cmp (identical), and M56 (a changed constant) is refused by no test.
- An extra file written only into another seed's folder, and a set that names (identically in the helper and in the test) a file the generator never writes, would go unseen by this task's tests (the two cut assertions); both would surface in the first later test that reads the files.
- The removal of the temporary folders at exit is tested through a child process and by the absence of case-\* folders after this task's runs; it was not checked on another operating system, and a run killed by a signal leaves its folders.
- The timings (about 15 s per generation, about 40 s for the test file) come from a busy shared machine and are estimates.

#### T02: The door: ledger, readers and inputs

Section: [T02](#task-t02--the-door-ledger-readers-and-inputs).

- What the copied helpers (`_check_header`, `_check_widths`, `_refusal`, `_column_letters`, `_cannot_read`, the name check) do beyond their wiring rests on slice 1's own tests, which were not run for this task.
- `read_docx` is this project's own and has rows of its own; `decode_text` and `clean_text` are tested through `read_text` and `read_docx`, not on their own. The Word files of the tests are hand-built and none was written by Word: that a real file reads as they do is not tried, in particular the tab, the line break, the non-breaking hyphen and the content control that a brief typed in Word holds, the three hidden-text marks, and a table of contents that Word wrote, which is believed to be refused as hidden text because Word marks its page numbers `w:webHidden`.
- The 260 hand-made changes of Step 5 are not exhaustive (no mutation tool was run) and a change that was not thought of may survive. 31 of them were refused by no test; seven of those (the runs of a paragraph joined with a space, the paragraphs of a cell joined with no line break, the text of a paragraph stripped and not cleaned, a document with no body, the tab and the pipe as no delimiter, a fact that is not frozen) are refused since, by tests added by a later fix, and 26 changes made to the Word reader and to those tests were all refused; the other 24 stay as Step 5 records them.
- The messages of the csv module (three rows) are those of Python 3.12; the two sparse files of 20 million bytes, the name of 300 characters (ENAMETOOLONG) and the named pipe assume Linux or macOS. Nothing was run on another version or system.
- The one machine-specific line of the red output (the importlib path) was normalised by sed.
- The CI job on GitHub's runners was not run. The scaffold's boundary tests (27) were run on a copy that held the five files, and passed.
- Line coverage (all lines of both sources run) comes from a sys.monitoring script, since no coverage tool is installed; module-level lines run at import before the monitoring began count as run.
- A definition left out of a header is unwatched by design: a change in a part that a copy did not keep does not fail the scan.
- The cap of twenty problems of `read_table` is tried by `tests/test_reader_cap.py` of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) and by no test of this task

#### T03: Parameters and the location grammar

Section: [T03](#task-t03--parameters-and-the-location-grammar).

- The classes of eight statistics that the contract does not name (`parameters` `value`, `split` `base`, `current`, `numerator_base`, `numerator_current`, `denominator_base`, `denominator_current` and `denominator_change_pct`) are the plan's choice; the typed table of the test repeats them, so it pins them and cannot confirm them.
- The class of each single parameter row (`cnt`, `val` or `pct1`) is the plan's choice: the contract gives the figures and not their classes.
- The prose fields `used_by` and `note` of the parameters are quoted as data and pinned by no test (an emptied note of `n_min` is refused by none).
- `parse` raises `RecursionError` and not `LocationError` for a location that nests arrays a hundred thousand deep (tried once, no test pins it); only code writes locations here, so nothing hostile reaches it.
- Non-ASCII written as it is, and not as an escape, is the plan's choice (the contract leaves it open); only the written-order test pins it.
- The typed tables of the two test files were compared once with the tables of the contract by a script that is not part of the plan; they agree except for the eight classes above. That run is not part of the replay.
- The CI job was not run. The section alone was replayed on a copy of the repository with task [T00](#task-t00--scaffold-package-ci-job-independence-guard) applied (4 files, 5 commands, 0 output differences, 230 tests passed in that copy).
- The 75 changes of Step 5 are hand-made and not exhaustive. Not tried, and refused by no test kept: a writer that leaves a tab or another control character unescaped, and a `stat_class` that swallows the refusal of a kind or a statistic that does not exist and gives a default.
- None of the contract's 165 example sentences and none of its 9 battery rows can pass yet: nothing builds an entry yet.

#### T04: Periods and the run header

Section: [T04](#task-t04--periods-and-the-run-header).

- No consumer of Header, HeaderRead, Windows or DateRange exists yet: that later tasks can use these shapes as they are is unverified
- `time_zone` is only a label and is not checked against the IANA names; header facts hold text only (no typed value); the number of funnel steps is not capped here
- DateRange.shifted is tested only through `build_windows`, which shifts back: a shift forward and a shift past 9999-12-31 are untested, and `parse_day` has no direct test (it is read through the `as_of` rows)
- The wording of a refusal is pinned exactly only for the rows of `test_a_refusal_names_the_file_the_line_and_the_words` and for the flag refusal; the wording of questions is pinned by form, kind and path and by the two windows or metric names it quotes, not beyond
- The 193 hand-made changes are not exhaustive: they show that those changes are refused, not that no other fault is; one change (a number may be empty) is equivalent and was kept as not refused with its reason
- Behaviour on Python other than 3.12 (date.fromisoformat and date.fromisocalendar accept different forms in earlier versions) is not tested

#### T05: Breakdown reader and the four live data checks

Section: [T05](#task-t05--breakdown-reader-and-the-four-live-data-checks).

- Mypy in strict mode was run on copies of the four files and what they import (no issues), not in the project, which has no type-check step; nothing in the plan depends on it but the two assert lines
- No consumer of Breakdown, Row, Check, WITHHOLDS or `window_shape_questions` exists yet: that later tasks can use these shapes as they are is unverified
- Untested inputs: a blank dimension cell (read as an empty segment name), a table with no dimension column through `run_checks`, a blank row before a data row (the row numbers of the messages are then the table's, not the spreadsheet's), and a header whose aggregation does not fit the table (the header is not read)
- Ratio and funnel tables are refused by one stopgap line that no test of this task reaches, and `parts_sum_to_total` adds up the value column only; both are for [T11](#task-t11--ratio-effects-reversal-and-the-funnel-by-exact-shapley)
- Retention, changelog and players are accepted by `run_checks` and not read; `definition_or_tracking_change` and `players_tie_out` are `not_checkable` in every run of this task, whatever is passed
- The compact date 20261123, the week 2026-W54 and the week 2026-W9 have no row in this task since the cut: a second reader of the compact form alone would pass; `parse_day`'s refusal of them is pinned by [T04](#task-t04--periods-and-the-run-header)'s tests, not here
- The 173 mutations are hand-made and not exhaustive; 5 are not refused (three lines of the ratio and funnel stopgap, the line of `_check` that gives a failed check the nine families instead of those of its row, and the choice of the first of two total rows), each with its reason in the record
- Python other than 3.12 was not tried (Fraction and the date grammar are read by the standard library of 3.12); the time that the case's files take to write (about twenty seconds, and about 17 seconds for the whole run of the two files here) is an estimate for this machine
- The cap of twenty problems of the breakdown reader is tried by `tests/test_reader_cap.py` of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) and by no test of this task; its row no longer pins the whole tuple of twenty problems, so a change that skips a problem in the middle is refused by no test

#### T06: Additive contribution, shares and the crossed cells

Section: [T06](#task-t06--additive-contribution-shares-and-the-crossed-cells).

- The three Adtributor vectors are typed from planning notes that cite the paper's Tables 2 to 4; the paper could not be read offline, so the vectors were checked against the formula (forecasts add up to 100, actuals to 50, every share is (A - F) / (A total - F total)) and not against the paper.
- The hand-made changes are not exhaustive. These are not asserted: the symmetry of a swap of base and current, the movement of the pair W0 (5,681 to 5,688.7), the one-segment drop as a scenario, and the split of a day pair under sum and `as_given` (only the mean over one day of a segment is).
- Nothing consumes decompose.py yet: that [T07](#task-t07--the-case-ledger-and-the-data-gate), [T10](#task-t10--the-pipeline-without-the-model-and-the-first-command) and [T11](#task-t11--ratio-effects-reversal-and-the-funnel-by-exact-shapley) can use these shapes as they are (rows holding every segment, ValueError refusals, W0 by shifted windows, the daily keys, fractions for `contribution_pp`) is unverified.
- Mypy --strict was run clean on a copy of decompose.py (system mypy, imports followed silently); the project has no type-check step, and the test file was not type-checked.

#### T07: The case ledger and the data gate

Section: [T07](#task-t07--the-case-ledger-and-the-data-gate).

- Gates.range is a placeholder (position None, n 0, `p_min` None) and `compute_gates` reads no event: no entry of the range family or event exists yet, so nothing in this task can show that either is read right; two of the eight changes that no test refuses are about these, and [T14](#task-t14--rank-the-usual-range-looks-and-the-range-table), [T15](#task-t15--typed-hypotheses-allowed-actions-and-range-views), [T27](#task-t27--the-log-in-the-pipeline-events-relations-coverage-and-the-log-blockers) and [T28](#task-t28--the-rival-the-gate-and-the-six-event-gate-states) must test them.
- 17 of the 23 blocker codes are not produced by this task. The text and the clearing input of each are pinned by shape only (23 codes, in order, each with a non-empty text and input); the wording of `history_short` and of `retention_no_history` can change without any test noticing (two of the eight), and the task that produces a code must test its text.
- Rounding (half up on the decimal text of the float), the wording of the labels and the wording of the check entries were typed from the contract and not compared with a published source; the figures of the case were recomputed by hand outside the package, not by a second implementation of the ledger.
- The cuts and the 213 refusals rest on the task's own list of 221 hand-made changes; a wrong change that is not on the list may not be refused, and the list was extended for the edges it showed bare but is not proven complete.
- Eight changes are not refused, each with its reason in the list: the order of the dimension and the name in a label (equivalent, no family has both), the order of the writers in facts (equivalent while the five writers are listed in the order of the families), a deleted `NOT_YET` row (the refusal test takes its rows from the table itself, so a deleted row drops its own test), the range of the headline and the events given (placeholders), the input that clears `check_not_checkable` in the table (never printed) and the wording of two codes that nothing produces yet.
- Two tests that no change is refused by alone were kept on purpose: `test_a_share_under_the_floor_is_withheld_and_nothing_else_of_the_case_is` (the real-case reference of the three withheld shares) and the `top_cut` rows for exactly the top; by the leave-one-out rule used for the cuts they could go, and they stay as reference values.
- Strict mypy was run on a copy of the two modules (mypy was not installed where the task was built): after one real error was fixed (a Mapping used with | where a dict is needed), the only errors left are import-untyped for the slice 1 package `analyst_iv`, which has no type marker.
- An input that itself holds '; checkable with: ' would be read as part of the reason, because the text is split at the last occurrence; no test covers it (the inputs are fixed words of the contract).
- Synthetic data only: the case files are generated by the test fixture; nothing was run against real data, the network, a key or a model.

#### T08: Tables printed by code

Section: [T08](#task-t08--tables-printed-by-code).

- No Markdown renderer was run on any output: the tests pin the text that the escaping writes, not what a renderer shows (the block-start protection and the code span included).
- The private table of blank characters was compared with slice 1's once, over every code point (no difference), by a script that is not part of the tests; no test compares them, each range is pinned by one of its characters only (a range cut short at its other end is seen by no test), and the format characters come from the interpreter's Unicode database (one Python version).
- None of the contract's 165 example sentences and none of its 9 battery rows can pass yet (`examples_passing` is 0): no harness reads the tables.
- The hand-made changes are not exhaustive: the heading branch of the block-start marker, the limit of nine digits of a list number, a range cut short at one end, and the pairs of failed checks beyond the ones tested were not tried.
- The bracketed form of the reason of a withheld cell and the head of the contribution column are this task's defaults (the contract says only that the failed check is named); neither was compared with an example of the contract.

#### T09: Report: Markdown and JSON writer, with the fence and the repair loop it reads

Section: [T09](#task-t09--report-markdown-and-json-writer-with-the-fence-and-the-repair-loop-it-reads).

- Output with non-ASCII text was not checked in a real Markdown renderer: the hostile-text test compares the kinds of line and the live marks of a report with those of a plain one, by a reading of CommonMark that the test file spells out (BLOCKS, INLINE).
- The wording of the two unused-key notes and of the Answers line of a run that stopped is a default of this task; no published text was compared.
- The failures of the write are two patched calls (`Path.write_text` raising OSError, os.replace raising OSError) and a real NaN in the JSON, not a full disk or an immutable file; Windows (a rename onto an open file), a locale other than UTF-8, newline translation and two runs into one folder at once (they share the two temporary names) were not tried.
- The stand-in objects of the tests (dropped sentences, retention results, the rivals and fits strings of an event) stand for types that later tasks define.
- The two `__version__` constants are both 0.1.0, so the tests set report.VERSION and `report.ANALYST_IV_VERSION` to different strings; no run was made against a slice 1 whose version differs.
- The four keys of a check row of the JSON and `closed_sets` null are choices of this task; a parameter list other than the 20 of PARAMETERS was not tried (`parameters_table` reads the module-level list).
- One change of the list, Path.replace in place of os.replace, is refused by no test: it is equivalent (the method calls the function).
- `diagnosis.json` keeps the raw answer of every attempt, with its problems and its feedback, including sentences about figures that a check withheld; the report of slice 1, in its plan tree, wrote a hash instead. A run that stops on a wrong structure writes no JSON and no folder, its raw answers are kept nowhere, and its error line lists the violations without a cap (owner questions Q39 and Q38).

#### T10: The pipeline without the model and the first command

Section: [T10](#task-t10--the-pipeline-without-the-model-and-the-first-command).

- No model, key or network was used or is needed: every path that reaches a model ([T17](#task-t17--the-premise-task-quote-check-schema-and-entries), [T25](#task-t25--the-six-checks-composed-the-model-steps-and-the-offline-end-to-end-cut-line)) is untested here, no run of this task ends with exit 1 or 4 by itself, exit 1 is tested with a stand-in `run_diagnosis` that reports a dropped sentence, and exit 4 is not tested.
- A ValueError of the arithmetic is read as an input to mend (exit 2); only the `as_given` week of a table of days is tested, so the other ValueErrors that analyse can raise reach the command the same way untested, and a ValueError that is a bug of the arithmetic would read as a bad input too.
- The texts of the two Errno messages in `test_exit_statuses` (File name too long, Not a directory) are Linux's; no other platform, a full disk, an immutable file, a folder that may not be written, or two runs into one folder at once was tried.
- The limit of 400,000 characters is the length of the rendered ledger; no request was made to a model with a ledger of that size, and the words of the question that names what to collapse were not compared with a published text.
- Three of the 115 changes are refused by no test, and each reaches a line that only a later task runs: the gate entries appended to the ledger ([T27](#task-t27--the-log-in-the-pipeline-events-relations-coverage-and-the-log-blockers)), the clause that asks for an aggregation only of an additive breakdown ([T12](#task-t12--ratio-and-funnel-through-the-pipeline)) and the handing on of the ratio, effect, funnel and daily results to Computed ([T12](#task-t12--ratio-and-funnel-through-the-pipeline) and the tasks that write those families).
- No change tried separates the three tables with a hole (a day with no rows, a row written twice, a cell absent for a day) from each other, nor the row of a flag that disagrees with the header from the other rows of its test; they are kept because each reaches the withholding by another way.
- The 115 changes are hand-made and not exhaustive. The line tracer found every line of diagnose.py (168 of 168) and cli.py (107 of 107) run, but it does not see which way a branch went and does not follow the child process that runs `__main__.py`, which only the two python -m rows reach.
- Ratio and funnel breakdowns, a retention headline with its table, and the flags of later tasks (--brief, --replay, --model, --changelog, --players, --retention) are not run through the command; no example sentence of the contract can pass yet, because the run writes no sentence.

#### T11: Ratio effects, reversal and the funnel by exact Shapley

Section: [T11](#task-t11--ratio-effects-reversal-and-the-funnel-by-exact-shapley).

- A negative denominator and a text count of a ratio go through the lines that refuse a negative numerator and a decimal comma and were not tried on their own.
- The swap of the two windows of a ratio split (effects change sign by the form of the midpoint) is not asserted; only the Shapley engine and the funnel are.
- No real ratio or funnel export was tried: every table is written by hand and the case has neither.
- A week-grain ratio or funnel against a window that is not one whole ISO week, a funnel of one step, a funnel table with no (total) row through analyse (the funnel itself is tried on such tables), and `parts_sum_to_total` with (total) rows in some periods only were not tried.
- Shapley beyond 6 factors never runs (refused by the cap of 6 steps).
- The inputs of Das Gupta's Example 5.1 and Examples 2.1 to 2.3 were not compared with the printed report (Census P23-186); the derived figures agree with the print to its last decimal.
- The reversal reading is a default where the contract wording and the entry and exit rule disagree; it was not confirmed with the owner.
- The 99 changes are hand-made and not exhaustive; none of the contract's 165 example sentences and none of its 9 battery rows can pass yet (nothing here prints a figure).

#### T12: Ratio and funnel through the pipeline

Section: [T12](#task-t12--ratio-and-funnel-through-the-pipeline).

- Real exported data, the base window W0, retention ages ([T34](#task-t34--retention-in-the-pipeline-families-the-headline-mode-and-the-installs-timing)) and a ratio dimension with thousands of values through the command were not tried (the printed table was timed by hand at 8,000 values, no test holds it).
- No test holds the escaping of a dimension name in the head of a ratio table (the same call as for segment names, which is tested).
- A mix shift with no rate moving is not run through the command.
- A dimension value literally named (other) was probed by hand (the ledger holds both rows under one location and the printed table loses the row) and is named under Limits, not tested or fixed.
- The 95 hand-made changes are not exhaustive; only the two test files of this task were run against them, so a change that only an earlier task's test refuses is not listed. The one change that no test refuses, the Funnel section before Where, cannot be seen in any report (no run holds both a split and a funnel).
- Run against every row without stopping at the first failure, each of the 21 rows refuses at least one change and 20 of them refuse one that no other row refuses. The exception is the first test (the entries of [T11](#task-t11--ratio-effects-reversal-and-the-funnel-by-exact-shapley)'s reference table through the pipeline): it refuses 17 of the 95 changes, each also refused by another row, so the list alone does not show it to be needed. It is kept because it is the one test that holds the whole ledger of a plain ratio table (every entry, its unit, its order and the number of entries of each family), which an extra or missing entry of a later task would break first. That reason rests on judgement, not on the list. The owner may cut it if the working rules of the repository (CLAUDE.md) are read more strictly; Step 5 would then need a cut-evidence sentence, and the 95 changes would need re-running against the remaining rows.
- A line tracer over the two test files shows 208 of the 209 lines that this task wrote or changed in the five modules run; the one that is not is the call of the additive branch of `split_tables`, only re-indented under the new elif, which the additive tests of [T08](#task-t08--tables-printed-by-code) run in the whole suite.
- The words of the four questions and the form of the effects lines were not compared with a published text (the contract is silent).
- Whether the red output of Step 2 replays byte for byte in a clean checkout was not tried for this task alone: its only run-specific text, the temporary folder names, lies outside the quoted line ranges.

#### T13: The onset rule

Section: [T13](#task-t13--the-onset-rule).

- The null rates of the rule on random series (contract 4.3: 20.0% and 23.8% for a fall fixed in advance, 26.3% and 37.7% for a change-log scope, 38.7% and 62.1% for the headline) were not measured again; no test pins them.
- Real exports: the rule was tried only on hand-built series and on the case's synthetic series.
- `k_weeks` other than 3 and 4, and series with days of 0, were not tried.
- A pair of one-day windows given to `find_onset` would be read as the eight days between the base day and the current day; not tried (the caller's rule keeps day pairs out).
- The 54 hand-made changes of rank.py are not exhaustive.

#### T14: Rank, the usual range, looks and the range table

Section: [T14](#task-t14--rank-the-usual-range-looks-and-the-range-table).

- A ratio or funnel table with a day whose denominator is 0: the rule (no entry in either, the window is not whole, the history stops) is in the code and no test sends such a table; the change that keeps such a day in the denominators is refused by no test.
- A Computed built by hand with the daily rates of a rate and no denominators: the KeyError was seen once by a probe, no test holds it, and the change that reads the denominators softly is refused by no test.
- A funnel table with a dimension column, and the denominators of the segments of a ratio table (Computed.denominators['dim=value']): built by the analysis and read by nothing before [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage)/[T27](#task-t27--the-log-in-the-pipeline-events-relations-coverage-and-the-log-blockers); not tried. Retention: the pooled rule is only written down for [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs)/[T34](#task-t34--retention-in-the-pipeline-families-the-headline-mode-and-the-installs-timing); nothing runs it.
- No cut beyond the 18 rows is claimed. A leave-one-out over the 128 changes shows that 13 of the 49 rows refuse no change that no other row refuses (among them the three rows of the smallest p, the two of `beyond_all`, the case's own test and the new row of a rate whose days weigh differently, which is kept because it is the only row that types the position of a pooled rate and the history of six windows that it makes, and because the task names `series_range` tried directly with uneven denominators); no row refuses nothing, and whether a group of the 13 could be dropped together was not checked (no set cover).
- The byte-for-byte comparison covers case A, a day pair, and a rate, a ratio and a funnel table with equal daily denominators; not a table of weeks (it has no daily series, so `total_ranges` returns before reading any denominator) and no retention headline. The two uneven tables differ in 6 range lines each; only the W1 and W0 'current' figures of those lines are typed in a test.
- The null rates printed beside an onset (20.0% and 23.8%, 26.3% and 37.7%, 38.7% and 62.1%) are the contract's words from its own simulation and were not measured again; the test types the printed lines.
- Real exports: every series is synthetic (hand-built weeks, two uneven three-week tables and the case generator's files); a headline of weeks that do not run Monday to Sunday, a history longer than twelve earlier changes through the command and the entries of a series at a retention age were not tried.
- None of the contract's example sentences can pass yet: the run writes no sentence, and the harness for them does not exist.
- A day with no denominator withholds the range of a rate headline without a word in the report (owner question Q35). One change of `gates._range`, `base_window_unusual=False` on the early return changed to `True`, is refused by no test; it is probably equivalent, since nothing reads the field on that path.

#### T15: Typed hypotheses, allowed actions and range views

Section: [T15](#task-t15--typed-hypotheses-allowed-actions-and-range-views).

- No coverage tool is installed: the cuts are evidenced by 92 hand-made changes (not exhaustive) and by a line monitor over the 57 rows (194 of 194 executable lines of hypotheses.py, 51 of 51 added or changed lines of gates.py), which does not see which way a branch went.
- The kill matrix of the 86-row files was made for the first list of 70 changes; the changes added after it were run against the 57 rows only, and each is refused by them. That no change is refused only by a row that was left out is therefore shown by the matrix for the first list and by the 57 rows for the rest.
- Where the contract is silent: the words of Fit.detail for `does_not_fit` and for a share above the base, the lines of statement (its contents are fixed, its words are not), a whole-word match in any letter case for the instrumentation words (no handling of letters that only look alike), and none of an event on a headline with no relation carrying no phrase (contract 9.2 says both that none has no unread phrase and that every fit of such an event is 'the scope's share was not read').
- The literal reading of 'no check that withholds failed': a failed `players_tie_out` (which withholds only the lifecycle entries) closes investigate.
- An event on a day pair or on a ratio, funnel or retention headline through the command: only fit is tried, with the kind of headline given by hand; no run reaches it yet. A failed check is typed as the text of its entry, not made by a table with a hole.

#### T16: The typed sentence, closed sets and the draft schema

Section: [T16](#task-t16--the-typed-sentence-closed-sets-and-the-draft-schema).

- No real model call: that the provider accepts both closed schemas (this one and the premise's) is checked only by the first call of [T38](#manual-task-t38--live-run-manual), no test of the repo tries it any more; the prompt prose beyond the fragments that the prompt test pins is untested; both need the live run ([T38](#manual-task-t38--live-run-manual))
- Closed sets with a change log, a retention table or a players file are tried only on a ledger that the test extends by hand, until the pipeline builds them ([T27](#task-t27--the-log-in-the-pipeline-events-relations-coverage-and-the-log-blockers), [T28](#task-t28--the-rival-the-gate-and-the-six-event-gate-states), [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair), [T34](#task-t34--retention-in-the-pipeline-families-the-headline-mode-and-the-installs-timing)); event scopes enter the segments only through the `seg` key of an entry
- A metric that is literally named none would repeat the enum member none, which the API refuses; no test and no guard covers it
- The wording of the repair message is asserted for the fields that have a row or stand in the eight-fault test, not field by field for all fourteen; each field's check is refused-when-removed by at least one row
- The line monitor shows every executable line of draft.py run (316 of 316) but not which way each branch went; the matrix, not the monitor, is the evidence for the branches
- The one hand-made change that no test refuses (`_one_of` without the isinstance test) is equivalent: every list it reads holds strings only

#### T17: The premise task: quote check, schema and entries

Section: [T17](#task-t17--the-premise-task-quote-check-schema-and-entries).

- No model was called: whether a model given this prompt quotes the passages that a brief holds, and how often it leaves empty a field that the brief answers (the recall of the premise task), is unmeasured, and so is the API's acceptance of the schema (checked only against the checker of the API's subset that slice 1 keeps); the first model call is the live run of [T38](#manual-task-t38--live-run-manual).
- Units other than `%`, `percent` and `per cent` are not read: a letter touching the figure (`2k`, `8pp`) leaves no figure (`not_stated`), and a word after it (`8 points`) is compared as a plain number against `abs(change)`.
- A figure that is not first in the size quote (a date, a version or a count before the size: `In week 48 DAU fell 8%` reads 48) is read wrongly, by the contract's rule that the first figure is the size.
- A decimal comma ends the figure: `7,5%` reads as the plain figure 7 and reads `no`.
- A quote padded with emphasis marks to eight characters is kept (the minimum counts the characters of the quote, not what `quote_in` leaves of it); no test pins this.
- The events and the retention change reach `read_premise` empty through `diagnose._read_premise` until [T27](#task-t27--the-log-in-the-pipeline-events-relations-coverage-and-the-log-blockers) and [T34](#task-t34--retention-in-the-pipeline-families-the-headline-mode-and-the-installs-timing), so how the reading handles a real log and a real retention change is tried only on events and figures typed by hand.
- None of the contract's 165 example sentences and none of its 9 battery rows can pass yet: no step of the run writes a sentence.
- The 117 changes are hand-made and not exhaustive.
- That the provider accepts the premise schema is checked only by the first call of [T38](#manual-task-t38--live-run-manual); no test of the repo tries it

#### T18: Check 1 (evidence) and the rule-row harness

Section: [T18](#task-t18--check-1-evidence-and-the-rule-row-harness).

- No model and no network: every sentence is typed by hand; how a model uses the cap and the cites is shown by no test.
- Four of the contract's 165 example sentences run; the other 161 and the 9 battery rows are not run.
- Data recipes noretention, daypair, retention6w and `campaign_logged`, and ledger recipes ratio, weekcohorts and rise, are not exercised by any test (the last three cannot be applied yet).
- The paragraph numbers of the harness's quotes and the ratio recipe's base are guarded by no test (the two unrefused changes).
- The 500 cap is applied to every coincides sentence, whatever its frame; the contract gives it to the frame F4 only, and no check looks for that frame.
- The look-alike spellings of an id are those listed in the tests; the mutation list is hand-made and not exhaustive.

#### T19: Check 2: figures and quotations (D2 to D4)

Section: [T19](#task-t19--check-2-figures-and-quotations-d2-to-d4).

- No real model call: every sentence is typed by hand; how a model words figures against this check is shown by no test.
- Event-name masking has not been run against the change-log entries of a run (they do not exist yet); only against hand-typed events in the contract form.
- A positive level entry quoted as 'below 5%' is refused as a direction and as a hedge (literal reading); no test says whether a real report writes that. `up` and `down` after a figure are read the same way: `5.1% down from 7.0%` with no comma is a fall of 5.1.
- Of the contract's 165 example sentences 18 run (4 of Check 1 and 14 of D2 to D4) and 1 of the 9 battery rows (S7); 8 rows of D2 and 2 of D3/D8 wait for entries or the words check.
- A Word-authored brief and the case's change log are not used; the 155 mutations are hand-made and not exhaustive.
- The row accounting against slice 1's files was computed by comparing parameter values and test bodies, not by reading each row.
- The 14-row grid of blank characters sees a character that is blank only through `figures.is_blank`; a break that made one character blank only where it stands in a place of a sentence is not tried, and no code path does that. No coverage tool was installed where the task was built, so the cut is shown by changes and by the per-character breaks of `is_blank`, not by line coverage.

#### T20: Check 4, part A: the claims engine and the first eleven word lists

Section: [T20](#task-t20--check-4-part-a-the-claims-engine-and-the-first-eleven-word-lists).

- At this task only 39 of the contract's 165 example sentences run (18 earlier + the 21 rows of `claims_a.json`); the rest wait for entries that later tasks write.
- Timing is tested for the `...` gap only; blank-character, quotation and counterfactual long-sentence cases were probed once by script on an earlier build and are not in any test.
- The 124 mutations are hand-made and not exhaustive; the cut rows were judged by them only.
- Words in alphabets without a look-alike table, digit-for-letter (sh1p) and glued digits (cause2) can still hide a listed word.
- The time words of D6 pass wherever an ISO date stands in the sentence, `since` as a reason included; `afterward` passes in a sentence with no date. The wording that would close this is for the design's owner and is listed in what is not verified.
- A rise written as a fall in other words passes against a positive change (13 of 14 phrasings tried, a fall written as a rise is refused), and a comparison basis or a calendar word beside a true figure is read by no check (8 of 8 passed); both wait for the owner's decision on the word lists (owner question Q6).

#### T21: Check 4, part B: verdict, fit, share, agree words and the lemma tables

Section: [T21](#task-t21--check-4-part-b-verdict-fit-share-agree-words-and-the-lemma-tables).

- The reversal form of the direction words (read against every cited rate term) and the gate.unread path of the short names are tested only with hand-made entries; no ledger of the case holds a rate term or an unread gate naming a check.
- Agreement words are read against the cited `*_agrees` entry whatever metric it carries; the premise entries of the case carry no metric key, so the contract's 'for the metric the entry carries' has nothing to read here.
- The 154 form sentences are frames, not natural prose; the lists in the code and the data file were both written from the contract's table, so a form missing from the table is missing from both.
- The direction choices where the contract is silent (zero change, check-2 words, nouns) were not compared with any other source; no model-drafted sentences were read.
- The 72 mutations are hand-made and not exhaustive; the three cut rows were judged by them only.
- Examples count: 46 follows [T20](#task-t20--check-4-part-a-the-claims-engine-and-the-first-eleven-word-lists)'s convention (39+7); the contract's rows that need event, retention or D13 entries do not run yet.
- The Step 4 output of `tests/test_rules.py` in the section was recorded with the binding rows of [T22](#task-t22--check-3-binding-kinds-and-the-table-of-72) already present in the tree, so a replay in the order of the plan may print another count there.

#### T22: Check 3: binding, kinds and the table of 7.2

Section: [T22](#task-t22--check-3-binding-kinds-and-the-table-of-72).

- Event names, event ids, the scope of a cited event, age, installs, lifecycle, retention intervals and segment ranges are tested on entries put into the case's ledger by a recipe, typed in the form of their families; the entries the later tasks actually write are not confirmed by any test here.
- Only three split phrases (accounts for, is concentrated in, offsets) are read; a value that is all lower case or digits is read as an ordinary word that counts only between back ticks (a reading of the contract's plain-word rule, tried on the case's values and on a tier).
- What a relation, a contrast or an event frame says is not bound here (a hypothesis with a declared event is not asked for its prediction's reads); the contract's D5-metrics and D11 examples run as hand-made cases, not rows.
- No type checker is configured or installed, so the annotations of the new file were not checked by one; the 76 mutations are hand-made and not exhaustive.

#### T23: Checks 5 and 6: gates, premise agreement, reasons and actions

Section: [T23](#task-t23--checks-5-and-6-gates-premise-agreement-reasons-and-actions).

- No real model call: every sentence is typed by hand; nothing was tried on a draft written by a model.
- Rows 116, 117, 121, 125, 128-136 and 139-168 of the contract's example sentences are not run (they need entries or gates recomputation that no task provides yet).
- Behaviour against a real change log ([T27](#task-t27--the-log-in-the-pipeline-events-relations-coverage-and-the-log-blockers)/[T28](#task-t28--the-rival-the-gate-and-the-six-event-gate-states)): events are read as 'ev | date | kind | [scope |] name: text' from the description entries the tests put in the ledger; the form the change-log task writes is not confirmed here.
- The reading of D18 (read brief, premise section only, own metric) and of D16 (allowed actions from gates.actions) is a reading of the contract text, not compared with another reading.
- The conditions of an event, the order rule and the free-text action words are not read at this step.
- The text shape of a reason (D15) was not tried on a hypothesis written by a model. A second clause that a bare conjunction joins and no mark opens ('... -12.07% and it is the best one.') has the shape and is left to the word lists and the figure check; an aside between commas in the subject or the object is refused, which no Pass row of the contract needs.
- The text of an investigation in the recommendations ('Read the &lt;source&gt; for &lt;segment&gt;: &lt;observation&gt;', D16) has a frame that no check reads; the shape check reads the section `reasons` only.
- The saved failing run of Step 2 was made in a copy of the project as it stands when [T23](#task-t23--checks-5-and-6-gates-premise-agreement-reasons-and-actions) runs (the files of [T24](#task-t24--report-model-sections) and [T25](#task-t25--the-six-checks-composed-the-model-steps-and-the-offline-end-to-end-cut-line) left out), because verify.py of [T25](#task-t25--the-six-checks-composed-the-model-steps-and-the-offline-end-to-end-cut-line) imports both checks and would turn every row of the rules into a collection error.
- The 86 mutations are hand-made and not exhaustive.

#### T24: Report model sections

Section: [T24](#task-t24--report-model-sections).

- No model was called: the sentences are typed by hand, the verifier does not run on them, and a draft written by a real model was never printed by this code.
- The Markdown (list layout of sentences and cites, fit:/support: labels, Not supported lines) was not run through a real renderer; those layouts are this plan's choices, the contract fixes only the headings and the words of the support line.
- No section prints the support line, data-needs line, gate line or free-text notice yet; `support_line` is pinned as a function only.
- A cite missing from the ledger raises KeyError and relies on the cite check having run first; no test runs both together.
- The 77 hand-made changes are not exhaustive.
- The escapes of a bare link and of math are checked on the escaped text (no unprotected ://, www., @ or $ is left), not on a renderer's output: tests cannot run pandoc. pandoc 3.1.3 -f gfm was run by hand on the review probe before and after and finds no Link and no Math in the escaped texts; a reader other than a GitHub-flavoured one, a future one, and a `:name:` shortcode (drawn as an emoji) were not covered.
- The mode of a temporary file (0o666 before the umask, as `Path.write_text` gave it) and its UTF-8 encoding are not pinned by a test of their own; the race between the removal of a stale name and the exclusive creation is simulated by planting the link inside a wrapped os.open, not run with two processes; the behaviour of `O_CREAT`|`O_EXCL` on a link was tried on Linux only.

#### T25: The six checks composed, the model steps and the offline end to end (cut line)

Section: [T25](#task-t25--the-six-checks-composed-the-model-steps-and-the-offline-end-to-end-cut-line).

- AnthropicProposer is never built or called in any test (a stand-in is used for the command-line tests); behaviour with a real key, network and the live API, and acceptance of the premise and draft schemas by the API, were not run.
- Both replay files are written by hand, not recorded from a model: whether a model's own draft passes the six checks, and how many repairs it needs, is unknown.
- `conditions_on_kept_set` returns () at this step; the loop that reads it is tested with a fake only.
- No change log, retention table or players file is read yet, so the cause and the other metric of the premise are compared with no data.
- `max_repairs` has no command-line flag: another value is reached only through `run_diagnosis` directly.
- A real subprocess run of python -m `analyst_iv_diagnose` with --replay was not made; the command is run through main(argv) in tests.
- The 40 hand-made changes are not exhaustive; mutations 38-40 were run against `test_tamper.py` alone.
- An --out that cannot be written for a reason other than the three cheap checks is found only by the write, after the model calls (cli docstring and Limits say so); no writability probe was added.
- argparse's own messages (an unknown flag, a bad choice) do not go through `_say`, so a line feed typed into a flag name is printed by argparse as it is; only InputError, ProposerError, OSError, internal-error and progress lines are one line.
- A base window whose window before it leaves the calendar but is a valid week before the current one (current 0001-01-08, base 0001-01-01) runs to status ok with the window before shown as not available; only the case with both windows in the first week of year 1 (status 5) is held by a row.
- The two cut tests of this section are judged by hand-made changes only (the six above and the extra key and id cite in a replay file); the new test of the premise section reads the enum of the draft schema that `run_diagnosis` builds, not what a live model does with it.

#### T26: Change-log reader, relations, candidates, chance count and coverage

Section: [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage).

- Tables of three dimensions or more (the finest split read as the crossed cells of all three) were not tried
- A segment value that holds ';' or '=' is not told from the separators when a split row's name is read into pairs; no test or case has one
- The direction in which an onset was searched is not checked here; the callers must pass the headline's direction
- `installs_lag` was tried on onsets written in the test only, not on a retention table
- Nothing calls relations, candidates or coverage from the pipeline yet, so no entry, no gate and no log table is shown to use them from a run
- coverage() of an empty log raises and candidates() counts base.first to current.last without looking at the basis; neither is tested
- The shares of the case were checked against a sum of the breakdown's rows made by a throwaway script, not kept as a test
- The committed contract (the changelog columns and the event entry's description) says nothing of the white-space rule or of the refusal of ' | '; both are recorded as contract changes, and the committed contract text is not edited by the plan
- A log text with a vertical tab, a form feed or U+0085 was not run (the table reader removes or the same split reads them); the rows run a line feed, U+2028, a tab and runs of spaces
- The cap of twenty problems of `read_changelog` is tried by `tests/test_reader_cap.py` of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) and by no test of this task

#### T27: The log in the pipeline: events, relations, coverage and the log blockers

Section: [T27](#task-t27--the-log-in-the-pipeline-events-relations-coverage-and-the-log-blockers).

- `examples_passing` 76 is a planning figure (65 reported by [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage) plus the 11 contract rows of events.json, 4 Pass and 7 Fail): the rows were made from the planner's list of contract example numbers and all pass the harness, but the contract's 165 sentences were not recounted against the rule files
- A rate headline that is beyond all earlier changes was not run with a log (no test joined a daily ratio series with a log): the `kind != additive` clause of `diagnose._with_log` is written from the contract and no test of this task refuses its removal (a test of [T36](#task-t36--retention-words-and-binding-the-retention-replay-and-the-last-cleanup) does)
- A retention headline through a run, an event whose scope names two dimensions through the pipeline, a log of 30 events and a ledger near 400,000 characters were not run
- The ramp reading of `experiment_ramp_overlaps`, and the onset direction for a series that moved the other way, were not compared with another reading
- Four of the 62 hand-made changes were refused by no test (two equivalent orders, a share of 0 that is under its floor, the rate-headline guard)

#### T28: The rival, the gate and the six event gate states

Section: [T28](#task-t28--the-rival-the-gate-and-the-six-event-gate-states).

- No real model call: the end-to-end tests replay one answer, so how a model words a free-text action and whether it passes the word lists is unverified.
- Fits that read retention, installs or lifecycle, and the file sets B and C, are not run ([T34](#task-t34--retention-in-the-pipeline-families-the-headline-mode-and-the-installs-timing)/[T35](#task-t35--contrast-fits-the-premises-retention-reading-and-the-gate-states-on-file-sets-b-and-c)); every prediction that needs them is `cannot_say` here.
- Conditions 5 and 7 are printed as what the draft must hold; they are not checked against a kept draft ([T29](#task-t29--reasons-free-text-actions-and-the-order-rule)).
- A rival or campaign whose fit is 'fits' is exercised only through a hand-built Fit, never a run.
- `new_players_not_read` is pinned on the case with its log and on a run with none, not on a ratio headline or a day pair.
- The wording of the condition-2 FAIL line, 'not read (&lt;state&gt;)', the line 6 that lists only failing fits, the multi-rival line 7 and the 'needs an investigate sentence for &lt;scope&gt;' scope are this plan's own, not taken from the contract.
- Mutation 21 (blocker counts any rival) is equivalent in every reachable run; not refused by any test.

#### T29: Reasons, free-text actions and the order rule

Section: [T29](#task-t29--reasons-free-text-actions-and-the-order-rule).

- The installs statement, a rival with fit 'fits' and a rival with fit '`does_not_fit`' were checked only on gates edited by hand; no run of the case's files reaches them (the acquisition rival always cannot say until installs are read).
- The order rule was run on three seeds of file set A only (change log, no retention table); sets B and C were not run, and only the order was asserted.
- How a real model words a typed `run_check` or a free-text action (and whether the 32 markers catch an implied purpose) was not tried; the prompt bullet is checked only by its fragments.
- Mutations are 78 hand-made changes (59 of the task and 19 of a later fix), not exhaustive; no replay of the plan from the real earlier files was made for it at that point, and the red run was recorded on a copy of the tree with the task's source changes backed out.
- After the review of [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage) to [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair): the scope slot of a typed share check is `new <value> players` (`new players` for `all`, `new iOS US players` for a segment of two pairs); only `new iOS players` (platform=iOS) is reached by a fixture, since D5 binds the segment of a sentence to the scope of its event; the other two spellings of `_scope` are untested.
- After the review of [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage) to [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair): the clauses after the first `;` of a typed `run_check` are read with the rule of a free-text action (a frame, `the log may be incomplete`, or the words `could not be checked`), so a story that follows a frame in the same clause still passes both, and a last clause `the log may be incomplete.` that ends in a full stop is refused as no statement, as it is for free text; neither is tested. Closed in [T30](#task-t30--event-frames-d13-slots-singling-out-and-the-absence-form), which reads each clause in its whole shape and takes the full stop off the last.
- After the review of [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage) to [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair): no real model was tried with the new prompt text (scope, relation, none in unread figures); the prompt is checked by its fragments, and the model is not told which checks test which event kinds (the repair line names the fault only).
- After the review of [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage) to [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair): no example, form or replay was refused by the stricter typed `run_check`: old and new `verify_reasons` were run over all 125 rows of tests/data/rules and all 474 forms of tests/data/forms and pass the same cases (one Fail row prints a shorter tuple in its message); the replays hold no `run_check`.
- What the prompt tells the model (the shapes of a typed test, the order of an investigation, the scope and the relation of an expect) is tried by no test and is shown only by the first call of a model ([T38](#manual-task-t38--live-run-manual)); leaving the first marker out of the prompt is refused by no test either, since `that` also stands in the prompt in another sentence
- A premise sentence is not range-gated (D8 names none), and a product action written as ordinary advice outside a free-text action passes every check (owner question Q31).

#### T30: Event frames (D13): slots, singling-out and the absence form

Section: [T30](#task-t30--event-frames-d13-slots-singling-out-and-the-absence-form).

- Frame grammar where the contract is silent: the small words an apposition may add (a, an, the, with, and, of, for, in, on, to), F2's scope text, and the series text of a crossed segment (values joined by a space) were not compared with a log written in other words or run on a crossed-segment relation.
- The installs clause of F4 is checked for its shape only (three forms); installs entries, the installs statement's slots and F5 do not exist in the case yet, so no contract example sentence that needs them is in the rule files.
- A sentence that writes an event's name and declares and cites no event is read by check 3 but not by the singling-out check of check 4.
- `examples_passing` 95 of 165 assumes [T29](#task-t29--reasons-free-text-actions-and-the-order-rule) adds 8 rows (94 if it adds 7); not recounted by a tool.
- No real model call, network or API key was used; the changes of the mutation list are hand-made and not exhaustive.
- A sentence that writes the name shared by two events, declares none and cites none is read as about the first of them in the file; the case holds no two events with one name, and only the rows of the names test add them
- After the review of [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage) to [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair): a phrase of F3 inside the first clause of a free-text action (`..., as it precedes the onset of iOS by 2 days`) is read by no frame; probed on the free-text row, it passes with a figure that the ledger holds elsewhere. The contract leaves the first clause free; closing it needs a line of the D16 row (the lag stands in a clause of its own).
- After the review of [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage) to [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair): the clause of names alone (`retention was not read` with no `could not be checked`) was refused before and still is; no test holds it. A marker is looked for in the readings of check 4 only, so a character that is neither a blank, a mark nor in its look-alike table is not read as a letter of the marker.
- After the review of [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage) to [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair): the contract lines that this fix makes true or leaves silent are the D16 free-text row (464: `Every other clause is a frame or a statement`, the markers) and the D15 row (461: no line says a reason has no frame of the lag); neither was edited.

#### T31: Players reader and lifecycle flows

Section: [T31](#task-t31--players-reader-and-lifecycle-flows).

- A players file near the door's limit of 20,000,000 bytes (about six times the case's 3.5 MB) was not timed; the 20 s bound of the test only catches a reader that is quadratic in the rows.
- A `first_seen` after a day on which the player is active is not refused by the reader: it shows as a failed identity of the transition that reads it, and no test here pairs such a file with the tie-out of [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair). The point of the reader that no test guarded was the empty `player_id`, which was read as a player with an empty name and is now refused by a row of its own; the refusal of a player with two `first_seen` dates was not the unguarded point (it has its own row, and two changes to it are refused by that row).
- A day of a window with no row in the file counts as a day with no players; whether a window is covered by the file is not asked here.
- Nothing calls `read_players`, transitions or `lifecycle_offered` from the pipeline yet, so the lifecycle entries, the tie-out, the blockers `identities_failed` and `lifecycle_basis` and the sentences about the flows are not shown to work from a run.
- The figures 0.86, 1.00 and -37.72 were checked as rounded values of exact fractions in the test; the printed texts of the entries (ratio2 and pct2) do not exist yet and were not compared.
- One hand-made change is refused by no test (dropping the clause size(A) = retained + churned from the identities): it cannot fail for any file, retained and churned split the earlier set; the line stays because the contract asserts both identities.
- The cap of twenty problems of `read_players` is tried by `tests/test_reader_cap.py` of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) and by no test of this task

#### T32: Lifecycle in the pipeline: players tie-out and the day pair

Section: [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair).

- `examples_passing` 99 is the count after [T31](#task-t31--players-reader-and-lifecycle-flows) (94) plus the five rows of this task; no program recounted the 165 sentences.
- The week-over-week case pairs the header and breakdown of set A with the players file of set B, whose days agree on the days they share; a weekly distinct headline on 7-day windows with a players file, the one weekly basis that offers a lifecycle, was not run through the pipeline.
- A players file with a missing day inside a window now fails the tie-out and was run by hand on the day pair (before, base and current day) and on a weekly distinct headline (a day of the week, a file that ends early); the weekly case is tested at the check on small worlds, not through the pipeline.
- The commit of Step 6 was not run (no git where the task was built); ruff format is not enforced by the plan (on the finished tree `ruff format --check` reports two files), only ruff check, which is clean.
- No sentence of the contract that cites a lifecycle flow in prose from a model was run; the rule rows hold the sentences only.
- `ruff format --check src tests` reports two files, `tests/test_parameters.py` and `tests/test_reasons_step5.py`; no format gate runs, by the repository's convention.

#### T33: Retention reader and cohorts: cell states, intervals, range, contrast and installs

Section: [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs).

- No real retention export has been seen: the reader, the six fixed columns and the cell rules are proposals tried on the case's two tables and on small typed tables.
- The Wilson and Newcombe literals were computed with a Decimal script, not compared with a published table or another statistics package.
- The contrast on a table of 7-day cohorts is tried on a typed table of six week cohorts only, not through the pipeline; the 24h window model is tried through `cell_state` only, not through a whole table; a blank or a not yet observable cell in the larger window gives no contrast and no smaller window is tried (a smaller window is tried for an absent row only).
- The mutation list is hand-made and not exhaustive; 91 of 91 changes are refused by the final tests (the last 11 were added after the review of this task and are refused by the rows of the older pair and of the contrast weeks); one row (set C events with no contrast) is the only row that caught none of the first 80, and the rows added after the review were not counted again.
- Whole suite after the last change: 3925 passed, ruff check src tests clean, `check_imports` exit 0 with no import of `analyst_iv` from the four new files.
- The limit of 60 segment values was measured on one machine (4 cores): the smallest table that the ledger can hold (one age, two whole windows of cohorts) fits 66 values on 7-day cohorts and 72 on day cohorts, so 60 is the largest round number below both. A table that holds the current window only and more than 60 values (up to about 150 fit the ledger) ran before and is refused now; the columns are not limited apart from their values, and a file of many columns that only say `all` was not timed.
- After the review of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks): the cut row (set C, events 1, 2, 3 and 6) is shown to be no sole catcher of 14 changes of `event_contrast` (3 of the most-weeks bound are equivalent since the loop falls back to fewer weeks); a change that only it would catch was not found
- The row of the breakdown reader asserts the first, the last and the count of the twenty problems and no longer the whole tuple, so a change that keeps twenty problems but skips one in the middle is refused by no test of the cap
- A cohort that has a row at one age and none at the headline age is tried through the cells and the installs here and through no pipeline test.
- A column after the six fixed ones is told from a segment only by `all` in some row of it: a wide file (one column per age) and a file of percents only are still not read, and two extra columns that hold `all` in no row still get the refusal of two or more segment columns, not the words for one column. The words of the new refusal were tried on typed tables; no real export was seen.
- The header key `retention.kind` is printed and changes no cell state, so a younger current-week cohort can be compared with a more mature base-week one (owner question Q33).

#### T34: Retention in the pipeline: families, the headline mode and the installs timing

Section: [T34](#task-t34--retention-in-the-pipeline-families-the-headline-mode-and-the-installs-timing).

- No real retention export was seen; the case's tables and the null rates of the installs table (copied from the contract) were not compared with another source.
- A table of 7-day cohorts through the pipeline: the week-cohort filter of the retention split is refused by no test (mutation d6).
- Several declared ages for the premise and for the headline range: no test declares two ages for either (mutations d8 and g4 are not refused).
- `ratio_splits` with a segment column value that has no cells in a window (a ZeroDivision edge) was not tried.
- The sums of a segment column are checked for the current and base windows and for the base and older pair as far as the file holds the older window; nothing earlier, and `rows_complete` reads the current and base windows only, so a hole in the window before the base is neither refused nor counted.
- A retention headline on six weeks was tried through prepare, not through a whole run with a model.
- The hand-made changes are not exhaustive: 53 were made, 48 refused, 5 not (2 equivalent, 3 unreached by any test).
- The cause of a retention headline's window that no cohort has reached is read window by window (base first) from the total row of the table; a headline age whose window has a blank due cell beside early ones keeps the denominator text, and a window with no cell at all in the file is not read as unreached.
- The ledger Question names the retention table only when the retention family is the largest of its entries; the other families (installs, contrast, split) were never the largest in the tables tried (installs write about a fifth of the retention family per segment value), and no test has one of them largest.
- Lines 375-376 (an event range that cannot be taken is left out) and 416 (a 7-day cohort that is none of the three windows is left out of the split) of diagnose.py are run by no test; they are not in this change.
- After the review of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks): `_cells_complete` reads header.retention.ages[0] with a default of 1 and `_retention_faults` the ages (1, 7, 30) when header.retention is None: the same kind of unreachable arm (a table is read only with the header's retention keys), left as it is; the 7-day-cohort line of `_cohorts` in quality.py is run by no test (a week table is read through no pipeline test, as the Limits say)
- A table that stops short of a window is refused by `rows_complete` and not by the arithmetic: `decompose` still divides by the days of a window and a caller that skips the checks would value the days it holds.
- The window before the base is not required by `rows_complete` (a shorter history is not refused); a table that starts inside it is valued on the base and current windows and ranked on what it holds.
- The contract's words for `rows_complete` (no missing period between the first and the last) are silent on a window that the table does not reach, and on a cohort that has no row; the plan fails the first and reads the second as a size that is not known: both are the plan's reading.
- The two tables are joined by the exact spelling and `rows_complete` fails only a difference of letter case (compared with casefold) between a retention column or segment value and the breakdown's; a segment that is spelled otherwise, or that the breakdown lacks in any letters, meets no row and is not reported. A failed `rows_complete` withholds every figure of the run, so one segment written `ios` in one file and `iOS` in the other stops the report from printing figures until a file is changed; that it is a failed check and not a note on the run is the plan's choice, not the contract's, and was not put to the owner.
- Wide retention files (one column per age) and files of percents only are still not read: the reader tells a segment column from another column only by the `all` of its total rows, so an extra column that does hold `all` in some row is read as a segment, and two extra columns that hold it in none are refused as two segment columns.

#### T35: Contrast fits, the premise's retention reading and the gate states on file sets B and C

Section: [T35](#task-t35--contrast-fits-the-premises-retention-reading-and-the-gate-states-on-file-sets-b-and-c).

- No real retention export or installs file has been used; the planted causes are the case's two-week table with retained counts scaled by hand, on D1 only (D7 is not observable on the case).
- Only seeds 44, 1 and 2 are run on the two-week table and none on the six-week table; condition 6 closing ev5 on every seed of the six-week table is not known.
- The installs floor is decided on the printed percent; a fall of 9.996% prints as -10.00 and counts as at the floor.
- The words of the segment fit and the rate-term fit, and the entries listed as read, are this task's choice, not the contract's.
- The brief wording of the installs in the final text is derived from the full wording with one regular expression in `fit_reading`; an installs wording written elsewhere would not be shortened.
- The four rows that cannot run in the harness (export cells 131, 169, 175, 181) are not verified through the rules harness; their rules are refused by tests of earlier tasks (shown by mutation).
- The 37 hand-made changes are not exhaustive.
- The order rule is tried on the same seeds, files and rows as before; the three changes of the order rule that both versions let through are not new
- The words of condition 4 for an onset that is `none` (`no onset was found: the series does not move in the headline's direction on any day of the pair`) are the plan's, since the contract gives words to `not_located` only; the rule also returns `none` when a day of the 42 it needs is missing from the series, and the line then says the same. A series with a missing day is not in the case's files and is not tested.
- The twelve generators of planted causes in design 11 are reduced to the cases listed; no test asserts that a retention drop offers only `predicts` `none` and `break_location_by_age`, beyond the test of the rows of the cause table.

#### T36: Retention words and binding, the retention replay and the last cleanup

Section: [T36](#task-t36--retention-words-and-binding-the-retention-replay-and-the-last-cleanup).

- No model wrote the retention replays: how a model answers on the retention table and whether its sentences meet the new rules was not run
- The D10 and D19 wording rules for 'behaviour', 'within &lt;segment&gt;', 'install' and 'cohort' are not implemented or tested; the fifteen lifecycle words are read only in a sentence that cites a lifecycle entry
- The mix and rate rules were run on the platform split of the case only (no country split)
- The 164 count was taken from an export of the contract's examples; the contract's tables give 164 as well, and its line that says 165 counts four repeats and not five.
- The 62 mutations are hand-made and not exhaustive; the change that does not write the gate entries again after a ledger recipe is refused by `tests/test_harness.py` only, not by a rule row
- No real retention export was used; the case tables are synthetic
- The installs statement is read against the ledger's installs entries of the series, not against the cited ones: a right statement that omits the cite of `window.length_days` is not refused for it (probe p19)
- The series words of the installs statement and the 'day'/'days' noun after the window length are not compared with the entries
- The contract's example sentences, as the reference data holds them, still hold the D10 Pass and Fail sentences without ' at D1.', so 'every example has a row of the same text' does not hold for them, nor for a D13 Fail sentence (the owner questions, Q1, give what is known)
- A retention sentence cannot be an honest frame-only sentence that declares an age: the age rule asks it to write D&lt;n&gt;; the model is told to declare no age; no model run was made to see whether it does
- The replays and the verifier were run on the retention fixtures of the case (retention6w, weekcohorts, rise, the two-age ledger of the test); no model wrote a sentence of the new forms
- After the review of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks): the wording of D19 is registered as the contract lists it; the synonyms `chance`, `sampling error`, `statistically` and `excludes zero`, and a negation worded with a word outside the closed list of negators (`fails to be distinguishable`, `by no means`), are not read, so a sentence that says the interval excludes zero in another wording is not read against the interval (a decision of the plan, not a bug)
- After the review of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks): the words of D5, D9, D10 and D19 that the binding check looks for (the reversal form, `shifted toward`, `audience`, the effect words, `marginal`, the dimension, the split words, the enumeration, `N-day` and the ages) are looked for in the text as the claims check reads it, with look-alike letters, emphasis marks, case, dashes and white space folded and a blank character read both as nothing and as a space, and no longer in the raw text; a hyphen (`mix-effect`) and an age in words (`seventh-day`, `day-two`) still evade them, and the words of the mix and rate class read the text as a person reads it
- After the review of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks): a reasons sentence of kind hypothesis cannot say `a mix effect` without citing both effects of one split; whether that blocks a sentence the model wants to write was not run
- After the review of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks): the prompt in draft.py does not teach the new D19 reading (the cell and the interval sign) or the looks slots in words; no model was run against the new rules
- After the review of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks): the list gaps seen by the probe p10 (`only`, `just`, `exclusively`, `wholly`, `completely`, `simply`, `mainly` before `a mix effect`, `no mix effects`, `both of the platforms`) belong to other findings and closed lists and are not changed here
- After the review of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks): the reading of the cell state looks up the `cell_state` entry of the interval's own retention keys in the ledger; a ledger that holds no `cell_state` entry for it is read as observable
- After the review of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks): the cut of the two installs-clause rows is shown against the four changes of the clause and the change that lets any clause stand; a change of the clause that only those rows (and no cell of the matrix) would catch was not found, and cannot be shown not to exist
- The sentences of the prompt that teach the age, the definition, the two effects and the installs clause are tried by no test; what a model makes of them is shown only by the first call of a model ([T38](#manual-task-t38--live-run-manual))
- F3: the observation after the colon of an investigation and the first clause of a free-text action stay free (known passes A1 and C14), read by figures, cites and word classes only
- F3: the label of the frame for a crossed segment ('iOS US'), for 'all' ('the total'), for an audit source and for a break location is this plan's reading of a contract that gives the iOS example only; no model was run against the frame, and the prompt sentence that teaches it is tried by no test
- F3: the installs-allowed rule is written in `verify_binding.py` (from the cited entries) and again in `verify_reasons.py` (from the ledger); no test sets the two against each other
- F3: the segment label of a crossed cell was not mutated apart from the always-iOS change (M17), which the US row refuses
- F4: a sentence that writes `W0` or `W1`, the labels of the two windows, beside its own `D<n>` is refused as two ages; `the United States` is not read as `US`, a short value in capitals is read only in capitals, look-alike letters in a segment name are not folded, and the complement of the declared segment is read for the closed list of the negators only (`not on iOS` and `outside iOS` are not read; `but` only after `all`, `any` or `every`)
- F6: an event whose name or description holds a listed word of a class other than the closed world (`Major update`, `Big sale`, `Good Friday release`: D6 quantifier) cannot be named in a D13 sentence, which must begin with the name; the sentence is refused (checked on the three names, refused now and passed before). The apposition of D13 in `verify_binding.py` still reads the event's own words and knows nothing of the lists. Contract line 414 (apposition of the event's own words) and line 424 (`Event nouns`) are read against the rule of this plan (closed world, declared event), which the owner has not settled
- F6: the look-alike table still lacks b, f, m, n, t, z in lower case (no Cyrillic or Greek letter is drawn alike, by the Unicode confusables list), the Greek capital zeta, the small capitals and the alphabets whose look-alikes are in no table; the contract's letter list was not compared with the fonts of any reader
- F7: the three words before a registered phrase are counted across punctuation and clauses, so a negator in a clause that ends just before it (`was not 0, is distinguishable from sampling noise`) refuses a sentence that otherwise affirms it; a window of four words is not tried by any test (the mutation to four words survives), and the word `look` or `looks` is refused only in a sentence that cites a looks entry (a sentence that cites none may use it)
- F7: committed contract lines that the code now goes beyond or contradicts: line 219 (with provisional cells `no "distinguishable" wording is allowed`: now any word of the stem `distinguish` is refused there, in a sentence that cites a retention or a contrast entry), the D19 row at line 443 (`allowed with the interval entries cited: distinguishable from sampling noise, not distinguishable from sampling noise, binomial noise only`: the stem `distinguish` and a denial with another negator are now refused beside it) and the D8 row at line 434 (the contract lists no loose form of `K of M looks exceeded`: the word `look` or `looks` beside it is now refused)
- F7: the median clause of a range phrase is compared on the text that the entry prints (`0.49%`), not on its value; how the median of a retention series is scaled when the sentence quotes it (a fraction of a percentage point) is the owner's question about the scale of a retention change and is not changed here
- The dimension word of D10 must be the column name (a plural `s` is allowed): `By countries,` and `By device type,` are refused with the word to write. The roles of figures are not read (owner question Q32), and a bare `pp` fraction passes (owner question Q34).

#### T37: README, the root README row and three shell checks

Section: [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks).

- The live run: no test and no command here has called a model; the README says so and no check reads that sentence.
- The README's flags, exit codes, descriptions of the report and account of what a live run sends are written from the code as read once; only the nine imported names, the 15 methods and the three root README places are read by a check.
- The large-brief figures (400,000 one-letter paragraphs: about 9 seconds, about 860 MB, a 90 MB diagnosis.json, status 5) come from one run on one machine.
- The Word reader was run on hand-built files only.
- 164 example sentences against the contract's 165: the contract's line counts four repeated sentences where its tables hold five.
- The three shell checks are not part of the suite, so a README that lists a name that the code no longer imports, or leaves out one that it imports, is found only when someone runs check 1; a tenth name of slice 1 is refused by `tests/test_independence.py`.
- What a live run sends was read from the requests that the code builds (the premise, the draft, the repair block and slice 1's proposer) and measured once on the synthetic case (the ledger of a draft call: about 360 entries and 70,000 characters, about 420 entries and 85,000 characters for the six-week input); no check compares the README with the code, and what the provider does after a safety decline is taken from the comment of slice 1's proposer, not tried.
- The README's first count of the false-reject rate, 18 of 18 hand-picked harmless sentences refused, comes from a biased corpus and is read by no check; the live run measures the rate.
