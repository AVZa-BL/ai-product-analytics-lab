## Task T27 — The log in the pipeline: events, relations, coverage and the log blockers

**Why.** The change log is read and its events are related to the onsets (T26), but nothing in a run calls those functions: the run still prints no events, the data check for a definition or tracking change cannot fail, the premise cannot name the logged cause, and the Not shown section still says that no log was given. This task wires the log into the run: the four families `event`, `relation`, `candidates` and `coverage` enter the ledger after the premise, the range of each series that an event's scope names enters with them (so the looks count those series too), the premise reads its cause event from the log, the check `definition_or_tracking_change` fails when such a row meets the windows, five blockers are given by what the entries say, and the page prints the log as a table under the section What coincides. It adds to the rule files the 11 example sentences of the contract that cite these entries (4 that pass and 7 that fail) and two rows of the battery (contract 2.6, 3.4, 3.5, 4.3, 4.9, 4.10, 4.11, 6, 8.7, 9.4, 9.5, 10 and design 12 step 5). The risk is high because a run that has a log must still give the ids that a run without one gives to everything before the first series range, a relation must be withheld exactly when its check failed, an onset must be searched in the direction of the headline's change, and text from the log reaches the page. So the tests give every reference value of the case and every edge of the check and of each blocker its own row, and they run the page through the command line.

**Files.**
- Create: `analyst-iv-diagnose/tests/test_log_pipeline.py`, `analyst-iv-diagnose/tests/data/rules/events.json`
- Modify: `analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/report.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py`, `analyst-iv-diagnose/tests/test_report_sections.py`, `analyst-iv-diagnose/tests/test_rank.py`, `analyst-iv-diagnose/tests/test_verify_claims.py`

**Depends on.** T11, T15, T17, T24, T25, T26

### Step 1 — write the failing tests

`tests/test_log_pipeline.py` holds 17 tests of 82 rows (a row is one case of a parametrized test, and a test with no parameters is one row) and `tests/data/rules/events.json` 13 rows, which `tests/test_rules.py` runs. Every test runs on the synthetic case's files, on the case with a row added or the whole log replaced, or on the case's own ledger edited. No model is called and nothing needs the network or a key. The reference values come from the contract and from a sum of the case's table made apart from the code; the expected text of each blocker and of the events table is typed in the test.

