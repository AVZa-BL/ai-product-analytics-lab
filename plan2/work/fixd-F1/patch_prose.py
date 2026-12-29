import re
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
import secpatch as sp

S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/"
R = sp.replace_text


def drop_line(section, prefix):
    text = open(section, encoding="utf-8").read()
    lines = text.split("\n")
    hit = [i for i, line in enumerate(lines) if line.startswith(prefix)]
    assert len(hit) == 1, (section, prefix, len(hit))
    del lines[hit[0]]
    open(section, "w", encoding="utf-8").write("\n".join(lines))


# T04
t = S + "T04.md"
R(t, "the three windows of a run (the current window, the base, which is the current window shifted back 7 days, and the window before the base, shifted back 7 days again); the days of a window by weekday; and the earlier windows, newest first, that make the history of a run. `header.py`",
     "and the three windows of a run (the current window, the base, which is the current window shifted back 7 days, and the window before the base, shifted back 7 days again). `header.py`")
R(t, "`periods.py` holds the grammar of a date, an ISO week and a range; and the three windows", "`periods.py` holds the grammar of a date, an ISO week and a range, and the three windows")
R(t, "The two files hold 32 tests and 184 rows", "The two files hold 30 tests and 179 rows")
drop_line(t, "| `test_weekday_counts_start_on_monday` (3 rows)")
drop_line(t, "| `test_earlier_windows_step_back_a_week_each_newest_first` (2 rows)")
R(t, "they are tested through the grammar of a period, the `as_of` rows, the windows and the earlier windows, and a change to either",
     "they are tested through the grammar of a period, the `as_of` rows and the windows, and a change to either")

# T07
R(S + "T07.md", "`label_of` takes the windows and does not read them (the words of a window are the same for every pair of dates), and it cannot know that a movement is a rate",
               "`label_of` cannot know that a movement is a rate")

# T15
t = S + "T15.md"
R(t, "(the four predictions, the four fit states, the five product tests,", "(the four predictions, the five product tests,")
R(t, "The two files hold 16 tests and 57 rows", "The two files hold 16 tests and 56 rows")
R(t, "`test_the_closed_lists_hold_their_words_in_their_order` (8 rows) | The six cause kinds, the six rows of the cause table in their order, the four predictions, the four fit states (`fits`, `same sign, size not read`, `does_not_fit`, `cannot_say`), the five product tests",
     "`test_the_closed_lists_hold_their_words_in_their_order` (7 rows) | The six cause kinds, the six rows of the cause table in their order, the four predictions, the five product tests")
R(t, "| A word, a state or a phrase lost (the pause word `halted`, the instrumentation word `bots`, the phrase about installs, the cause kind `other_external`, the prediction `none`, the state `same sign, size not read`, the product test `experiment`), a seventh row of the table. |",
     "| A word or a phrase lost (the pause word `halted`, the instrumentation word `bots`, the phrase about installs, the cause kind `other_external`, the prediction `none`, the product test `experiment`), a seventh row of the table. |")

# T22 and its template: the same two sentences
for t in (S + "T22.md", S + "T22.tpl.md"):
    R(t, " `KIND_RULES`, the typed fields that each kind may fill, is carried as the module's layout names it and nothing in this task reads it.", "")
    R(t, "and the typed fields that `KIND_RULES` lists are read by no check built so far.", "and the typed fields that each kind may fill are read by no check built so far.")

# T28 and its template: the Guards cell
for t in (S + "T28.md", S + "T28.tpl.md"):
    R(t, "its final form (line 7 as discharged by a recommendation), the state of each of the seven conditions and the seven condition texts. |",
         "its final form (line 7 as discharged by a recommendation) and the state of each of the seven conditions. |")

# T26 template
t = S + "T26.tpl.md"
R(t, "`tests/test_events.py` 15 tests of 41 rows", "`tests/test_events.py` 14 tests of 37 rows")
R(t, "`scope_moved`, the overlaps and those in scope, and the evidence level (1 for ev5 alone). ev5 is in the window", "`scope_moved`, and the overlaps and those in scope. ev5 is in the window")
R(t, "an overlap that counts the event itself, an event with no onset given timing, or a level that does not need both conditions. |", "an overlap that counts the event itself, or an event with no onset given timing. |")
drop_line(t, "| `test_the_evidence_level_is_1_only_when_the_event_is_in_the_window_and_its_scope_moved` (4 rows)")
R(t, "and the gates that read the evidence level are not shown to work from a run.", "and the gates that read the relations are not shown to work from a run.")
print("done")
