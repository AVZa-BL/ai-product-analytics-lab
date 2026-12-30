import re
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/"
p = P + "sections/T34.tpl.md"
s = open(p, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:80])
    s = s.replace(old, new)


# Why
rep(
    "and `parts_sum_to_total` the rows of a segment column that do not add to the `all` row. Three blockers",
    "and `parts_sum_to_total` the rows of a segment column that do not add to the `all` row, naming a row that a cohort lacks as that. Three blockers",
)
rep(
    "The risk is high because the change reaches seven source files and four tests of earlier tasks, and because",
    "The same task closes a hole in the checks of every table, which is not about retention: a table that stops inside the current window or starts inside the base window passed `rows_complete` and was valued with the days that it lacks read as nobody (a fall of 34.84% printed with every check passed, on a case whose fall is 7.99%), and a retention table that lacked the cohort of a day that is not yet due was valued as if that cohort had 0 installs (6,438 to 3,810, -40.82%, where the whole table gives 4,411, -31.48%). The risk is high because the change reaches seven source files and six tests of earlier tasks, and because",
)
# Files
rep(
    "`analyst-iv-diagnose/tests/test_claims_b.py`\n\n**Depends on.**",
    "`analyst-iv-diagnose/tests/test_claims_b.py`, `analyst-iv-diagnose/tests/test_quality.py`, `analyst-iv-diagnose/tests/test_diagnose.py`\n\n**Depends on.**",
)
# Step 1 counts and rows
rep("`tests/test_retention_pipeline.py` holds 27 tests of 53 rows", "`tests/test_retention_pipeline.py` holds 30 tests of 57 rows")
PARTS = "| `test_the_rows_of_a_segment_column_that_do_not_add_to_the_all_row_fail_parts_sum_to_total` (1 row)"
i = s.index(PARTS)
j = s.index("\n", i)
s = (
    s[: j + 1]
    + "| `test_a_row_that_a_cohort_lacks_fails_parts_sum_to_total_as_a_row_that_is_not_there` (1 row) | A table with one iOS row absent fails with `no row for 2026-11-25 D1 platform=iOS`, and a table with every row of the cohort of 2026-11-29 absent fails with `no row for 2026-11-29 D1 all`. | A cohort that the file lacks reported as a sum that differs, which sends the user to the counts and not to the row that is not there. |\n"
    + s[j + 1 :]
)
PW = "| `test_the_partial_window_of_a_retention_headline_is_the_observability_of_its_cells` (5 rows)"
i = s.index(PW)
j = s.index("\n", i)
s = (
    s[: j + 1]
    + "| `test_a_retention_headline_reads_a_cohort_with_no_row_as_a_cell_that_is_not_there` (2 rows) | On 2026-11-30 a file that lacks every row of the cohort of the 29th fails `partial_window` with the cell of that cohort named as not yet observable; on 2026-12-01 a file that lacks the cohort of the 25th passes it, since a cohort that is due and absent is for the rows check. | A window valued over the six cohorts that are there, with the seventh, which is not yet due, left out as if it were no part of the window; or an absent cohort that is due called not yet observable. |\n"
    + s[j + 1 :]
)
IN = "| `test_installs_without_a_timing_or_without_any_say_that_they_were_not_read` (2 rows)"
i = s.index(IN)
j = s.index("\n", i)
s = (
    s[: j + 1]
    + "| `test_a_cohort_that_is_not_yet_due_and_has_no_row_is_not_0_installs` (1 row) | The file of the all rows without the cohort of the 29th, run on 2026-11-30: `rows_complete` passes, no installs entry is written, the Installs section says that the installs of the scope were not read, and the retention entries hold the size of the base week (6,438) and none of the current week. | A cohort with no row read as 0 installs, which printed 6,438 to 3,810 (-40.82%) in place of a figure that is not known, or a size of 0 written for a window that was not read. |\n"
    + s[j + 1 :]
)
# Step 3 prose: after the sentence on the retention-headline refusal ends. Insert a paragraph before the quality.py block.
rep(
    "\n\n@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py@@",
    "\n\n`rows_complete` also asks every table to reach its windows. A day (for a table of weeks, the week) of the current window or of the base window that lies before the first period of the table or after its last has no row, and the check fails and names the earliest such day with the side it lies on (`no rows for 2026-11-28, which the current window 2026-11-23..2026-11-29 holds, after the last period 2026-11-27`) and counts every one of them. It does so whatever `data_through` says, since that is a claim about when the export was cut and the check reads the rows, so a table that stops short of a window with an honest `data_through` fails as well. A window before the base is not asked for: a table that starts inside it is a shorter history, which the range and the sums already take as one. The arithmetic of `decompose.py` is left as it was, since `prepare` runs it after the checks and a refusal there would turn the failed check into an input error. A retention table is read the same way: a due cohort that has no `all` row at the headline age is a blank cell of the headline's `partial_window` (not yet observable while it is not due, and for the rows check when it is), and a row that a cohort lacks is named by `parts_sum_to_total` as a row that is not there.\n\n@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py@@",
)
# Step 3: earlier tests paragraph
rep(
    "Four tests of earlier tasks change, because the case now holds what it did not.",
    "Six tests of earlier tasks change. Four of them, because the case now holds what it did not.",
)
rep(
    "@@FILE analyst-iv-diagnose/tests/test_claims_b.py@@\n",
    "@@FILE analyst-iv-diagnose/tests/test_claims_b.py@@\n\nThe two others change for the check of a window that the table does not reach, and were written before it and failed against `quality.py` without it (8 of the 13 new rows of `test_quality.py` and both new rows of `test_diagnose.py`). `tests/test_quality.py` of T05 holds 10 tests of 53 rows: the small tables of its test of gaps, repeats and cells are given windows of their own (the 23rd and the 24th of November), since they no longer reach the case's, and it gains two tests: the case's table cut to end inside the current window, to start inside the base window, or to lack its last day fails with the day that it does not reach, each with and without a `data_through` that says the export is whole, while a table that holds exactly the two windows, or the window before the base as well, passes; and a table of weeks that lacks the current week or the base week fails the same way. `tests/test_diagnose.py` of T10 holds 12 tests of 22 rows: its test of a table with holes gains the case with its last two days gone and the case with its first days gone, each a result whose figures are withheld with the blocker that names the first day that the table does not reach, and not a number valued over the days that it holds. Each is quoted whole.\n\n@@FILE analyst-iv-diagnose/tests/test_quality.py@@\n\n@@FILE analyst-iv-diagnose/tests/test_diagnose.py@@\n",
)
# Step 4
rep(
    "@@RUN python -m pytest tests/test_retention_pipeline.py tests/test_computed_table.py tests/test_report_sections.py tests/test_verify_claims.py tests/test_claims_b.py -q@@",
    "@@RUN python -m pytest tests/test_retention_pipeline.py tests/test_computed_table.py tests/test_report_sections.py tests/test_verify_claims.py tests/test_claims_b.py tests/test_quality.py tests/test_diagnose.py -q@@",
)
rep(
    "tests/test_verify_claims.py tests/test_claims_b.py@@\n\nThe rules file adds",
    "tests/test_verify_claims.py tests/test_claims_b.py tests/test_quality.py tests/test_diagnose.py@@\n\nThe rules file adds",
)
# Step 5 prose (the changes) : add a clause
rep(
    "The changes are to the checks that read the table (which state fails and which is not checkable, the age read, a repeated row, a size that changes between ages, the older window of the sums and the rows of it that the file lacks, what a failed sum says it needs),",
    "The changes are to the checks that read the table (which state fails and which is not checkable, the age read, a repeated row, a size that changes between ages, the older window of the sums and the rows of it that the file lacks, what a failed sum says it needs, a cohort with no row read as a cell that is not there), to the check of the windows that a table must reach (the days outside the first and last period, the two windows, the side named, the count, a table of weeks, the size of a window that is not said),",
)
# Step 6 git add
rep(
    "analyst-iv-diagnose/tests/test_claims_b.py &&\n  git commit",
    "analyst-iv-diagnose/tests/test_claims_b.py analyst-iv-diagnose/tests/test_quality.py analyst-iv-diagnose/tests/test_diagnose.py &&\n  git commit",
)
# Limits
rep(
    "Nothing earlier is checked, and the check of the rows of a table (`rows_complete`) reads only the current and base windows, so a hole in the window before the base is neither refused nor counted.",
    "Nothing earlier is checked, and the check of the rows of a table (`rows_complete`) reads only the current and base windows, so a hole in the window before the base is neither refused nor counted, and a table that starts inside it is not refused.",
)
rep(
    "- The changes of Step 5 are hand-made and not exhaustive.",
    "- The contract's words for `rows_complete` (no missing period between the first and the last) say nothing of a window that the table does not reach, nor of a cohort that has no row. The plan fails the first, since a window is valued only when the table holds all its days, and reads the second as a size that is not known, never as 0: both are the plan's reading, and a table that holds a window in part may be meant to be valued on the days it holds.\n- Only the check refuses a window that a table does not reach: `decompose.py` still divides by the days of the window, so a caller that skips the checks would value the days that it holds, and a run with a failed check computes the figures that it then withholds.\n- On a table of weeks the check asks for the week of each window and no more; a window that is not one ISO week is left to the arithmetic, which refuses it in words.\n- The changes of Step 5 are hand-made and not exhaustive.",
)
open(p, "w", encoding="utf-8").write(s)
print("ok")