| Test | Guards | Missed without it |
| --- | --- | --- |
| `test_the_log_of_the_case_gives_the_figures_of_the_contract` (38 rows) | The case's entries: the description of a point event and of the campaign interval, the start and end of the campaign, ev5's relation (series, onset 2026-11-23, both lags 4, in window, scope share 107.5 and base share 71.2, moved, 2 overlaps and 1 in scope), ev2's lag 46 and overlaps, ev3's lag from the end, ev6's lag -1 and not in window, the Android event with no onset and a scope that did not move, the candidates of iOS (2 listed, 1 whose scope moved, none on the onset day, at least 2 events on 11 of 14 days) and of the total, the coverage and its caveat, the looks (m 4, k 2), the premise's cause event `ev5`, the check counts (0 failed, 4 not checkable) and the check's state text. | A figure read on the wrong series or window, a premise that does not read the log, looks that count the total's range only, or a data check that is not given the log. |
| `test_a_run_without_the_log_says_so_and_has_none_of_its_entries` (1 row) | With no log: no `event`, `relation`, `candidates` or `coverage` entry, the check says no log was given, the blocker `no_change_log` and 2 looks. | Entries made up for a run that has no log, or a log that is read as empty. |
| `test_an_event_with_no_onset_date_has_only_the_scope_entries_and_a_small_share_is_withheld` (1 row) | The Android event: onset none, not in window, the base share and `scope_moved` given, the scope share an entry with no text (withheld), no lag and no overlap entries. | A lag or an overlap count for an event with no date to count from, or a share under its floor that is printed. |
| `test_the_log_adds_entries_after_the_total_and_leaves_the_earlier_ids_as_they_were` (1 row) | The first range entry of a series that an event names comes after the last range entry of the total, and every entry before it has the id and location that the run without the log gives it. | A replay recorded without a log citing other ids once a log is given. |
| `test_a_failed_check_withholds_the_relations_and_never_the_events_or_the_coverage` (1 row) | On the data whose current window is partial: every `relation` and `candidates` entry is withheld, no `event` or `coverage` entry is, and the table says `withheld` in the cells of the relation, the level and the chance count. | A relation printed from a window that a check refused, or an event hidden because the movement is. |
| `test_the_check_fails_only_for_a_definition_or_tracking_change_that_meets_the_windows` (9 rows) | No log, an empty log, a release, a tracking change a day before the base window, on its first day, a definition change on the current window's last day and a day after it, and intervals that end on the base window's first day and the day before it: the state, the reason that names the id, the kind and the dates, no withheld family, and the action `fix_tracking` only for the failed ones. | A boundary off by a day, a release that breaks the series, or a reason that does not name the row. |
| `test_the_case_log_gives_its_coverage_and_the_overlaps_of_the_events_with_an_onset` (1 row) | The case's blockers of the log: the coverage caveat, which is the log's own `CAVEAT` with its count and its two dates filled in, and the overlaps of ev2, ev3, ev5 and ev6 with their counts, no `no_change_log`, and the closed set of events `ev1` to `ev6` and none offered. | A blocker with a wrong count, one for an event with no overlap, a log that still says it is missing, or the caveat of the blocker and that of the log table worded two ways. |
| `test_one_other_event_near_the_onset_is_an_overlap` (1 row) | A log of two events a week apart: each has 1 other event near the onset and the blocker is given for both. | A blocker that needs more than one other event. |
| `test_a_retention_headline_has_no_relations_by_the_header_alone` (1 row) | A header whose headline is retention gives `relations_not_computed` through the blockers alone, since no run reaches it yet. | A retention headline that is given relations. |
| `test_an_experiment_ramp_in_the_candidate_window_is_a_blocker` (3 rows) | A ramp on iOS three days before the onset gives `experiment_ramp_overlaps`; a ramp in September and a release in the window do not. | A ramp blocker for every ramp of the log, or for any kind in the window. |
| `test_an_onset_that_is_not_located_is_a_blocker_for_the_series_an_event_is_read_on` (3 rows) | With the onset of iOS, of the total and of `country=US` edited to `not_located`: a blocker for iOS and for the total (named `the total`), none for a series that no event reads. | A blocker for a series nobody reads, or one that names the total `all`. |
| `test_a_log_with_a_headline_that_has_no_relations_says_so_and_prints_every_event_unread` (2 rows) | A ratio headline and a day pair: `relations_not_computed` and the coverage, no `relation` or `candidates` entry, and each row of the events table ends `scope not checkable` and `n/a`. | Relations for a headline that has none, or a table that invents a level. |
| `test_a_headline_within_the_usual_range_has_no_relations_and_still_lists_its_events` (1 row) | The case with its windows moved three weeks back: the headline is `within`, there is no relation or candidates entry, only the coverage blocker, and the six events are listed unread. | Relations read for a headline that is not beyond all earlier changes. |
| `test_the_events_table_has_a_row_for_each_event_with_its_level_and_the_chance_count` (1 row) | The whole table typed out: its 14 heads, the six rows (two lags, level 1 for ev5 only, the chance count `11 of 14 days had 2 or more listed events in the 14 days up to them`, `no onset date` for Android) and the caveat after a blank line. | A column in the wrong order, a level that needs one condition only, or a count that names the wrong figure. |
| `test_a_row_with_an_end_and_a_share_keeps_them_and_a_bar_in_its_text` (1 row) | A row with an end, a rollout share and a bar with no spaces (`a\|b`) in its text: both are entries (and ev5, which gives neither, has none), the date cell shows the interval, and the name cell holds the whole text with its bar escaped. | An end or a share that is written for every event, or a name cut at its first bar. |
| `test_text_from_the_log_cannot_make_structure_in_the_events_table` (15 rows) | Each hostile text of the report tests, as the name and as a scope value, makes the same lines, marks and links as a plain one and no invisible or blank-looking character. | A log that makes a heading, a link or an invisible character on the page. |
| `test_the_command_reads_the_log_and_prints_it_under_what_coincides` (2 rows) | With `--changelog` the page has What coincides between Where and Not shown, the table equals the events table, the looks line says 2 of 4 and Not shown holds `log_coverage`; without it the section and its table are not there, the looks line says 1 of 2 and Not shown holds `no_change_log`. | A flag that is not read, or a log printed in the wrong place. |

The 13 rows of `tests/data/rules/events.json` are sentences that cite the new entries: the size of the log in the conclusions, an event's name and date (one that passes and one with a figure that the entry does not hold), the absence form against the campaign data, a causal word in a hypothesis and in a recommendation, a confidence word, a time word, an event of the closed set, the words that agree or disagree with the brief, and the battery's two rows (a cite that is withheld and a quantity that is spelled out).

@@FILE analyst-iv-diagnose/tests/test_log_pipeline.py@@

@@FILE analyst-iv-diagnose/tests/data/rules/events.json@@

### Step 2 — run them and watch them fail

@@CMD python -m pytest tests/test_log_pipeline.py tests/test_rules.py -q expect-fail@@

A row of the rules file stops at its first cite, an event entry that the run does not hold:

@@INCLUDE /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/T27.red.txt lines=3639-3647@@

the table of the log does not exist:

@@INCLUDE /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/T27.red.txt lines=2494-2496@@

the data check never fails for a tracking change that meets the windows:

@@INCLUDE /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/T27.red.txt lines=2562-2563@@

and the summary:

@@INCLUDE /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/T27.red.txt lines=4104-4105@@

This is the right failure: the 13 rows of the rules file and 69 of the 82 rows of the new file fail because the entries, the table, the blockers and the live check are absent. The 13 rows that pass say what must stay as it is: the counts of the checks that fail and are not checkable, a run with no log, the check for a log with no such row, a release or a change a day outside the windows, a ramp long before the onset or another kind in the window, a series that no event reads, and the command without the flag.

### Step 3 — write the implementation

`diagnose.prepare` reads the log when the role is given, hands it to `run_checks` (whose check fails for the first definition or tracking change whose days meet the base window's first day to the current window's last), and `_with_log` adds the events, the coverage, the range of each series that an event's scope names and, only for an additive headline on 7-day windows that is beyond all earlier changes, the relations and the candidates, each onset searched in the direction of the headline's change. `computed_table` writes the four families after the premise (a share under its floor is an entry with no text), `gates` reads those entries for the five blockers (so a withheld relation says nothing) and lists each logged event as a gate that is not read, which the closed set of events of a draft needs until the gates are written, and `tables.events_table` prints the log from the entries alone, escaping every cell. `premise.py` needs no change: `read_premise` already takes the pairs of event ids and names and names the cause event from them.

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py@@

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py@@

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py@@

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py@@

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py@@

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/report.py@@

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py@@

Three earlier test files read the case through the pipeline, which now reads its log too, so each changes with it: the report's baseline gains the section What coincides, the rank test's stand-in for a log is a real event, and the claims test no longer writes the iOS range again since the run writes it. The rank test also gains one test of two rows, the least and the greatest earlier change of each of the case's countries, which no other test holds (the platforms' are in `CASE_SCOPES`). Its test of the usual-range section also types the four no-change rates that contract 4.3 gives beside the headline pair (not located 0.00% and 0.16%, `onset_days` above 7 in 0.01% and 6.69%), which `tables.py` prints on that line.

@@FILE analyst-iv-diagnose/tests/test_report_sections.py@@

@@FILE analyst-iv-diagnose/tests/test_rank.py@@

@@FILE analyst-iv-diagnose/tests/test_verify_claims.py@@

### Step 4 — run the tests and lint and watch them pass

@@RUN python -m pytest tests/test_log_pipeline.py -q@@

@@RUN python -m pytest tests/test_rules.py -q@@

@@RUN python -m pytest tests/test_report_sections.py tests/test_rank.py tests/test_verify_claims.py -q@@

@@RUN ruff check src/analyst_iv_diagnose/quality.py src/analyst_iv_diagnose/computed_table.py src/analyst_iv_diagnose/gates.py src/analyst_iv_diagnose/diagnose.py src/analyst_iv_diagnose/tables.py src/analyst_iv_diagnose/report.py src/analyst_iv_diagnose/cli.py tests/test_log_pipeline.py tests/test_report_sections.py tests/test_rank.py tests/test_verify_claims.py@@

The rules file adds 11 of the contract's example sentences (4 that pass and 7 that fail), which brings the count that the rule files hold to 76 of 165, and two rows of the battery (a withheld cite and a spelled quantity) to the one that it already held, three of the nine. The whole suite and the linter over everything built so far, which also run the scaffold's guard over the new files (nothing here imports Referee, numpy, scipy or yaml), are the last command; its output is not quoted, since it changes with every task.

@@CMD python -m pytest -q && ruff check src tests@@

### Step 5, evidence (a record, not a step)

@@MUTATIONS@@
The changes are to the edges of the check (each end of the windows, the kinds that break a series, an empty log read as none), to the blockers (each count and boundary, a ramp counted for every ramp or for another kind, the total named `all`, a series reported once for each event, a withheld relation read, the retention, ratio and day-pair conditions taken out), to the pipeline (the direction of the onset, a headline within the usual range, the names the premise reads, a scope series read or not, a run with no log read as an empty one), to the writers of the four families (each value, the share floor, the order of the ranges), to the daily series of a dimension's value that the range of a scope reads (one earlier day counted twice) and to the table, the section and the flag (the level rule, a withheld cell, escaping, a name with a bar, the order of the lags).

Four changes were refused by no test, nor by the tests of the files they touch: the order of the two groups of range entries and of the table of writers changes no entry, a share of 0 is under its floor and is written without a text in any case, and the guard that keeps a rate headline beyond all earlier changes from relations needs about 20 weeks of a rate that no test builds. Three rows were cut or changed because no change told them from the rest: the count of passed checks (it follows from the other two counts of seven), the assertion that the ledger follows the family order (it compared the ledger with the list that wrote it), and the start of ev5, a point event, now the campaign's.

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py analyst-iv-diagnose/src/analyst_iv_diagnose/report.py analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py analyst-iv-diagnose/tests/test_log_pipeline.py analyst-iv-diagnose/tests/data/rules/events.json analyst-iv-diagnose/tests/test_report_sections.py analyst-iv-diagnose/tests/test_rank.py analyst-iv-diagnose/tests/test_verify_claims.py &&
  git commit -m "feat(analyst-iv-diagnose): the change log in the pipeline: events, relations, coverage and the log blockers"
)
```

**Limits.**
- A rate headline that is beyond all earlier changes was not run with a log: the clause that keeps its relations and candidates out is written from contract 4.9 and no test refuses its removal, and a retention headline is not reached by a run yet, so its blocker was tried only from a header edited to say so.
- An event whose scope names two dimensions was not run through the pipeline: its series range is not written and it is read on the total, which only the functions of T26 were tried on; a log of 30 events and a ledger near the limit of 400,000 characters were not run either.
- `experiment_ramp_overlaps` reads "overlaps the onset" as the ramp being in the candidate window (the relation says `in_window`), so a ramp that meets the overlap window but not the candidate window gives no blocker; this reading was not compared with another.
- A relation's onset is searched in the direction of the headline's change and a series range's in the series' own direction (contract 4.3); a series that moved the other way was tried only on the case's Android series, which rose and has no fall.
- Each logged event enters the gates as one that is not read: no condition, rival or fit is read, nothing is offered, and no sentence of the contract that cites a gate can be run on the case yet.
- The order between the range entries of the series that events name and ranges given to the run for another reason (the installs) was not tried, since none exists yet.
- The changes of Step 5 are hand-made and not exhaustive.
