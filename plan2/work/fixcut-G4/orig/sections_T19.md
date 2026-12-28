## Task T19 — Check 2: figures and quotations (D2 to D4)

**Why.** Every number, date and period token that a sentence of the report writes must be one that a cited entry holds, and nothing else in the pipeline reads a number: the model can write any figure into any sentence and the report prints it, so Check 2 is the one place where a wrong number, a direction word turned against the sign of the entry (`rose` for a fall), a hedge added or dropped, or a quotation of the brief that stands where only the premise may quote is refused (contract 8.2: D2 figure, D3 quote exemption, D4 hedge; design 8). D2 takes every figure that the number matcher finds in a sentence and sets it against the figures of the cited entries at the rounding the sentence states, after the names that the cited entries hold (a metric, a segment value, an event such as `iOS 3.4`) and the period tokens (`2026-W48`, `2026-11-16..2026-11-22`) are taken out and checked on their own; an unsigned figure after a direction word is read as a magnitude of that direction; `A to B pp` writes one unit for both ends; a describing sentence of `what_moved`, `range` and `where` must write at least one figure or date that a cited entry holds; and a quantity written in words (`Two data checks could not be run`) is refused whatever it counts (contract 8.7, row S7). D3 lets a parsed entry (a brief paragraph, a header line) be cited by a `premise` sentence only, and exempts from D2, in a premise sentence, a verbatim quotation of a cited brief paragraph. D4 asks that a figure carry the hedge of the figure it quotes, no more and no less. The number matcher is slice 1's `figures.py` with the three edits of design 3: the eight experiment nouns (arms, variants, groups, reviews, checks, rules, comparisons and sided) and the `95% interval` alternative no longer hide a number, and `one` or `two` before one of 21 counted nouns of the run is a quantity in words. The risk is high: a number that no entry holds, or a quotation read as a claim or a claim passed as a quotation, is what a reader of the report would act on, so the tests are the matcher's own tables of how a number is written and when it matches, one row for each way that a faithful sentence is made wrong, a row for each direction word, period token, name, interval and age, the entries of the case's ledger quoted one by one, and the contract's own example sentences (design 11).

**Files.**
- Create: `analyst-iv-diagnose/tests/test_figures.py`, `analyst-iv-diagnose/tests/test_verify_figures.py`, `analyst-iv-diagnose/tests/data/rules/figures.json`
- Derived from slice 1's plan tree, each quoted whole with its origin in its first lines: `analyst-iv-diagnose/src/analyst_iv_diagnose/figures.py` keeps every definition of slice 1's `figures.py` as written there but four, adapts four (`_EXEMPT`, `_PARTS`, `_SPELLED` and the docstring of `spelled_quantities`) and adds one (`_COUNTED`); `analyst-iv-diagnose/src/analyst_iv_diagnose/verify_figures.py` keeps thirteen definitions of slice 1's `verify_figures.py` as written there (`_NAMED`, `MAX_FIGURES`, `_LEVEL`, `Source`, `Held`, `Refusal`, `Keyed`, `_ABOUT`, `_UNIT_ADVICE`, `_same_hedge`, `_written`, `_listed` and `_way`), adapts two (`_near_miss`, which gives the advice for a sign, and `check_figures`, which has the codes D2, D3 and D4, the phrase that opens each message, no arms and no test of a hypothesis), leaves out two (`_ARM_PLACE` and `_arms_with_digits`, since a diagnosis has no arms) and adds nineteen (see the first lines of the file in Step 3)
- Derived test files carry no header: of the 443 rows of slice 1's `test_figures.py`, 403 stay as written, 33 keep their data and run through a changed body (the number word is put in `f"{word} sided"`), 6 change their data (the row that hid the 95% of an interval, the row of a sign word before a name, the row of `a dozen` and the three rows that counted the parts of a test) and 1 goes (the row that showed that only an interval at 95% was exempt, which no interval is now), and 29 rows are new (471 in all); of the 241 rows of slice 1's `test_verify_figures.py`, 202 stay as written, 7 keep their data and run through a changed body (they count the lines of a sentence and write them in the new form, with the phrase that opens each message), 1 changes its data (the missing minus sign) and 31 go (the 15 rows that counted the parts of a test, the 5 rows of arm names and the one of a test of a hypothesis, the 8 rows of arm names made of digits, the test of fifty figures in a test of a hypothesis and the test that read the ledger of a Referee run), and 88 rows are new (298 in all)
- Modify: nothing

**Depends on.** T17, T18. From T17, `quotes.py` (`quote_in` and `MIN_QUOTE_CHARS`, with which D3 takes a verbatim quotation of a cited brief paragraph out of a premise sentence); from T18, the rule-row harness (`tests/rules_harness.py` and `tests/test_rules.py`, which run each row of `tests/data/rules/figures.json` through every check that exists, this one included). Through them T16 (`draft.py`: `Sentence`, `DraftReport`, `ClosedSets`, `SECTIONS`, `MAX_PROBLEM_LINES` and `more_lines`), T04 (`problems.py`: `Problem`), T03 (`locations.py`: `make`, `family_of` and `parse`) and T02 (`ledger.py`: `Entry`, `Fact`, `Ledger` and `build_ledger`; `vocab.py`: `Unit`). Nothing here imports `analyst_iv`.

### Step 1 — write the failing tests

The two files hold 35 tests and 769 rows (a row is one case of a parametrized test, and a test with no parameters is one row): 17 tests of 471 rows for the number matcher and 18 tests of 298 rows for Check 2. The tests of the matcher are slice 1's with the changes named under Files. The tests of Check 2 build each sentence by hand and check it against small ledgers written the way the readers and the computed families write their entries: the first is the ledger of the matcher's cases (a brief paragraph, hedged cells, the players of two arms, a date and an instant), the second is 18 entries typed in the form of the families of the case (a movement, a split, a window, an event, a retention interval, the brief and its header), because the entries of the change log and of the retention table that some rows need are written by later tasks. In the tables each row is a faithful sentence and the one edit that makes it wrong, and the faithful sentence must pass, so that a row cannot fail for another reason. A message starts with the phrase that names its fault (`figure`, `direction`, `period token`, `no figure`, `spelled quantity`, `parsed entry outside the premise` and `hedge`), which the rows of the rules assert through `D2 figure`, `D4 hedge` and the like. The 15 rows of `figures.json` are the contract's own sentences: the Pass and the Fail of D2 for a direction word, a period token, a name of digits only between backticks, a registered list and a sentence with no figure, the first Pass and the Fail of D3, the Pass and the Fail of D4, and the battery row S7. Nothing here needs the network, a key or a model.

| Test | Guards | Missed without it |
| --- | --- | --- |
| `test_scan_reads_each_number_as_it_is_written` (45 rows) | The figures that `scan` finds in a text, each as written: a dash of any kind or the word minus or negative before the digits is a minus, 4.20 has two decimals, percent and points, money, thousands, a scientific figure is one figure, a fraction is its quotient, a unit makes a figure of `x99%`; no figure from a ledger id, a rule id, an ISO date, a version or `7-day`; and two of the three edits of design 3: the `95%` before `interval` or `confidence` is a figure, a count of one of the eight nouns of a test (`2 arms` to `8 rules`) is a figure, and a sign word before a name stays a plain word. | A number read at another value, sign or decimals; the digits of an id or a date read as a figure; the 95% of an interval or the 3 of `3 arms` hidden from D2 by the exemptions of slice 1. |
| `test_a_long_run_of_one_mark_is_read_in_a_moment` (5 rows) | A line of 200,000 underscores, asterisks, capital letters or digits after a letter, inside a sentence, is read by `scan`, `spelled_quantities`, `scan_dates` and `readings` in under five seconds of processor time, and the figure before it is still found. | A pattern that scans on from each character, which took minutes on one long line of a brief that is read whole, so that a brief could stall a run. |
| `test_a_character_is_blank_when_it_draws_as_nothing_or_as_a_blank` (36 rows) | `is_blank` is true at both ends of every range of the code points that draw as nothing, for the Braille blank and for one format character outside the ranges, and false for a letter, a digit, a space, a no-break space, an accent and a hyphen. | A character that hides a digit from the scan (a zero-width space inside `4.60%`) taken for text, or a letter or a space taken for a blank. |
| `test_a_text_has_a_second_reading_only_when_it_holds_a_blank_character` (7 rows) | `readings` gives one reading for a text with no blank character and two (the character read as nothing and as a space) for a text that holds one or a reference to one; an accent and a reference that is no character give one. | A figure that is wrong in one of the two readings passing because only one was read, or two readings of every text for nothing. |
| `test_a_character_reference_is_written_out_however_many_digits_it_has` (5 rows) | `unescaped` writes out `&amp;`, `&quot;`, decimal and hexadecimal references, a reference of 5,000 digits (a reference to no character, written U+FFFD) and zeros in front of a small number. | A brief or a text with one long reference stopping the run in the library's decoder, or a reference that hides a digit left unread. |
| `test_digits_that_are_no_number_are_kept_whole_and_match_nothing` (8 rows) | A dotted chain that is no version (`1.234.567`) and digits joined by underscores that are no groups of three (`400_0000`, `400__000`, `1_23`) are one figure that cannot be compared. | A chain read as two numbers, so that one digit of it can be changed and the other still match. |
| `test_a_sentence_figure_matches_an_entry_only_at_the_rounding_it_states` (77 rows) | `agrees`: a figure matches a figure of an entry in sign and unit and at the decimals it states, and never at more decimals than the entry has (35.4% matches the fraction 0.354, 35.40% does not), points are not percent, thousands separators and money are read, a minus is part of the match. | `4.7%` passing for 4.60%, a percent for points, a figure more exact than the data. |
| `test_a_date_is_held_by_its_day_and_an_instant_by_its_moment` (20 rows) | A date matches an entry that writes it, an instant of that day included; an instant matches the same moment written in another offset (`+02:00`, `-0400`, `+05:30`), with fractions of a second to six places and a full-width digit; not another day, another moment, or a date for an instant. | A date taken for another day, or an instant of another offset for another moment. |
| `test_an_entry_is_quoted_as_its_value_or_as_the_figures_of_its_text` (2 rows) | An entry that has a value is its number with its unit and the decimals its text writes; one with none (a paragraph) is the figures of its text, each with its hedge. | A paragraph quoted as one number, or a computed entry read again from its text. |
| `test_a_cell_is_read_as_one_number_or_kept_as_text` (17 rows) | `read_figure` reads `4.20%`, `24,310`, `$1,234.50`, a true minus, `.5`, `5 %`, `about 5%` and `<0.001`; it keeps as text `NaN`, `1_000`, `1e3`, a date, full-width digits, `1.`, a number of 401 digits and a sentence that holds figures. | A cell read as a number that `float` reads and a table does not mean (`NaN`, `1e3`), or a number kept as text. |
| `test_a_cell_in_a_number_format_this_tool_does_not_read_is_refused` (19 rows) | `1,5`, `4,20%`, `1 021`, `1.234,56`, `24'310`, `(5)` and `5-` raise `NumberFormatError`, which names the cell; a chain of groups that looks like a date or a version (`30.11.2026`, `1.2.3`, `1,2,3`) says so and how to write it. | A decimal comma read as a thousands separator (`1,5` as 15), or a date or a version read as a number. |
| `test_each_word_that_hedges_a_number_is_seen` (103 rows) | Each word or sign that hedges a figure, before or after it, is its hedge: about, roughly, approximately, around, circa, nearly, almost, over, under, less than, at least, up to, `or so`, `give or take`, `~`, `±`, `between`, a comparator (`p < 0.001`, `>=`), a comparator in words (`exceeds`, `in excess of`, `or more`, `and below`); emphasis marks, quotes, brackets, a comma, an article or a currency code between the hedge and its figure are skipped; words that only look like hedges (`about every 5%`, `recover 5%`, `we care about it`) are none. | A hedge word that D4 does not see, so that `5%` stands for `about 5%`, or a plain sentence taken for a hedged one. |
| `test_a_hedge_belongs_to_the_figure_it_stands_next_to` (18 rows) | In `from 4.2% to about 4.6%` only the second figure is hedged; `between 4% and 5%` and `4-5%` (with a hyphen, an en dash, an em dash, a figure dash or spaces, in emphasis marks or in brackets) hedge both ends as a range. | A hedge given to the figure beside the one it belongs to, or a range read as two exact figures. |
| `test_every_number_word_is_listed_before_percent_and_from_three_up_alone` (33 rows) | For each of the 33 number words, `a <word> percent lift` is a quantity in words; alone (`<word> sided`) it is one from three up, and `zero`, `one` and `two` are plain prose. | `ten percent` unlisted and so unchecked by D2, or `two sided` refused as prose. |
| `test_a_quantity_written_in_words_is_listed_and_a_count_of_things_is_not` (48 rows) | `spelled_quantities` lists a percent or a multiple (`ten per cent`, `three times as many`, `twenty-five percent`, `a tenfold increase`, `doubled`), a fraction, a ratio, a count from three up (`a dozen`, `hundreds of`) and, since design 3, `three arms`, `nine comparisons` and `a third variant`; it leaves out the size after digits (`1.2 million`) and an ordinal (`the third week`). | A quantity in words passing D2 as prose, or an ordinal or a size refused as one. |
| `test_one_or_two_before_a_noun_of_the_run_is_a_quantity_in_words_and_digits_are_a_figure` (21 rows) | For each of the 21 counted nouns (check, event, segment, cohort, day, week, install, player, platform, source, change, look, dimension, metric, country, cell, age, step, cut, blocker and sentence), `Two <plural> moved` and `one <noun> moved` are quantities in words and `2 <plural> moved` is the figure 2. | A counted noun left off the list, so that `two checks` passes D2 as prose (the row S7). |
| `test_one_and_two_read_two_words_ahead_for_a_noun_of_the_run_and_not_further` (7 rows) | `Two data checks` (one word between) and `One other listed event` (two words) are listed; `one other very late event` (three words) is not; nor are `Two windows` (a comparison has two), `one hypothesis`, `one of 6 listed events` and `someone cut the sample`. | A gap that grows to catch prose, `one` inside a longer word, or a window counted as a thing of the run. |
| `test_D2_a_number_must_equal_a_cited_entry_at_the_stated_rounding` (44 rows) | Each row is a faithful sentence and one edit: a number of an entry that the sentence does not cite (the entry is named in the advice), a cited entry with no figure, a hedged entry restated more precisely, the unit, the percent sign, the currency sign or the minus sign missing or added, points in brackets, a count quoted from `5-point` or `11 pts`, digits joined by underscores that are no groups of three, a size word that multiplies the number, a minus written as a word, an instant or a day other than the entry holds, the date of an entry that is not cited, the 3 of a count of the parts of a test (a figure again), a lone `1,5` (no decimal comma is read), a percent that may be the registered alpha or the confidence level, and a quantity in words; every wrong number of a sentence has a line of its own, and a message names four figures and counts the rest (`and 2 more`). | A wrong number passing, advice that points at the wrong entry or none, or a figure of a test hidden. |
| `test_D4_a_figure_carries_the_hedge_of_the_entry_it_quotes` (14 rows) | The hedge of an entry dropped, and a hedge or a comparator word on a number that the entry states exactly, are refused with `hedge`; `nearly` for `about` is another claim; the hedge of each figure of a paragraph counts, also when it is written through emphasis and when the two readings of a blank character write it differently; a range written with bold marks, in brackets or after a percent sign keeps its hedge at both ends; an interval written with a dash or `between` is told to write it as `from A to B` or `A and B`. | A hedge dropped or added without a line, or a range whose second end is read as exact. |
| `test_honest_sentences_pass` (21 rows) | Sentences that quote the entries faithfully have no problem: an exact figure where one cited entry is exact and a hedged one where one is hedged (a figure that equals several cited figures passes when one of them has its hedge), `approximately`, `approx.`, `roughly`, `around`, `circa`, `~` and `almost` for `about`, an instant in another offset, the day of an instant, two dates of one entry, a hedge written through emphasis, a minus written as a word on a loss, an emoji with a variation selector and a joiner, a sign word before a name that is no figure, a range written without the marks of the entry, and `in` before the unit. | A rule that refuses a faithful sentence, which a repair loop could never mend. |
| `test_D2_a_character_that_draws_as_nothing_is_read_as_nothing_and_as_a_space` (126 rows) | Each of 18 blank characters put in 7 places of a sentence is read both ways, as nothing and as a space, and a wrong figure is refused in either reading; a right sentence passes where both readings are right (in place of the space before a number, between the digits and their unit, after the number) and is refused where the two readings are two numbers (inside the digits, inside a unit word, between a sign or a sign word and the digits). | `4.60%` with a zero-width space inside read as two numbers that both fail, or as one number that hides a wrong digit. |
| `test_every_problem_names_its_sentence_in_order_and_can_be_repaired` (1 row) | Of three sentences (a wrong number, an honest one, a wrong hedge) the problems are `D2` for `S1` and `D4` for `S3`, in that order, and each can be sent back to the model. | A problem with no sentence named, problems out of order, or one the repair loop cannot return. |
| `test_every_number_of_the_case_can_be_quoted_and_a_changed_one_cannot` (1 row) | Each entry of the case's ledger that has a value is quoted as the family prints it (and as a percent, or in points, where its unit says so) with no problem, and with one digit changed it gets exactly one `figure` line. | A number of the case that the verifier cannot match, or a change of one digit that passes. |
| `test_D2_reads_the_first_fifty_figures_of_a_sentence_and_says_once_that_there_are_more` (1 row) | A sentence of 50 figures is read whole; one of 51 says `a sentence states at most 50 figures; split it` and reads 50, not 51, and a wrong 51st figure is not said; for 51 wrong figures that line comes first, ahead of the lines of the wrong figures, 21 lines in all (the cap of 20 and the line that counts the rest). | A sentence of thousands of figures set against an entry of thousands, which takes minutes. |
| `test_the_figures_and_dates_of_an_entry_are_read_once_for_a_check_however_many_are_wrong` (1 row) | With 300 entries and a sentence of 18 wrong figures and two wrong dates, each entry is read once by `scan` and `scan_dates` for the whole check, and the advice names the entry that holds a wrong figure or date. | 6,000 reads in place of 300 for the advice of one sentence. |
| `test_D2_says_how_many_it_left_out_only_when_it_did_leave_some_out` (4 rows) | 19, 20 and 21 wrong numbers give 19, 20 and 21 lines and 40 give 21, the last ending `and 20 more (not listed; mend the ones above first)`. | A list cut at the wrong line, or a count of the rest missing or said when nothing was left out. |
| `test_D2_an_unsigned_figure_after_a_direction_word_is_a_magnitude_of_that_direction` (31 rows) | `fell`, `dropped`, `lost`, `down` and `fell by` over -7.99, and `rose`, `gained`, `up` and `rose by` over 2.08, pass; the opposite word is refused with `direction`, naming the word, the figure and the sign of the entry; `below` and `above` read the figure before them, and before a figure they are also a hedge; a hedge after `by` is the figure's; a signed figure is compared as written; a word that only ends in a direction word (`markdown`) is none. | `rose 7.99%` passing for a fall, or a plain figure refused because a word stands before it. |
| `test_D2_a_week_a_range_and_a_date_are_taken_out_and_must_be_written_by_a_cited_entry` (7 rows) | `2026-w48` (in any case) and `2026-11-16..2026-11-22` pass when a cited entry writes them; a week or a range that no cited entry writes is refused as a `period token` (naming the entry that does, when the sentence does not cite it), and so is a date that no cited entry holds. | A window named in a sentence that cites no window, or `2026-W49` for a week that no entry names. |
| `test_D2_the_names_that_a_cited_entry_holds_are_taken_out_and_the_others_are_figures` (13 rows) | The name of an event (`iOS 3.4`), a metric and a segment value of a cited entry are no figure, ignoring case, but only whole (`iOS 3.41` and `biOS 3.4` are figures); the 3 and the id of an event are no figure of its description; a name of digits only is no figure between backticks and is one without them, and only for the entry that holds it. | The 4 of `iOS 3.4` read as a figure and the sentence refused, or a bare `2` passing as a name. |
| `test_D2_the_unit_written_once_after_the_second_end_of_an_interval_is_the_unit_of_both` (3 rows) | `-3.92 to -0.24 pp` passes against two entries in points; `-3.92 to -0.24%` is refused at both ends, since the entries are points; `-3.92 pp to -0.24%` is refused once, as a different unit at each end. | A unit written once read as the unit of one end, or two units refused twice. |
| `test_D2_an_age_written_D_n_is_no_figure_and_day_1_is_the_figure_1` (6 rows) | `D1` and `Wk2` are no figure; `1-day` is left to D19; `Day 1` and `Day-1` are the figure 1 and are refused against the points entry; a metric `Day 1 retention` that a cited entry holds is a name. | The digit of an age read as a figure and refused for a faithful sentence, or `Day 1` hiding a wrong figure. |
| `test_D3_parsed_entries_may_be_cited_by_a_premise_sentence_only` (1 row) | A premise sentence may cite a brief paragraph; in `what_moved`, `range`, `where`, `coincides` and `conclusions` the same cite says `parsed entry outside the premise` and the quotation is read, so that its direction word is refused too; a header line is refused the same way and a list of three parsed entries is named in one line. | A brief paragraph standing in the body of the report as if the data held it. |
| `test_D3_a_verbatim_quotation_of_a_cited_brief_paragraph_is_not_read_in_the_premise` (8 rows) | A quotation of at least `MIN_QUOTE_CHARS` characters that is verbatim (curly marks, case and spacing are no difference) is not read; the same words with no marks are read; a changed quotation, one under eight characters (spaces inside the marks not counted), and a quotation of a paragraph that the sentence does not cite are read, while one of exactly eight characters is not. | A quotation that is read as a claim, or a claim that passes as a quotation. |
| `test_D2_a_sentence_of_what_moved_range_and_where_writes_a_figure_or_date_a_cited_entry_holds` (15 rows) | A describing or accounting sentence of `what_moved`, `range` or `where` with no figure or date that a cited entry holds says `no figure`; one with a figure, a period or a date passes; another section or kind needs none; a figure of the wrong direction or hedge counts as held; the enumeration `S is the only platform that fell` and `cannot be judged: history too short` need none; a wrong number holds nothing. | A sentence that cites an entry and quotes none of it, or a second line said for a figure that is already refused. |
| `test_D2_a_quantity_in_words_is_refused_whatever_it_counts` (1 row) | `Two data checks could not be run` says `spelled quantity`; `one hypothesis` passes; `one of 6 listed events` still says `figure` for the 6. | A count written in words that no entry can check (the row S7). |

<!-- file: analyst-iv-diagnose/tests/data/rules/figures.json -->
```json
[
  {
    "id": "D2-direction",
    "ok": true,
    "why": "",
    "section": "what_moved",
    "kind": "describes",
    "text": "Daily active players fell 7.99% from 5,688.7 to 5,234.4.",
    "cites": [
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\"",
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"base\"",
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"current\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "all",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D2-direction",
    "ok": false,
    "why": "D2 direction",
    "section": "what_moved",
    "kind": "describes",
    "text": "Daily active players rose 7.99% from 5,688.7 to 5,234.4.",
    "cites": [
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\"",
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"base\"",
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"current\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "all",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D2-period",
    "ok": true,
    "why": "",
    "section": "what_moved",
    "kind": "describes",
    "text": "In 2026-W48 mean daily active players were 5,234.4.",
    "cites": [
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"current\"",
      "window|win=\"W1\"|stat=\"dates\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "all",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D2-period",
    "ok": false,
    "why": "D2 period token",
    "section": "what_moved",
    "kind": "describes",
    "text": "In 2026-W48 mean daily active players were 5,234.4.",
    "cites": [
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"current\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "all",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D2-digit",
    "ok": true,
    "why": "",
    "section": "where",
    "kind": "describes",
    "text": "Tier `2` fell 3.10%.",
    "cites": [
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"tier\"|seg=\"tier=2\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "tier=2",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "tier",
    "others": null,
    "prior": []
  },
  {
    "id": "D2-digit",
    "ok": false,
    "why": "D2 figure",
    "section": "where",
    "kind": "describes",
    "text": "Tier 2 fell 3.10%.",
    "cites": [
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"tier\"|seg=\"tier=2\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "tier=2",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "tier",
    "others": null,
    "prior": []
  },
  {
    "id": "D2-lists",
    "ok": true,
    "why": "",
    "section": "recommendations",
    "kind": "describes",
    "text": "The registered shares to hold out are 5%, 10% and 20%.",
    "cites": [
      "parameters|name=\"share_percent\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "none",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "provide_data",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D2-lists",
    "ok": false,
    "why": "D2 figure",
    "section": "recommendations",
    "kind": "describes",
    "text": "The registered shares to hold out are 5, 10 and 20.",
    "cites": [
      "parameters|name=\"share_percent\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "none",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "provide_data",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D2-figure",
    "ok": true,
    "why": "",
    "section": "where",
    "kind": "describes",
    "text": "iOS fell 12.07%.",
    "cites": [
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D2-figure",
    "ok": false,
    "why": "D2 no figure",
    "section": "where",
    "kind": "describes",
    "text": "Android stays about where it was.",
    "cites": [
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=Android\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=Android",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D3",
    "ok": true,
    "why": "",
    "section": "premise",
    "kind": "describes",
    "text": "The brief says \"fell 8% week over week\"; the computed change is -7.99%, which agrees with the brief's 8% at its rounding.",
    "cites": [
      "paragraph 2",
      "premise|stat=\"size_agrees\"",
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "all",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D3",
    "ok": false,
    "why": "D3 parsed entry outside the premise",
    "section": "what_moved",
    "kind": "describes",
    "text": "Daily active players fell 8% week over week.",
    "cites": [
      "paragraph 2"
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "none",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D4",
    "ok": true,
    "why": "",
    "section": "what_moved",
    "kind": "describes",
    "text": "Daily active players fell 7.99%.",
    "cites": [
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "all",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D4",
    "ok": false,
    "why": "D4 hedge",
    "section": "what_moved",
    "kind": "describes",
    "text": "Daily active players fell about 8%.",
    "cites": [
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "all",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "S7",
    "ok": false,
    "why": "D2 spelled quantity",
    "section": "what_moved",
    "kind": "describes",
    "text": "Two data checks could not be run: late-arriving data and a change in the definition of the metric between the windows.",
    "cites": [
      "check|name=\"late_arriving_data\"|stat=\"state\"",
      "check|name=\"definition_or_tracking_change\"|stat=\"state\""
    ],
    "metric": "none",
    "windows": "none",
    "segment": "none",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": [],
    "battery": "S7"
  }
]
```

<!-- file: analyst-iv-diagnose/tests/test_figures.py -->
```python
"""Does the number matcher read a number the way it was written, and see every wording that makes
one approximate?

D2 compares the numbers of a sentence with the entries it cites, and D4 refuses approximate
wording on an exact entry, so a number read wrongly here is a wrong number in a report and a
wording missed here is a hedge that passes. Each row of a table below is one way to get that wrong.
"""

import math
import time
import unicodedata

import pytest

from analyst_iv_diagnose.figures import (
    NumberFormatError,
    agrees,
    entry_figures,
    is_blank,
    read_figure,
    readings,
    scan,
    scan_dates,
    spelled_quantities,
    unescaped,
)
from tests.blanks import BLANK_CHARACTERS, BRAILLE_BLANK, RANGES

MINUS = "\N{MINUS SIGN}"  # the minus sign that spreadsheets and models write
ZERO_WIDTH = "\N{ZERO WIDTH SPACE}"
# Characters that read as a minus, and that a reader sees as one.
MINUS_SIGNS = (
    "\N{HEAVY MINUS SIGN}",
    "\N{MODIFIER LETTER MINUS SIGN}",
    "\N{HYPHEN BULLET}",
    "\N{TWO-EM DASH}",
    "\N{DOT MINUS}",
    "\N{SET MINUS}",
)
# Blocks of digits that carry a digit value and no decimal value, with the name of each block.
DIGIT_BLOCKS = (
    "DINGBAT NEGATIVE CIRCLED",
    "DINGBAT CIRCLED SANS-SERIF",
    "DINGBAT NEGATIVE CIRCLED SANS-SERIF",
    "DOUBLE CIRCLED",
)


def nine_eight_seven(block: str) -> str:
    """987 written with the digits of one block."""
    return "".join(
        unicodedata.lookup(f"{block} DIGIT {name}") for name in ("NINE", "EIGHT", "SEVEN")
    )


def seen(text: str) -> list[tuple]:
    """What scan returns, as rows of (text, value, decimals, unit)."""
    return [(f.text, f.value, f.decimals, f.unit) for f in scan(text)]


def hedges_of(text: str) -> tuple[str, ...]:
    """The distinct hedge words that scan attaches to the figures of a text, in order."""
    return tuple(dict.fromkeys(f.hedge for f in scan(text) if f.hedge is not None))


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # sign, unit and decimals are kept as written
        pytest.param(
            f"+3.2%, -3.2% and {MINUS}3.2%",
            [
                ("+3.2%", 3.2, 1, "percent"),
                ("-3.2%", -3.2, 1, "percent"),
                (f"{MINUS}3.2%", -3.2, 1, "percent"),
            ],
            id="signs",
        ),
        pytest.param(
            "4.20 percent, 4.20 per cent, 2.27 pp, 2.27pp, 2.27 percentage points",
            [
                ("4.20 percent", 4.2, 2, "percent"),
                ("4.20 per cent", 4.2, 2, "percent"),
                ("2.27 pp", 2.27, 2, "pp"),
                ("2.27pp", 2.27, 2, "pp"),
                ("2.27 percentage points", 2.27, 2, "pp"),
            ],
            id="percent-and-points-keep-the-zero",
        ),
        pytest.param(
            "$1,234.50, 0.71 USD, 3 EUR, 4 GBP, €5, £2",
            [
                ("$1,234.50", 1234.5, 2, "money"),
                ("0.71 USD", 0.71, 2, "money"),
                ("3 EUR", 3.0, 0, "money"),
                ("4 GBP", 4.0, 0, "money"),
                ("€5", 5.0, 0, "money"),
                ("£2", 2.0, 0, "money"),
            ],
            id="money",
        ),
        pytest.param(
            "2,824 of 3,974",
            [("2,824", 2824.0, 0, None), ("3,974", 3974.0, 0, None)],
            id="thousands",
        ),
        pytest.param(
            "p = 6.72961e-10 or 2.5E+3",
            [("6.72961e-10", 6.72961e-10, 5, None), ("2.5E+3", 2500.0, 1, None)],
            id="scientific-is-one-figure",
        ),
        pytest.param(
            ".5 and 5.",
            [(".5", 0.5, 1, None), ("5", 5.0, 0, None)],
            id="bare-decimal-and-full-stop",
        ),
        pytest.param(
            "1/3, a \N{VULGAR FRACTION ONE HALF}, 1/0",
            [
                ("1/3", 1 / 3, 16, None),
                ("1\N{FRACTION SLASH}2", 0.5, 1, None),
                ("1", 1.0, 0, None),
                ("0", 0.0, 0, None),
            ],
            id="fractions-are-the-quotient",
        ),
        pytest.param(
            "21 days at 5%",
            [("21", 21.0, 0, None), ("5%", 5.0, 0, "percent")],
            id="days-and-percent-are-claims",
        ),
        # what is not a claim about the data
        pytest.param("E12 and E7 rose 2.3% (E7)", [("2.3%", 2.3, 1, "percent")], id="ledger-ids"),
        pytest.param("RES-001, DES-003", [], id="rule-ids"),
        pytest.param(
            "on 2026-11-27, at 2026-05-20T00:00:00Z and at 2026-04-11 00:02:25+00",
            [],
            id="iso-dates",
        ),
        pytest.param("Referee 0.1.0 and v2.0", [], id="versions"),
        pytest.param(
            "\N{DIGIT NINE FULL STOP}\N{DIGIT EIGHT FULL STOP}\N{DIGIT SEVEN FULL STOP}",
            [],
            id="digits-with-full-stops-read-as-a-version-and-are-no-number",
        ),
        pytest.param("a 7-day, 3-week, 24-hour, 6-month or 2-year window", [], id="durations"),
        pytest.param(
            "the 95% interval, a 95% confidence interval, a 95% Wilson interval, a 95% CI "
            "and with 95% confidence",
            [("95%", 95.0, 0, "percent")] * 5,
            id="ninety-five-percent-is-a-figure-before-interval-and-confidence",
        ),
        pytest.param(
            "a 2 arms test, a 3-arm test, 4 variants, 5 groups, 6 checks, 7 comparisons, 8 rules "
            "and 9 reviews",
            [(f"{n}", float(n), 0, None) for n in range(2, 10)],
            id="a-count-before-a-noun-of-a-test-is-a-figure",
        ),
        # a number must be seen however it is written, and no digit may vanish
        pytest.param(
            f"4{ZERO_WIDTH}.2%, "
            "\N{FULLWIDTH DIGIT FOUR}.\N{FULLWIDTH DIGIT TWO}\N{FULLWIDTH PERCENT SIGN} and "
            "\N{ARABIC-INDIC DIGIT FOUR}\N{ARABIC-INDIC DIGIT SIX}",
            [("4.2%", 4.2, 1, "percent"), ("4.2%", 4.2, 1, "percent"), ("46", 46.0, 0, None)],
            id="hidden-digits",
        ),
        pytest.param(
            ", ".join(f"{blank}987" for blank in BLANK_CHARACTERS),
            [("987", 987.0, 0, None)] * len(BLANK_CHARACTERS),
            id="a-blank-character-before-a-number-is-not-a-letter",
        ),
        pytest.param(
            ", ".join(f"4{blank}.2%" for blank in BLANK_CHARACTERS if blank != BRAILLE_BLANK),
            [("4.2%", 4.2, 1, "percent")] * (len(BLANK_CHARACTERS) - 1),
            id="a-character-that-draws-as-nothing-is-no-gap-in-a-number",
        ),
        pytest.param(
            "assigned\N{BRAILLE PATTERN BLANK}987",
            [("987", 987.0, 0, None)],
            id="a-braille-blank-is-a-space-between-a-word-and-a-number",
        ),
        pytest.param(
            ", ".join(nine_eight_seven(block) for block in DIGIT_BLOCKS),
            [("987", 987.0, 0, None)] * len(DIGIT_BLOCKS),
            id="digits-of-every-block-that-has-a-digit-value",
        ),
        pytest.param(
            "_987_, __987__, _987 and 400_,000",
            [("987", 987.0, 0, None)] * 3 + [("400", 400.0, 0, None), ("000", 0.0, 0, None)],
            id="a-number-in-underscores-is-a-number-and-an-underscore-joins-no-digits",
        ),
        pytest.param(
            "x_987, E12, v2, purchases_7d, a_1, x__987 and __init__2",
            [],
            id="a-number-after-a-letter-and-an-underscore-is-a-name",
        ),
        pytest.param(
            "reached\N{HORIZONTAL ELLIPSIS}99%",
            [("99%", 99.0, 0, "percent")],
            id="after-an-ellipsis",
        ),
        pytest.param(
            "1,5 and 12,3456",
            [
                ("1", 1.0, 0, None),
                ("5", 5.0, 0, None),
                ("12", 12.0, 0, None),
                ("3456", 3456.0, 0, None),
            ],
            id="no-decimal-comma-and-no-vanishing-digit",
        ),
        # a renderer shows what a character reference stands for, so the scanner reads that
        pytest.param(
            "&minus;3.2&percnt;, &#x39;&#x39;.5&#37; and &#52;&#46;&#50;%",
            [
                (f"{MINUS}3.2%", -3.2, 1, "percent"),
                ("99.5%", 99.5, 1, "percent"),
                ("4.2%", 4.2, 1, "percent"),
            ],
            id="character-references",
        ),
        # a reference to a number that is no character (above U+10FFFF) is no number of the text,
        # however many digits it has
        pytest.param(
            "Baseline conversion is 5% and the note says &#" + "9" * 5000 + "; ends.",
            [("5%", 5.0, 0, "percent")],
            id="a-reference-with-more-digits-than-python-reads-is-no-number",
        ),
        pytest.param(
            "1\N{VULGAR FRACTION ONE HALF}%",
            [("1", 1.0, 0, None), ("1\N{FRACTION SLASH}2%", 0.5, 1, "percent")],
            id="a-vulgar-fraction-after-a-digit-is-a-number-of-its-own",
        ),
        # a unit after the digits makes them a number whatever stands before them; a name with
        # digits and no unit (x10, N99) is not read
        pytest.param(
            "x99%, _12%_, p7 percent, \N{GREEK CAPITAL LETTER DELTA}5 pp, x0.11 pts, x$5 and "
            "p3 bps, but x10, N99, the E12 points, the x3 percentage and the p95 percentile are "
            "names",
            [
                ("99%", 99.0, 0, "percent"),
                ("12%", 12.0, 0, "percent"),
                ("7 percent", 7.0, 0, "percent"),
                ("5 pp", 5.0, 0, "pp"),
                ("0.11 pts", 0.11, 2, "pp"),
                ("$5", 5.0, 0, "money"),
                ("3 bps", 3.0, 0, "basis_points"),
            ],
            id="a-unit-makes-a-number-after-a-letter-a-figure",
        ),
        # every word that means points is the unit pp, and every word that means percent is the
        # unit percent, with white space or a hyphen between the words and before the unit
        pytest.param(
            "an 11-point gain, 11 ppt, 11 ppts, 11 pps, 11 pts, 11 pt, 11 p.p., "
            "11 percentage-point, 11-percentage-points, 11 percent points, 11PP and "
            "11\N{NON-BREAKING HYPHEN}point",
            [
                ("11-point", 11.0, 0, "pp"),
                ("11 ppt", 11.0, 0, "pp"),
                ("11 ppts", 11.0, 0, "pp"),
                ("11 pps", 11.0, 0, "pp"),
                ("11 pts", 11.0, 0, "pp"),
                ("11 pt", 11.0, 0, "pp"),
                ("11 p.p.", 11.0, 0, "pp"),
                ("11 percentage-point", 11.0, 0, "pp"),
                ("11-percentage-points", 11.0, 0, "pp"),
                ("11 percent points", 11.0, 0, "pp"),
                ("11PP", 11.0, 0, "pp"),
                ("11\N{HYPHEN}point", 11.0, 0, "pp"),
            ],
            id="every-word-for-points-is-the-unit-pp",
        ),
        pytest.param(
            "32.25 pct, 32.25 per-cent, 32.25 percents, 32.25 percentage, 32.25 percentages, "
            "5\N{ARABIC PERCENT SIGN} and 5\N{SMALL PERCENT SIGN}",
            [
                ("32.25 pct", 32.25, 2, "percent"),
                ("32.25 per-cent", 32.25, 2, "percent"),
                ("32.25 percents", 32.25, 2, "percent"),
                ("32.25 percentage", 32.25, 2, "percent"),
                ("32.25 percentages", 32.25, 2, "percent"),
                ("5\N{ARABIC PERCENT SIGN}", 5.0, 0, "percent"),
                ("5%", 5.0, 0, "percent"),
            ],
            id="every-word-and-sign-for-percent-is-the-unit-percent",
        ),
        # the word in may stand between the digits and a unit word or a percent sign
        pytest.param(
            "11 in pp, 11 in points, 11 in percentage points, 32.25 in percent, 32.25 IN PERCENT, "
            "32.25 in %, 0.11 in bps and 5 in 7 players",
            [
                ("11 in pp", 11.0, 0, "pp"),
                ("11 in points", 11.0, 0, "pp"),
                ("11 in percentage points", 11.0, 0, "pp"),
                ("32.25 in percent", 32.25, 2, "percent"),
                ("32.25 IN PERCENT", 32.25, 2, "percent"),
                ("32.25 in %", 32.25, 2, "percent"),
                ("0.11 in bps", 0.11, 2, "basis_points"),
                ("5", 5.0, 0, None),
                ("7", 7.0, 0, None),
            ],
            id="the-word-in-may-come-before-the-unit",
        ),
        pytest.param(
            "the 0.3225 percentile, 95 percentiles and the 95th percentile",
            [
                ("0.3225 percentile", 0.3225, 4, "percentile"),
                ("95 percentiles", 95.0, 0, "percentile"),
                ("95", 95.0, 0, None),
            ],
            id="a-percentile-is-a-unit-that-no-entry-has",
        ),
        pytest.param(
            "11 bp, 11 bps, 11 basis points and 11-basis-point",
            [
                ("11 bp", 11.0, 0, "basis_points"),
                ("11 bps", 11.0, 0, "basis_points"),
                ("11 basis points", 11.0, 0, "basis_points"),
                ("11-basis-point", 11.0, 0, "basis_points"),
            ],
            id="basis-points-are-a-unit-that-no-entry-has-either",
        ),
        pytest.param(
            "a 5-point scale",
            [("5-point", 5.0, 0, "pp")],
            id="a-number-before-point-is-points-whatever-the-noun",
        ),
        # a size suffix or word scales the value, which keeps the digits it was written with
        pytest.param(
            "400k, 24.3K, 2M, 1.5B, 3bn, 7mn, 5 thousand, 2 million, 4 billion, 1 trillion, "
            "6 hundred and $2.5M",
            [
                ("400k", 400000.0, 0, None),
                ("24.3K", 24300.0, 1, None),
                ("2M", 2000000.0, 0, None),
                ("1.5B", 1500000000.0, 1, None),
                ("3bn", 3000000000.0, 0, None),
                ("7mn", 7000000.0, 0, None),
                ("5 thousand", 5000.0, 0, None),
                ("2 million", 2000000.0, 0, None),
                ("4 billion", 4000000000.0, 0, None),
                ("1 trillion", 1000000000000.0, 0, None),
                ("6 hundred", 600.0, 0, None),
                ("$2.5M", 2500000.0, 1, "money"),
            ],
            id="a-size-suffix-or-word-scales-the-value",
        ),
        pytest.param(
            "400 mil, 400MM, 400 mio, 400 lakh, 400 lac, 400 crore, 400 Mrd, 400 tn and 400_000",
            [
                ("400 mil", 4e8, 0, None),
                ("400MM", 4e8, 0, None),
                ("400 mio", 4e8, 0, None),
                ("400 lakh", 4e7, 0, None),
                ("400 lac", 4e7, 0, None),
                ("400 crore", 4e9, 0, None),
                ("400 Mrd", 4e11, 0, None),
                ("400 tn", 4e14, 0, None),
                ("400_000", 400000.0, 0, None),
            ],
            id="more-sizes-and-digits-in-groups-of-three-with-underscores",
        ),
        # an abbreviation that cannot be taken for a unit of length or time may stand after one
        # space of any kind: bn, mn, MM and the upper case K, M and B
        pytest.param(
            "400 K, 400 M, 400 B, 400 mn, 400 bn, 400 MM, 400\N{NO-BREAK SPACE}K and 1.5 B",
            [
                ("400 K", 4e5, 0, None),
                ("400 M", 4e8, 0, None),
                ("400 B", 4e11, 0, None),
                ("400 mn", 4e8, 0, None),
                ("400 bn", 4e11, 0, None),
                ("400 MM", 4e8, 0, None),
                ("400 K", 4e5, 0, None),
                ("1.5 B", 1.5e9, 1, None),
            ],
            id="a-size-abbreviation-after-one-space",
        ),
        pytest.param(
            "1_234_567.5 and 1_000",
            [("1_234_567.5", 1234567.5, 1, None), ("1_000", 1000.0, 0, None)],
            id="underscores-join-groups-of-three",
        ),
        pytest.param(
            "a share of 47.9% (47.9%), (1,021), (2.00 pp lower), (+0.4 pp) and (-1.2 pp)",
            [
                ("47.9%", 47.9, 1, "percent"),
                ("47.9%", 47.9, 1, "percent"),
                ("1,021", 1021.0, 0, None),
                ("2.00 pp", 2.0, 2, "pp"),
                ("+0.4 pp", 0.4, 1, "pp"),
                ("-1.2 pp", -1.2, 1, "pp"),
            ],
            id="brackets-around-more-than-unsigned-points-are-not-a-minus",
        ),
        pytest.param(
            "400m, 5 k, 7 m, 7 b, 90km, 10 mm, 10mm and 5 MB",
            [
                ("400", 400.0, 0, None),
                ("5", 5.0, 0, None),
                ("7", 7.0, 0, None),
                ("7", 7.0, 0, None),
                ("90", 90.0, 0, None),
                ("10", 10.0, 0, None),
                ("10", 10.0, 0, None),
                ("5", 5.0, 0, None),
            ],
            id="a-lower-case-m-or-b-a-spaced-k-and-a-unit-of-length-are-not-sizes",
        ),
        # a dash right before the digits is a minus; a dash between two numbers is a range
        pytest.param(
            "\N{EN DASH}2.00 pp, (\N{EM DASH}3%), \N{HYPHEN}4 pp and \N{NON-BREAKING HYPHEN}5 pp, "
            "but 6\N{EN DASH}7% is a range",
            [
                ("\N{EN DASH}2.00 pp", -2.0, 2, "pp"),
                ("\N{EM DASH}3%", -3.0, 0, "percent"),
                ("\N{HYPHEN}4 pp", -4.0, 0, "pp"),
                ("\N{HYPHEN}5 pp", -5.0, 0, "pp"),
                ("6", 6.0, 0, None),
                ("7%", 7.0, 0, "percent"),
            ],
            id="a-dash-before-a-number-is-a-minus",
        ),
        pytest.param(
            ", ".join(f"{sign}11 pp" for sign in MINUS_SIGNS)
            + ", minus 11 pp, negative 11 pp, Negative 2.00 pp, treatment minus control was 0.4 pp,"
            " minus-5 pp and minus5 pp",
            [(f"{sign}11 pp", -11.0, 0, "pp") for sign in MINUS_SIGNS]
            + [
                ("minus 11 pp", -11.0, 0, "pp"),
                ("negative 11 pp", -11.0, 0, "pp"),
                ("Negative 2.00 pp", -2.0, 2, "pp"),
                ("0.4 pp", 0.4, 1, "pp"),
                ("5 pp", 5.0, 0, "pp"),
                ("5 pp", 5.0, 0, "pp"),
            ],
            id="a-minus-written-as-a-sign-or-a-word-before-the-digits-is-a-minus",
        ),
        # emphasis between a sign and its digits is dropped, so that it cannot hide the sign; the
        # marks stay where they are anywhere else
        pytest.param(
            f"-**11 pp**, minus **11 pp**, negative `11 pp`, {MINUS}_11 pp_, **minus** 11 pp, "
            "-~~$0.5~~, -**.5 pp**, minus **$2** and a **7 pp** gain",
            [
                ("-11 pp", -11.0, 0, "pp"),
                ("minus 11 pp", -11.0, 0, "pp"),
                ("negative 11 pp", -11.0, 0, "pp"),
                (f"{MINUS}11 pp", -11.0, 0, "pp"),
                ("minus 11 pp", -11.0, 0, "pp"),
                ("-$0.5", -0.5, 1, "money"),
                ("-.5 pp", -0.5, 1, "pp"),
                ("minus $2", -2.0, 0, "money"),
                ("7 pp", 7.0, 0, "pp"),
            ],
            id="emphasis-between-a-sign-and-its-digits-does-not-hide-the-sign",
        ),
        # a sign word is a sign only right before a figure: a name that scan leaves out stays out
        pytest.param(
            "no negative 7-day effect, minus 0.1.0 releases, minus "
            "2026-05-20, minus RES-001 and negative 7 pp",
            [("negative 7 pp", -7.0, 0, "pp")],
            id="a-sign-word-before-a-name-is-a-plain-word",
        ),
    ],
)
def test_scan_reads_each_number_as_it_is_written(text, expected) -> None:
    assert seen(text) == expected


@pytest.mark.parametrize(
    "run",
    [
        pytest.param("1" + "_" * 200_000 + "1", id="underscores-between-two-digits"),
        pytest.param("x" + "_" * 200_000 + "x", id="underscores-between-two-letters"),
        pytest.param("*" * 200_000, id="asterisks"),
        pytest.param("K" * 200_000, id="capital-letters"),
        pytest.param("x" + "1" * 200_000, id="digits-after-a-letter"),
    ],
)
def test_a_long_run_of_one_mark_is_read_in_a_moment(run: str) -> None:
    # The text of a cited entry is read whole, so one long line of marks in a brief must cost a pass
    # over the line: a pattern that scans on from each of its characters needed minutes for 200,000
    # underscores between two word characters, 269 seconds for asterisks when the dash of a range
    # was looked for anywhere between two figures, 91 seconds for capital letters and 87 for digits
    # that follow a letter (the linear code takes a second at most). The bound is five seconds, more
    # than four times what the code takes here.
    text = f"Control converted at 4.2% {run} and treatment at 4.6%."
    started = time.process_time()

    found = scan(text)
    spelled_quantities(text)
    scan_dates(text)
    readings(text)

    assert time.process_time() - started < 5
    assert [f.text for f in found if not math.isnan(f.value)][:1] == ["4.2%"]


@pytest.mark.parametrize(
    ("char", "blank"),
    [
        # both ends of every range of the default-ignorable code points, the Braille blank and a
        # format character that is in no range, which was removed before too
        *[
            pytest.param(chr(code), True, id=f"U+{code:04X}")
            for code in sorted({code for low, high in RANGES for code in (low, high)})
        ],
        pytest.param(BRAILLE_BLANK, True, id="the-braille-blank"),
        pytest.param("\N{ARABIC NUMBER SIGN}", True, id="a-format-character-outside-the-ranges"),
        # what draws something, or is a space already, is none
        pytest.param("a", False, id="a-letter"),
        pytest.param("5", False, id="a-digit"),
        pytest.param(" ", False, id="a-space"),
        pytest.param("\N{NO-BREAK SPACE}", False, id="a-no-break-space"),
        pytest.param("\N{COMBINING ACUTE ACCENT}", False, id="an-accent"),
        pytest.param("\N{HYPHEN-MINUS}", False, id="a-hyphen"),
    ],
)
def test_a_character_is_blank_when_it_draws_as_nothing_or_as_a_blank(char, blank) -> None:
    assert is_blank(char) is blank


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Control converted at 4.60%.", ("",)),
        ("4.60\N{ZERO WIDTH SPACE}%", ("", " ")),
        ("assigned\N{HANGUL FILLER}987", ("", " ")),  # NFKC makes it the choseong filler
        ("assigned&#x200b;987 and &#8203;", ("", " ")),  # a reference to a blank character
        ("5\N{BRAILLE PATTERN BLANK}%", ("", " ")),
        (
            "a caf\N{COMBINING ACUTE ACCENT} at &amp;#x200b;",
            ("",),
        ),  # an accent draws; &amp; is one step
        ("5% and &#" + "9" * 5000 + ";", ("",)),  # a number that is no character is no blank
    ],
)
def test_a_text_has_a_second_reading_only_when_it_holds_a_blank_character(text, expected) -> None:
    assert readings(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("&amp; &quot;a&quot; &#8212; &#x201C;", '& "a" \u2014 \u201c'),
        # Python stops at a decimal reference of more than 4,300 digits; it is a reference to no
        # character, written as html.unescape writes any number above U+10FFFF, and every other
        # reference of the text is written out.
        ("a&amp;b &#" + "9" * 5000 + "; &quot;c&quot;", 'a&b \ufffd "c"'),
        ("&#" + "9" * 4301 + "x", "\ufffdx"),  # with no semicolon
        ("&#" + "0" * 5000 + "86;ariant", "Variant"),  # zeros in front do not make a number big
        ("&#x" + "f" * 5000 + ";", "\ufffd"),
    ],
)
def test_a_character_reference_is_written_out_however_many_digits_it_has(text, expected) -> None:
    assert unescaped(text) == expected


@pytest.mark.parametrize(
    "written",
    ["1.234.567", "400_0000", "400__000", "400_00", "400_7", "1_234_567_8", "1_23", "4000_000"],
)
def test_digits_that_are_no_number_are_kept_whole_and_match_nothing(written) -> None:
    """A dotted chain that is not a version and digits joined by underscores that are no groups of
    three are one figure that cannot be compared, so that no digit of it can be changed unseen."""
    (chain,) = scan(f"there were {written} players")
    assert chain.text == written
    assert math.isnan(chain.value)
    assert not agrees(chain, chain)


def agree(sentence: str, entry_text: str, value: float | None, unit: str | None) -> bool:
    """Does the one number of the sentence match an entry written as (entry_text, value, unit)?"""
    (written,) = scan(sentence)
    (source,) = entry_figures(entry_text, value, unit)
    return agrees(written, source)


@pytest.mark.parametrize(
    ("sentence", "entry_text", "value", "unit", "expected"),
    [
        # a fraction is quoted as a percent, with at most the digits it has, never as points
        ("35.4%", "0.354", 0.354, "fraction", True),
        ("35.40%", "0.354", 0.354, "fraction", False),  # one decimal of percent is all it has
        ("35.4 pp", "0.354", 0.354, "fraction", False),
        ("50%", "0.5", 0.5, "fraction", True),  # a whole percent is always allowed
        # a tie goes up, away from zero, and not to the even digit; 1.005 is a tie, not 1.00499
        ("1.3%", "0.0125", 0.0125, "fraction", True),
        ("-1.3%", "-0.0125", -0.0125, "fraction", True),
        ("1.01", "1.005", 1.005, None, True),
        # a difference of rates is quoted in points or as it is, never as a percent; the sign counts
        ("2.27 pp", "0.02267", 0.02267, "pp", True),
        ("0.02267", "0.02267", 0.02267, "pp", True),
        ("2.27%", "0.02267", 0.02267, "pp", False),
        ("3.2 pp", "-0.032", -0.032, "pp", False),
        # a count is a plain number; money has no percent sign
        ("2,824", "2824", 2824.0, None, True),
        ("2,824%", "2824", 2824.0, None, False),
        ("$0.71", "0.713128", 0.713128, "money", True),
        ("0.71", "0.713128", 0.713128, "money", True),
        ("0.71%", "0.713128", 0.713128, "money", False),
        # a percent written by the sender is quoted as a percent, never as a bare number
        ("4.2 percent", "4.20%", 4.2, "percent", True),
        ("0.042", "4.20%", 4.2, "percent", False),
        ("4.2", "4.20%", 4.2, "percent", False),
        ("4.2 pp", "4.20%", 4.2, "percent", False),
        # scientific notation is compared at the digits of its significand
        ("6.73e-10", "6.72961e-10", 6.72961e-10, None, True),
        (f"6.73e{MINUS}10", "6.72961e-10", 6.72961e-10, None, True),
        ("6.7296100e-10", "6.72961e-10", 6.72961e-10, None, False),
        # a/b is the exact quotient: right for 1/2, wrong for a rounding of 1/3
        ("1/2", "0.5", 0.5, "fraction", True),
        ("1/3", "0.333333", 0.333333, "fraction", False),
        # a size suffix or word scales the figure and the places it may be rounded to
        ("24.3k", "24310", 24310.0, None, True),
        ("16.1k", "16100", 16100.0, None, True),  # 16.1 times 1000 in floats is 16100.000000000002
        ("0.4 million", "400000", 400000.0, None, True),
        ("400k", "400", 400.0, None, False),
        ("400 thousand", "400", 400.0, None, False),
        ("400 mil", "400", 400.0, None, False),
        ("400 mil", "400000000", 400000000.0, None, True),
        ("418 lakh", "41830000", 41830000.0, None, True),
        ("400_000", "400", 400.0, None, False),
        ("400_000", "400,000", 400000.0, None, True),
        ("400_0000", "400", 400.0, None, False),  # an underscore that is no group of three
        # a size after one space is a size: a million, a billion, a thousand
        ("400 mn", "400", 400.0, None, False),
        ("400 mn", "400000000", 400000000.0, None, True),
        ("400 bn", "400", 400.0, None, False),
        ("400 bn", "400000000000", 400000000000.0, None, True),
        ("400 MM", "400", 400.0, None, False),
        ("400 MM", "400000000", 400000000.0, None, True),
        ("400 K", "400", 400.0, None, False),
        ("400 K", "400000", 400000.0, None, True),
        # points written in a document are quoted as written or as the fraction they are
        ("0.4 pp", "a lift of 0.4 pp", None, None, True),
        ("0.004", "a lift of 0.4 pp", None, None, True),
        ("40 pp", "a lift of 0.4 pp", None, None, False),
        # a tie goes up, as for a computed entry
        ("0.3 pp", "a lift of 0.35 pp", None, None, False),
        # a word for points or percent is the unit it means: the raw fraction of the ledger is no
        # number of points or of percent, whatever word follows it
        ("an 11-point gain", "0.110000", 0.11, "pp", True),
        ("11 percentage-points", "0.110000", 0.11, "pp", True),
        ("0.11 points", "0.110000", 0.11, "pp", False),
        ("0.11 in percent", "0.110000", 0.11, "pp", False),
        ("0.11 in percentage points", "0.110000", 0.11, "pp", False),
        ("0.11 in points", "0.110000", 0.11, "pp", False),
        ("0.11 in pp", "0.110000", 0.11, "pp", False),
        ("0.11 pps", "0.110000", 0.11, "pp", False),
        ("0.11 bps", "0.110000", 0.11, "pp", False),
        ("0.3225 percentages", "0.322500", 0.3225, "fraction", False),
        ("0.3225 percents", "0.322500", 0.3225, "fraction", False),
        ("11 in percentage points", "0.110000", 0.11, "pp", True),
        ("11 pps", "0.110000", 0.11, "pp", True),
        ("32.25 in percent", "0.322500", 0.3225, "fraction", True),
        ("0.11\N{BRAILLE PATTERN BLANK}%", "0.110000", 0.11, "pp", False),
        ("32.25 pct", "0.322500", 0.3225, "fraction", True),
        ("0.3225 pct", "0.322500", 0.3225, "fraction", False),
        ("0.3225 percentile", "0.322500", 0.3225, "fraction", False),
        ("32.25 percentile", "0.322500", 0.3225, "fraction", False),
        # a text that writes a percentile can be quoted as written, and no entry has one otherwise
        ("the 95 percentile", "the 95 percentile", None, None, True),
        ("25 bps", "a lift of 25 bps", None, None, True),
        ("25 bps", "a lift of 25 pp", None, None, False),
        # a number of points in a paragraph is quoted as the number it is
        ("a 5-point", "a 5-point scale", None, None, True),
        # a dash before the digits is a minus; points in brackets are read as no figure
        ("\N{EN DASH}2.00 pp", "-0.020000", -0.02, "pp", True),
        ("\N{EN DASH}2.00 pp", "0.020000", 0.02, "pp", False),
        ("(2.00 pp)", "0.020000", 0.02, "pp", False),
        # hostile literals are refused, never an error
        ("1e999", "5", 5.0, None, False),
        ("0e99999999", "5", 5.0, None, False),
        ("0e" + "9" * 5000, "5", 5.0, None, False),
    ],
)
def test_a_sentence_figure_matches_an_entry_only_at_the_rounding_it_states(
    sentence, entry_text, value, unit, expected
) -> None:
    assert agree(sentence, entry_text, value, unit) is expected


@pytest.mark.parametrize(
    ("stated", "written", "expected"),
    [
        # a date is held by the same day, an instant of that day included
        ("2026-05-20", "the export was taken at 2026-05-20T00:00:00Z", True),
        ("2025-05-20", "2026-05-20", False),
        # an instant is held by the same moment, whatever offset or form it is written in
        ("2026-05-20T02:00:00+02:00", "2026-05-20T00:00:00Z", True),
        ("2026-05-19T20:00:00-0400", "2026-05-20T00:00:00Z", True),
        ("2026-05-20 00:00Z", "2026-05-20T00:00:00Z", True),
        ("2026-05-20T00:00:00.000", "2026-05-20T00:00:00Z", True),
        ("2026-05-20T00:00:00.5Z", "2026-05-20T00:00:00.500Z", True),
        ("2026-05-20T00:00:00.5Z", "2026-05-20T00:00:00Z", False),
        ("\N{FULLWIDTH DIGIT TWO}026-05-20", "2026-05-20", True),
        ("2026-05-20T00:00:00.1234567Z", "2026-05-20T00:00:00.123456Z", True),
        ("2026-05-20T05:30:00+05:30", "2026-05-20T00:00:00Z", True),
        ("2026-05-20T12:00:00+05:00", "2026-05-20T00:00:00Z", False),
        ("2026-05-20T00:00:01Z", "2026-05-20T00:00:00Z", False),
        ("2026-05-20T00:00:00Z", "2026-05-20", False),
        # a date or time that does not exist is only the text it is written as
        ("2026-13-45", "2026-13-45", True),
        ("2026-13-45", "2026-05-20", False),
        ("2026-13-45", "2026-13-46", False),
        ("0001-01-01T00:00:00+05:00", "0001-01-01T00:00:00+06:00", False),
        ("2026-05-20T24:00:00Z", "2026-05-20", False),
        ("2026-05-20T00:00:00+99:00", "2026-05-20T00:00:00Z", False),
    ],
)
def test_a_date_is_held_by_its_day_and_an_instant_by_its_moment(stated, written, expected) -> None:
    (said,) = scan_dates(stated)
    assert any(held.holds(said) for held in scan_dates(written)) is expected


@pytest.mark.parametrize(
    ("text", "value", "unit", "expected"),
    [
        # an entry with a value is its number with its unit and the decimals its text writes
        ("0.354", 0.354, "fraction", [(0.354, 3, "fraction", None)]),
        # an entry without one (a paragraph) is the figures of its text, each with its hedge
        (
            "rose from 4.2% to about 4.6%",
            None,
            None,
            [(4.2, 1, "percent", None), (4.6, 1, "percent", "about")],
        ),
    ],
)
def test_an_entry_is_quoted_as_its_value_or_as_the_figures_of_its_text(
    text, value, unit, expected
) -> None:
    figures = entry_figures(text, value, unit)
    assert [(f.value, f.decimals, f.unit, f.hedge) for f in figures] == expected


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        # read: percent, thousands, currency, sign, a bare decimal, a space before the percent
        ("4.20%", (4.2, "percent")),
        ("24,310", (24310.0, None)),
        ("$1,234.50", (1234.5, "money")),
        (f"{MINUS}5", (-5.0, None)),
        (".5", (0.5, None)),
        ("5 %", (5.0, "percent")),
        # a cell that hedges is read; the hedge stays in its text, where the verifier finds it
        ("about 5%", (5.0, "percent")),
        ("<0.001", (0.001, None)),
        ("5% (about)", (5.0, "percent")),
        # anything else stays text: float() would read most of these as numbers
        ("NaN", (None, None)),
        ("1_000", (None, None)),
        ("1e3", (None, None)),
        ("2026-11-01", (None, None)),
        ("\N{FULLWIDTH DIGIT ONE}\N{FULLWIDTH DIGIT TWO}", (None, None)),
        ("1.", (None, None)),
        ("1" + "0" * 400, (None, None)),  # too long for one number, and infinite as a float
        # a sentence that holds figures is not one number
        ("rose about 5% to 4.6%", (None, None)),
    ],
)
def test_a_cell_is_read_as_one_number_or_kept_as_text(cell, expected) -> None:
    assert read_figure(cell) == expected


FORMAT = "is a number in a format this tool does not read"
# What a cell that is a chain of dotted groups of digits, of groups set apart by spaces or a list
# of numbers is called: the dates and the version numbers that a brief and a table hold.
DATE_OR_VERSION = (
    "looks like a date or a version number: write a date as 2026-11-30 and a version with a word "
    "(v2.3.1), or put the text in a sentence"
)


@pytest.mark.parametrize(
    ("cell", "dated"),
    [
        *((cell, False) for cell in ("1,5", "4,20%", "-1,5", "$1,5", "1 021", "1.234,56")),
        *(
            (cell, False)
            for cell in ("24'310", "24\N{RIGHT SINGLE QUOTATION MARK}310", "(5)", "5-")
        ),
        *((cell, True) for cell in ("12,34,567", "1.2.3", "30.11.2026", "30.11.26", "2026.11.30")),
        *((cell, True) for cell in ("10.0.0.1", "1,2,3", "2025, 2026", "30 11 2026")),
    ],
)
def test_a_cell_in_a_number_format_this_tool_does_not_read_is_refused(cell, dated) -> None:
    with pytest.raises(NumberFormatError) as refused:
        read_figure(cell)
    assert cell in str(refused.value)
    assert (DATE_OR_VERSION in str(refused.value), FORMAT in str(refused.value)) == (
        dated,
        not dated,
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # one row per word that makes a number approximate
        ("about 5%", ("about",)),
        ("roughly 5%", ("roughly",)),
        ("approximately 5%", ("approximately",)),
        ("approx. 5%", ("approx.",)),
        ("around 5%", ("around",)),
        ("circa 5%", ("circa",)),
        ("nearly 5%", ("nearly",)),
        ("almost 5%", ("almost",)),
        ("over 5%", ("over",)),
        ("under 5%", ("under",)),
        ("less than 5%", ("less than",)),
        ("more than 5%", ("more than",)),
        ("at least 5%", ("at least",)),
        ("at most 5%", ("at most",)),
        ("up to 5%", ("up to",)),
        ("close to 5%", ("close to",)),
        ("give or take 100 players", ("give or take",)),
        ("5% give or take", ("give or take",)),
        ("5 or so", ("or so",)),
        ("5% (about)", ("about",)),
        ("~5%", ("~",)),
        ("≈5%", ("≈",)),
        ("±0.5 pp", ("±",)),
        ("+/-0.5 pp", ("+/-",)),
        ("between 5% and 7%", ("between",)),
        ("5-7%", ("range",)),
        # a comparator, whatever the quantity: p < 0.001 is not the p value
        ("p < 0.001", ("<",)),
        ("p<0.001", ("<",)),
        ("p > 0.5", (">",)),
        ("p <= 0.05", ("<=",)),
        ("p >= 0.05", (">=",)),
        ("p ≤ 0.05", ("≤",)),
        ("p ≥ 0.05", ("≥",)),
        # a comparator in words before the figure: the sentence says more or less than the entry,
        # which rounds to the same digits
        ("above 5 pp", ("above",)),
        ("below 17 pp", ("below",)),
        ("beyond 5 pp", ("beyond",)),
        ("exceed 5 pp", ("exceed",)),
        ("exceeds 5 pp", ("exceeds",)),
        ("exceeded 5 pp", ("exceeded",)),
        ("exceeding 5 pp", ("exceeding",)),
        ("greater than 5 pp", ("greater than",)),
        ("higher than 5 pp", ("higher than",)),
        ("lower than 17 pp", ("lower than",)),
        ("fewer than 17 players", ("fewer than",)),
        ("smaller than 17 pp", ("smaller than",)),
        ("larger than 5 pp", ("larger than",)),
        ("in excess of 5 pp", ("in excess of",)),
        ("upwards of 5 pp", ("upwards of",)),
        ("upward of 5 pp", ("upward of",)),
        # and after it
        ("5 pp or more", ("or more",)),
        ("5 pp or less", ("or less",)),
        ("5 pp or higher", ("or higher",)),
        ("5 pp or lower", ("or lower",)),
        ("5 or fewer players", ("or fewer",)),
        ("5 pp or better", ("or better",)),
        ("5 pp or worse", ("or worse",)),
        ("5 pp or above", ("or above",)),
        ("5 pp or below", ("or below",)),
        ("5 pp or over", ("or over",)),
        ("5 pp or under", ("or under",)),
        ("5 pp and above", ("and above",)),
        ("5 pp and below", ("and below",)),
        # a hedge may take an article, and its case does not matter
        ("about a 10% lift", ("about",)),
        ("about an 8% lift", ("about",)),
        ("ABOUT 5%", ("about",)),
        # emphasis, quotes, brackets, commas and dashes between the hedge and its figure are
        # skipped (a brief is Markdown or Word), and the article may be "the"; a full stop, another
        # word and a hedge mark are not skipped
        ("about **5%**", ("about",)),
        ("about 0.11 in percent", ("about",)),
        ("roughly _5%_", ("roughly",)),
        ("approximately `5%`", ("approximately",)),
        ("approximately (5%)", ("approximately",)),
        ('nearly "5%"', ("nearly",)),
        ("nearly \N{LEFT DOUBLE QUOTATION MARK}5%\N{RIGHT DOUBLE QUOTATION MARK}", ("nearly",)),
        ("about, 5%", ("about",)),
        ("about - 5%", ("about",)),
        ("roughly the 5% mark", ("roughly",)),
        ("at least **209** players", ("at least",)),
        ("over **5%**", ("over",)),
        ("5% **or so**", ("or so",)),
        ("p < **0.001**", ("<",)),
        ("about < 5%", ("<",)),
        ("about. 5%", ()),
        ("about every 5%", ()),
        # the article "the" belongs to a word that says about, not to a comparator: the sentence
        # compares with the figure, which is exact
        ("more than the 418 required", ()),
        ("below the 0.05 threshold", ()),
        # a currency code, or a sign that a space sets off from the digits, stands between the hedge
        # and its figure and hides nothing: the hedge is the same as before $1.90
        ("about USD 1.90", ("about",)),
        ("at least USD 2", ("at least",)),
        ("at least EUR 2", ("at least",)),
        ("roughly GBP 2", ("roughly",)),
        ("at least \N{EURO SIGN} 2", ("at least",)),
        ("at least \N{EURO SIGN}2", ("at least",)),
        ("at least $ 2", ("at least",)),
        ("up to USD 2", ("up to",)),
        ("under USD 2", ("under",)),
        ("over USD 2", ("over",)),
        ("about 1.90 USD", ("about",)),
        ("$ 1 then about USD 2", ("about",)),
        ("baseline USD 1.90", ()),
        ("baseline 1.90 USD", ()),
        ("about $ USD 2", ()),
        # no hedge: an interval written with "to", words that only look like hedges, a hedge word
        # that has no number to hedge
        ("the interval is 1.2 to 3.4 pp", ()),
        ("recover 5%", ()),
        ("5 or something", ()),
        ("we care about it", ()),
    ],
)
def test_each_word_that_hedges_a_number_is_seen(text, expected) -> None:
    assert hedges_of(text) == expected


@pytest.mark.parametrize(
    ("text", "hedges"),
    [
        ("from 4.2% to about 4.6%", (None, "about")),
        ("4.2% (about) and 4.6%", ("about", None)),
        ("between 4% and 5%", ("between", "between")),
        ("between 4% AND 5%", ("between", "between")),
        ("4-5%", ("range", "range")),
        ("4\N{EN DASH}5%", ("range", "range")),
        ("4\N{EM DASH}5%", ("range", "range")),
        ("4\N{FIGURE DASH}5%", ("range", "range")),
        ("4 - 5%", ("range", "range")),
        # a range keeps its hedge on both ends when its ends are set off by marks: emphasis,
        # quotes, brackets, a comma, a colon, a semicolon
        ("between **4%** and **5%**", ("between", "between")),
        (
            "between (4%) and \N{LEFT DOUBLE QUOTATION MARK}5%\N{RIGHT DOUBLE QUOTATION MARK}",
            ("between", "between"),
        ),
        ("between 4%, and 5%", ("between", "between")),
        ("**4%**\N{EN DASH}**5%**", ("range", "range")),
        ("(4%)-(5%)", ("range", "range")),
        ("4%-5%", ("range", "range")),
        ("4%\N{EN DASH}5%", ("range", "range")),
        ("4% and 5%", (None, None)),
        (
            "[about] 1% and about [2%] and {about} 3% and about {4%} and (about) 5% and about (6%) "
            "and \N{LEFT SINGLE QUOTATION MARK}about\N{RIGHT SINGLE QUOTATION MARK} 7% and about "
            "\N{LEFT SINGLE QUOTATION MARK}8%\N{RIGHT SINGLE QUOTATION MARK} and "
            "\N{LEFT DOUBLE QUOTATION MARK}about\N{RIGHT DOUBLE QUOTATION MARK} 9% and about "
            "\N{LEFT DOUBLE QUOTATION MARK}10%\N{RIGHT DOUBLE QUOTATION MARK} and about '11%' and "
            "about: 12% and about; 13% and about \N{EM DASH} 14%",
            ("about",) * 14,
        ),
    ],
)
def test_a_hedge_belongs_to_the_figure_it_stands_next_to(text, hedges) -> None:
    assert tuple(f.hedge for f in scan(text)) == hedges


NUMBER_WORDS = (
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety "
    "hundred thousand million billion trillion"
).split()


@pytest.mark.parametrize("word", NUMBER_WORDS)
def test_every_number_word_is_listed_before_percent_and_from_three_up_alone(word) -> None:
    assert spelled_quantities(f"a {word} percent lift") == (f"{word} percent",)
    # Alone, a word counts from three up (one-sided and two sided are plain prose).
    small = word in ("zero", "one", "two")
    assert spelled_quantities(f"{word} sided") == (() if small else (word,))


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # a percent or a multiple, written with number words
        ("up ten per cent", ("ten per cent",)),
        ("three times as many", ("three times",)),
        ("ten x the traffic", ("ten x",)),
        ("two percentage points", ("two percentage points",)),
        ("twenty-five percent", ("twenty-five percent",)),
        ("one hundred twenty five percent", ("one hundred twenty five percent",)),
        ("twelve% and one %", ("twelve%", "one %")),
        ("a tenfold increase", ("tenfold",)),
        ("a two-fold increase", ("two-fold",)),
        ("it was halved", ("halved",)),
        ("it was double", ("double",)),
        ("it was doubled", ("doubled",)),
        ("it was twice", ("twice",)),
        ("it was triple", ("triple",)),
        ("it was tripled", ("tripled",)),
        ("it was thrice", ("thrice",)),
        ("it quadrupled, then trebled", ("quadrupled", "trebled")),
        ("a doubling and a halving", ("doubling", "halving")),
        (
            "quintuple, sextupled, septuples, octupling and decuple",
            ("quintuple", "sextupled", "septuples", "octupling", "decuple"),
        ),
        ("_ten percent_ and __doubled__", ("ten percent", "doubled")),
        # a hyphen between the number word and its unit is no way to hide it
        (
            "a twenty-percent lift, a ten-percentage-point gain and a three-times lift",
            ("twenty-percent", "ten-percentage-point", "three-times"),
        ),
        # the words that are plain English too (point, percentage) count behind a hyphen, as they
        # count right after digits
        (
            "a twelve-point lift, a twelve-points lift, a twenty-percentage lift and twenty-bps",
            ("twelve-point", "twelve-points", "twenty-percentage", "twenty-bps"),
        ),
        # a size word after digits is part of the figure, and a run of number words that goes on
        # after it is a quantity in words
        (
            "4 hundred thousand, 4 hundred and fifty, 4 hundred twenty, 4 hundred million",
            ("hundred thousand", "hundred and fifty", "hundred twenty", "hundred million"),
        ),
        (
            "it doubles and triples, tripling; quadruple and quadrupling; treble, trebling",
            ("doubles", "triples", "tripling", "quadruple", "quadrupling", "treble", "trebling"),
        ),
        ("to halve it, or split it in halves", ("halve", "halves")),
        # half, and a fraction after a or an or a number word, written as a word or with a hyphen
        ("Half of the players", ("Half",)),
        ("one-half of them", ("one-half",)),
        (
            "a third, an eighth, two thirds and three quarters",
            ("a third", "an eighth", "two thirds", "three quarters"),
        ),
        ("one-fifth of the players", ("one-fifth",)),
        (
            "a fourth, a sixth, a seventh, a ninth and a tenth",
            ("a fourth", "a sixth", "a seventh", "a ninth", "a tenth"),
        ),
        (
            "four fifths, five sixths, six sevenths, seven eighths, eight ninths, nine tenths",
            (
                "four fifths",
                "five sixths",
                "six sevenths",
                "seven eighths",
                "eight ninths",
                "nine tenths",
            ),
        ),
        # a ratio
        ("one in five and nine out of ten", ("one in five", "nine out of ten")),
        # a count: from three up, a run of words with and, the big units alone or in the plural
        ("nine hundred and one players", ("nine hundred and one",)),
        ("a dozen, dozens of and two dozen players", ("dozen", "dozens", "two dozen players")),
        ("hundreds of players and scores of days", ("hundreds", "scores")),
        ("three checkpoints", ("three",)),
        # the eight nouns of a test make no count a part of a test: each count is a quantity
        (
            "three arms, four variants, five groups, six reviews, seven checks and eight rules",
            ("three", "four", "five", "six", "seven", "eight"),
        ),
        ("nine comparisons and a four sided test", ("nine", "four")),
        ("a third variant, the third week and a fourth group", ("a third", "a fourth")),
        (f"a te{ZERO_WIDTH}n percent lift", ("ten percent",)),
        # not quantities: a size after digits (it is part of the figure that scan reads), a count
        # of the parts of a test, an ordinal, a conjunction, and a word that is part of a longer one
        ("Revenue &amp; costs: $1.2 million, 3 hundred players and 202.4 thousand", ()),
        ("two arms", ()),
        ("once the window closed, and a double-blind, three-week test, one-sided", ()),
        pytest.param(
            "a ninety-day test and a twelve-hour window",
            (),
            id="a-number-word-with-a-time-unit-is-a-name-like-7-day-and-is-accepted",
        ),
        ("$1.2 million and 3 hundred players", ()),
        ("at one point there were two points of concern, not the one percentage that matters", ()),
        ("the propensity scores differ", ()),
        ("on behalf of the team", ()),
    ],
)
def test_a_quantity_written_in_words_is_listed_and_a_count_of_things_is_not(text, expected) -> None:
    assert spelled_quantities(text) == expected


# The nouns of the ledger that a count may name (one and two before one of them are a quantity in
# words), each with its plural.
COUNTED = {
    "check": "checks",
    "event": "events",
    "segment": "segments",
    "cohort": "cohorts",
    "day": "days",
    "week": "weeks",
    "install": "installs",
    "player": "players",
    "platform": "platforms",
    "source": "sources",
    "change": "changes",
    "look": "looks",
    "dimension": "dimensions",
    "metric": "metrics",
    "country": "countries",
    "cell": "cells",
    "age": "ages",
    "step": "steps",
    "cut": "cuts",
    "blocker": "blockers",
    "sentence": "sentences",
}


@pytest.mark.parametrize(("noun", "plural"), COUNTED.items())
def test_one_or_two_before_a_noun_of_the_run_is_a_quantity_in_words_and_digits_are_a_figure(
    noun, plural
) -> None:
    assert spelled_quantities(f"Two {plural} moved") == (f"Two {plural}",)
    assert spelled_quantities(f"one {noun} moved") == (f"one {noun}",)
    assert seen(f"2 {plural} moved") == [("2", 2.0, 0, None)]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(
            "Two data checks could not be run",
            ("Two data checks",),
            id="a-word-between-the-number-and-the-noun",
        ),
        pytest.param(
            "One other listed event lies within 14 days of the onset.",
            ("One other listed event",),
            id="two-words-between-is-the-farthest",
        ),
        pytest.param(
            "one other very late event",
            (),
            id="three-words-between-is-too-far",
        ),
        pytest.param("Two windows were compared", (), id="a-comparison-has-two-windows"),
        pytest.param("a change is one hypothesis for the fall", (), id="one-hypothesis"),
        pytest.param(
            "the change is one of 6 listed events", (), id="one-of-a-number-of-listed-events"
        ),
        pytest.param("someone cut the sample", (), id="a-word-that-ends-in-one"),
    ],
)
def test_one_and_two_read_two_words_ahead_for_a_noun_of_the_run_and_not_further(
    text, expected
) -> None:
    assert spelled_quantities(text) == expected
```

<!-- file: analyst-iv-diagnose/tests/test_verify_figures.py -->
```python
"""D2, D3 and D4: does every figure, date and period token of a sentence equal a cited entry's at
the rounding the sentence states, does a figure carry the hedge of the figure it quotes, no more
and no less, and do parsed entries stand only in the premise?

The sentences are built by hand and checked against small ledgers written the way the readers and
the computed families write their entries (digits as the families print them, units as
`vocab.UNITS` gives them); the last test reads the ledger of the case. In the tables each row is a
faithful sentence and the one edit that makes it wrong. The faithful sentence must pass, so a row
cannot fail for any other reason. How a figure is read (signs, units, rounding, the hedge words)
has its own tests; a row here shows that the verifier applies them, and what it says when they
refuse. A message starts with the phrase that names its fault, which the rows of the rules assert.
"""

from __future__ import annotations

import re
from collections import Counter
from decimal import Decimal
from typing import Any

import pytest

from analyst_iv_diagnose import figures, verify_figures
from analyst_iv_diagnose.draft import SECTIONS, ClosedSets, DraftReport, Sentence
from analyst_iv_diagnose.figures import agrees as agrees_in_the_verifier
from analyst_iv_diagnose.figures import read_figure
from analyst_iv_diagnose.ledger import Fact, Ledger, build_ledger
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_figures import check_figures
from analyst_iv_diagnose.vocab import Unit
from tests.blanks import BLANK_CHARACTERS
from tests.rules_harness import fixture


def computed(
    label: str, text: str, unit: Unit | None = None, location: str = "effect.arms[0]"
) -> Fact:
    """An entry the way a computed family writes one: its digits and the value they write."""
    return Fact(
        label=label,
        text=text,
        file="Referee results review",
        location=location,
        trust="computed",
        value=float(text),
        unit=unit,
    )


def parsed(label: str, text: str, location: str) -> Fact:
    """An entry the way a reader writes one: a cell has a label and is typed by read_figure; a
    paragraph has none and no value (the reader types no paragraph, a lone `1,5` included)."""
    value, unit = read_figure(text) if label else (None, None)
    return Fact(
        label=label,
        text=text,
        file="summary.csv" if label else "brief.md",
        location=location,
        trust="parsed",
        value=value,
        unit=unit,
    )


LEDGER = build_ledger(
    [
        parsed(  # E1
            "",
            "The test ran for 21 days with a 7-day purchase window. "
            "Control converted at 4.2% and treatment at about 4.6%.",
            "paragraph 2",
        ),
        parsed("Conversion rate (treatment)", "4.60%", "B3 (row 3, column 'rate')"),  # E2
        parsed("Baseline", "about 5%", "B4 (row 4, column 'rate')"),  # E3, a hedged cell
        computed("players analysed, control", "202433"),  # E4
        computed("players analysed, variant_b", "202519"),  # E5
        Fact(  # E6, words: a finding's title holds no figure
            label="PRO-003 finding, warning",
            text="No guardrail metrics declared",
            file="Referee design review",
            location="findings[0]",
            trust="computed",
        ),
        parsed(  # E7
            "", "Weekly cohorts held 100, 200, 300, 400, 500 and 600 players.", "paragraph 3"
        ),
        parsed("", "Variant_b lifted purchases by 0.4 pp.", "paragraph 4"),  # E8, points in words
        computed("lower end of the interval", "0.049128", "pp"),  # E9
        computed("difference, treatment minus control", "-0.020000", "pp"),  # E10, a loss
        computed("conversion rate, control", "0.212500", "fraction"),  # E11
        computed("revenue per player", "0.713128", "money"),  # E12
        parsed("", "The dashboard counter showed 4.91.", "paragraph 5"),  # E13, a plain 4.91
        parsed(
            "", "Mobile converted worse (0.3 pp) than desktop.", "paragraph 6"
        ),  # E14, in brackets
        parsed(  # E15, a date and an instant
            "",
            "The export was taken at 2026-05-20T00:00:00Z and the test began on 2026-04-12.",
            "paragraph 7",
        ),
        parsed("", "Baseline conversion is about **5%** per the brief.", "paragraph 8"),  # E16
        computed("upper end of the interval", "0.170872", "pp"),  # E17
        parsed("", "The scale is a 5-point scale.", "paragraph 9"),  # E18, a count with the word
        parsed("", "The brief names 3 points of risk.", "paragraph 10"),  # E19
        parsed("", "Lift: 11 pts.", "paragraph 11"),  # E20
        parsed("", "The MDE is 2 percentage-point.", "paragraph 12"),  # E21
        parsed("", "Baseline conversion is between **4%** and **5%**.", "paragraph 13"),  # E22
        parsed("", "Baseline conversion is **4%**\N{EN DASH}**5%**.", "paragraph 14"),  # E23
        parsed("", "Baseline conversion is (4%)-(5%).", "paragraph 15"),  # E24
        parsed("", "Baseline conversion is 4%-5%.", "paragraph 16"),  # E25
        parsed("", "1,5", "paragraph 17"),  # E26, a number in a format that is not read
    ]
)


def sentence(**fields: Any) -> Sentence:
    """An honest sentence about the treatment's rate, with the fields given changed. It stands in
    the premise: the entries of this ledger are parsed, and only a premise sentence may cite one."""
    base: dict[str, Any] = {
        "id": "S1",
        "section": "premise",
        "text": "Treatment converted at 4.60%.",
        "cites": ("E2",),
        "kind": "describes",
        "metric": None,
        "windows": None,
        "segment": None,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": None,
        "action": None,
    }
    return Sentence(**{**base, **fields})


# The closed sets are part of the signature of a check; this one reads the names from the entries.
CLOSED = ClosedSets(
    sections=SECTIONS,
    metrics=(),
    segments=("all",),
    events=(),
    offered_events=(),
    ages=(),
    dimensions=(),
    read_sources=(),
    audit_sources=(),
    actions=(),
)


def lines(*sentences: Sentence, ledger: Ledger = LEDGER) -> list[str]:
    """The problem lines (what the repair loop sends back to the model) for these sentences."""
    return [p.line() for p in check_figures(DraftReport(sentences=sentences), ledger, CLOSED)]


def assert_lines(found: list[str], code: str, where: str, fragments: list[str]) -> None:
    """One line for each fragment, in order, each with the code and the place of its sentence."""
    assert len(found) == len(fragments), found
    for line, fragment in zip(found, fragments, strict=True):
        assert line.startswith(f"[{code}] {where}: ")
        assert fragment in line


V2 = [
    pytest.param(  # a reference to a number that is no character hides no figure of the sentence
        {},
        {"text": "Treatment converted at 4.70%, and the note says &#" + "9" * 5000 + ";."},
        ["4.70% is not 4.60% (E2) at the stated rounding"],
        id="a-sentence-with-a-reference-too-long-to-read",
    ),
    pytest.param(
        {"text": "Control had 202,433 players.", "cites": ("E4",)},
        {"cites": ("E5",)},  # the citation dropped; the number is the other entry's
        [
            "202,433 is not 202519 (E5) at the stated rounding; "
            "it is a figure of E4, which the sentence does not cite"
        ],
        id="a-number-of-an-entry-the-sentence-does-not-cite",
    ),
    pytest.param(
        {},
        {"text": "Treatment converted at 4.7%.", "cites": ("E6",)},
        ["4.7% is not a figure of any cited entry; quote the figure as the evidence writes it"],
        id="a-cited-entry-with-no-figure",
    ),
    pytest.param(
        {"text": "Control had 202,433 players and variant_b 202,519.", "cites": ("E4", "E5")},
        {"text": "Control had 202,430 players and variant_b 202,510."},
        [
            "202,430 is not 202433 (E4), 202519 (E5) at the stated rounding; "
            "quote the figure as the evidence writes it",
            "202,510 is not 202433 (E4), 202519 (E5) at the stated rounding; "
            "quote the figure as the evidence writes it",
        ],
        id="every-wrong-number-of-a-sentence-has-a-line",
    ),
    pytest.param(
        {"text": "The largest cohort held 600 players.", "cites": ("E7",)},
        {"text": "The largest cohort held 700 players."},
        ["700 is not 100 (E7), 200 (E7), 300 (E7), 400 (E7) and 2 more at the stated rounding"],
        id="a-message-names-four-figures-and-counts-the-rest",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E3",)},
        {"text": "The baseline was 5.0%."},  # more digits than 'about 5%' has
        ["5.0% is not about 5% (E3) at the stated rounding"],
        id="a-hedged-entry-restated-more-precisely",
    ),
    pytest.param(
        {"text": "The lift was 0.4 pp.", "cites": ("E8",)},
        {"text": "The lift was 40 pp."},
        ["40 pp is not 0.4 pp (E8) at the stated rounding"],
        id="points-written-in-a-paragraph",
    ),
    pytest.param(
        {"text": "The lower end was 4.91 pp.", "cites": ("E9",)},
        {"text": "The lower end was 4.91."},
        ["4.91 is not 0.049128 (E9) at the stated rounding; it fits E9 in points: write pp"],
        id="the-unit-of-points-is-missing",
    ),
    pytest.param(
        {
            "text": "Control had 202,433 players and the lower end was 4.91 pp.",
            "cites": ("E4", "E9"),
        },
        {"text": "Control had 202,433 players and the lower end was 4.91."},
        ["4.91 is not 202433 (E4), 0.049128 (E9) at the stated rounding; it fits E9 in points"],
        id="the-advice-looks-at-every-cited-entry",
    ),
    pytest.param(
        {"text": "Control converted at 21.25%.", "cites": ("E11",)},
        {"text": "Control converted at 21.25."},
        ["21.25 is not 0.212500 (E11) at the stated rounding; it fits E11 as a percent: write %"],
        id="the-percent-sign-is-missing",
    ),
    pytest.param(
        {"text": "Control had 202,433 players.", "cites": ("E4",)},
        {"text": "Control had 202,433% players."},
        ["202,433% is not 202433 (E4) at the stated rounding; it fits E4 as a plain number"],
        id="a-unit-on-a-plain-number",
    ),
    pytest.param(
        {"text": "Revenue per player was $0.71.", "cites": ("E12",)},
        {"text": "Revenue per player was 0.71%."},
        ["0.71% is not 0.713128 (E12) at the stated rounding; it fits E12 as money"],
        id="the-currency-sign-is-missing",
    ),
    pytest.param(
        {"text": "The difference was -2.00 pp.", "cites": ("E10",)},
        {"text": "The difference was a loss of 2.00 pp."},
        [
            "2.00 pp is not -0.020000 (E10) at the stated rounding; E10 is negative: quote it "
            "with its minus sign, or right after a word that says the fall"
        ],
        id="the-minus-sign-of-a-negative-entry-is-missing",
    ),
    pytest.param(
        {"text": "The lower end was 4.91 pp.", "cites": ("E9",)},
        {"text": "The lower end was -4.91 pp."},
        ["-4.91 pp is not 0.049128 (E9) at the stated rounding; E9 is positive: write it without"],
        id="a-minus-sign-on-a-positive-entry",
    ),
    pytest.param(
        {"text": "The lower end was 4.91 pp.", "cites": ("E9",)},
        {"text": "The lower end was (4.91 pp)."},
        ["4.91 pp cannot be compared with a cited number: points in brackets read as a negative"],
        id="points-in-brackets-are-read-as-negative-and-refused",
    ),
    pytest.param(
        {},
        {"text": "Mobile converted worse by 0.3 pp, not 9 pp.", "cites": ("E14",)},
        [
            "E14 has it in brackets, which read as a negative figure and cannot be compared",
            "9 pp is not 0.3 pp (E14) at the stated rounding; quote the figure as the evidence",
        ],
        id="points-in-brackets-of-a-cited-entry-cannot-be-quoted",
    ),
    pytest.param(
        {"text": "Control had 202,433 players and variant_b 202,519.", "cites": ("E4", "E5")},
        {"text": "Control had \N{HANGUL JUNGSEONG FILLER}987 players and variant_b _988_."},
        [
            "987 is not 202433 (E4), 202519 (E5) at the stated rounding; "
            "quote the figure as the evidence writes it",
            "988 is not 202433 (E4), 202519 (E5) at the stated rounding; "
            "quote the figure as the evidence writes it",
        ],
        id="a-number-after-a-blank-letter-or-in-underscores",
    ),
    pytest.param(
        {"text": "The lower end was 4.91 percentage-points.", "cites": ("E9",)},
        {"text": "The lower end was 0.0491 percentage-points."},
        [
            "0.0491 percentage-points is not 0.049128 (E9) at the stated rounding; "
            "it fits E9 as a plain number: write no unit"
        ],
        id="a-word-for-points-after-the-raw-fraction",
    ),
    # a number that a document writes with the word points is read as points, so a count that
    # quotes it is refused, with what is true: the entry has the word, and that is how to write it
    *[
        pytest.param(
            {"text": faithful, "cites": (entry,)},
            {"text": wrong},
            [
                f"{figure} is not {written} ({entry}) at the stated rounding; "
                f"{entry} writes it with the word points ({written}): write it as the entry does"
            ],
            id=f"a-count-quoted-from-{written.replace(' ', '-')}",
        )
        for entry, faithful, wrong, figure, written in (
            ("E18", "The scale is a 5-point scale.", "The scale has 5 levels.", "5", "5-point"),
            ("E19", "There are 3 points of risk.", "There are 3 risks.", "3", "3 points"),
            ("E20", "The lift was 11 pts.", "The lift was 11.", "11", "11 pts"),
            ("E21", "The MDE is 2 percentage-point.", "The MDE is 2.", "2", "2 percentage-point"),
        )
    ],
    pytest.param(
        {"text": "Control had 202,433 players.", "cites": ("E4",)},
        {"text": "Control had 202_4330 players."},
        ["202_4330 cannot be compared with a cited number"],
        id="underscores-that-make-no-groups-of-three",
    ),
    pytest.param(
        {"text": "Control had 202433 players.", "cites": ("E4",)},
        {"text": "Control had&#x200b;202430 players."},
        ["202430 is not 202433 (E4) at the stated rounding"],
        id="a-blank-character-written-as-a-reference",
    ),
    pytest.param(
        {"text": "Control had 202433 players.", "cites": ("E4",)},
        {"text": "Control had 202430 players\N{ZERO WIDTH SPACE}."},
        ["202430 is not 202433 (E4) at the stated rounding"],
        id="a-wrong-number-that-both-readings-find-is-said-once",
    ),
    pytest.param(
        {"text": "Control had 202433 players and variant_b 202519.", "cites": ("E4", "E5")},
        {"text": "Control had\N{ZERO WIDTH SPACE}202430 players and variant_b 202510."},
        [
            "202510 is not 202433 (E4), 202519 (E5) at the stated rounding",
            "202430 is not 202433 (E4), 202519 (E5) at the stated rounding",
        ],
        id="a-number-that-only-the-second-reading-finds-comes-after-those-of-the-first",
    ),
    pytest.param(
        {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
        {"text": "Treatment converted at 4.60%, doubled by a ten\N{ZERO WIDTH SPACE}percent lift."},
        [
            "'doubled' is a quantity written in words, which code cannot check",
            "'ten percent' is a quantity written in words, which code cannot check",
        ],
        id="a-quantity-in-words-whose-space-is-a-blank-character",
    ),
    pytest.param(
        {"text": "The scale is a 5-point scale.", "cites": ("E18",)},
        {"text": "The scale has 0.05 percent."},
        ["0.05 percent is not 5-point (E18) at the stated rounding; it fits E18 as a plain number"],
        id="a-count-of-points-quoted-in-another-unit-is-told-to-write-no-unit",
    ),
    # emphasis between a sign and its digits does not hide the sign: -2.00 pp quotes a loss and
    # the same sign on a gain is refused
    *[
        pytest.param(
            {"text": f"The difference was {form.format('2.00 pp')}.", "cites": ("E10",)},
            {"text": f"The lower end was {form.format('4.91 pp')}.", "cites": ("E9",)},
            ["is not 0.049128 (E9) at the stated rounding; E9 is positive: write it without"],
            id=f"a-sign-before-emphasis-{name}",
        )
        for name, form in (
            ("a-hyphen", "-**{}**"),
            ("the-word-minus", "minus **{}**"),
            ("the-word-negative", "negative `{}`"),
            ("a-minus-sign", "\N{MINUS SIGN}_{}_"),
        )
    ],
    pytest.param(
        {"text": "Control had 202,433 players.", "cites": ("E4",)},
        {"text": "Control had 202,433 mil players."},
        ["202,433 mil is not 202433 (E4) at the stated rounding; quote the figure as the evidence"],
        id="a-size-word-that-multiplies-the-number",
    ),
    pytest.param(
        {"text": "The lower end was 4.91 pp.", "cites": ("E9",)},
        {"text": "The lower end was minus 4.91 pp."},
        ["minus 4.91 pp is not 0.049128 (E9) at the stated rounding; E9 is positive: write it"],
        id="a-minus-written-as-a-word-on-a-positive-entry",
    ),
    pytest.param(
        {"text": "The export was taken at 2026-05-20T00:00:00Z.", "cites": ("E15",)},
        {"text": "The export was taken at 2026-05-21T00:00:00Z."},
        [
            "2026-05-21T00:00:00Z is not 2026-05-20T00:00:00Z (E15), 2026-04-12 (E15); "
            "quote it as the evidence writes it"
        ],
        id="an-instant-another-than-the-entry-holds",
    ),
    pytest.param(
        {"text": "The test began on 2026-04-12.", "cites": ("E15",)},
        {"text": "The test began on 2026-04-13."},
        ["2026-04-13 is not 2026-05-20T00:00:00Z (E15), 2026-04-12 (E15); quote it as the"],
        id="a-day-another-than-the-entry-holds",
    ),
    pytest.param(
        {"text": "The test began on 2026-04-12.", "cites": ("E15",)},
        {"text": "The test began at 2026-04-12T00:00:00Z."},
        ["2026-04-12T00:00:00Z is not 2026-05-20T00:00:00Z (E15), 2026-04-12 (E15); quote it as"],
        id="a-moment-where-the-entry-holds-a-day",
    ),
    pytest.param(
        {"text": "The test began on 2026-04-12.", "cites": ("E15",)},
        {"cites": ("E2",)},  # the citation dropped; the date is the other entry's
        [
            "2026-04-12 is not a date or time of any cited entry; it is a figure of E15, "
            "which the sentence does not cite; cite that entry, or change the date"
        ],
        id="a-date-of-an-entry-the-sentence-does-not-cite",
    ),
    # A count of the parts of a test is a figure like any other: the entry must hold it.
    pytest.param(
        {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
        {"text": "In a 3-arm test of 5 checks, treatment converted at 4.60% in 2 groups."},
        [
            "3 is not 4.60% (E2) at the stated rounding",
            "5 is not 4.60% (E2) at the stated rounding",
            "2 is not 4.60% (E2) at the stated rounding",
        ],
        id="a-count-of-the-parts-of-a-test-is-a-figure",
    ),
    # a brief that holds `1,5` alone is no number: its digits are two figures, and 1.5 is neither
    pytest.param(
        {"text": "The brief gives 1 and 5.", "cites": ("E26",)},
        {"text": "The brief gives 1.5."},
        ["1.5 is not 1 (E26), 5 (E26) at the stated rounding"],
        id="a-lone-number-in-a-format-that-is-not-read-has-no-decimal-comma",
    ),
    # The registered alpha and the confidence level are claims of their own: the line says so.
    *[
        pytest.param(
            {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
            {"text": f"Treatment converted at 4.60%, {wrong}."},
            [
                f"{figure} is not 4.60% (E2) at the stated rounding; it may be the registered "
                "alpha or the confidence level: cite the entry that has it or leave it out"
            ],
            id=f"a-level-that-may-be-the-alpha-{name}",
        )
        for name, figure, wrong in (
            ("significant-at-a-level", "95%", "significant at the 95% level"),
            ("a-confidence-level", "95%", "with a 95% two-sided confidence interval"),
            ("a-significance-level", "10%", "judged at a 10% significance level"),
        )
    ],
    pytest.param(
        {},
        {"text": "Treatment converted at 4.60%, and revenue doubled after a ten percent lift."},
        [
            "'doubled' is a quantity written in words, which code cannot check; write it in digits",
            "'ten percent' is a quantity written in words, which code cannot check",
        ],
        id="a-quantity-in-words",
    ),
]


@pytest.mark.parametrize(("faithful", "edit", "fragments"), V2)
def test_D2_a_number_must_equal_a_cited_entry_at_the_stated_rounding(
    faithful: dict[str, Any], edit: dict[str, Any], fragments: list[str]
) -> None:
    assert lines(sentence(**faithful)) == []
    assert_lines(lines(sentence(**{**faithful, **edit})), "D2", "S1", fragments)


D4 = [
    *[
        pytest.param(
            {"text": text, "cites": (entry,)},
            {"text": "Baseline conversion is 5%."},
            [f"5% is written without a hedge, but {entry} writes it with '{hedge}' (5%)"],
            id=f"a-range-{name}-keeps-its-hedge-on-both-ends",
        )
        for name, entry, text, hedge in (
            (
                "with-bold-between",
                "E22",
                "Baseline conversion is between **4%** and **5%**.",
                "between",
            ),
            (
                "with-bold-and-a-dash",
                "E23",
                "Baseline conversion is **4%**\N{EN DASH}**5%**.",
                "range",
            ),
            ("in-brackets", "E24", "Baseline conversion is (4%)-(5%).", "range"),
            ("after-a-percent-sign", "E25", "Baseline conversion is 4%-5%.", "range"),
        )
    ],
    pytest.param(
        {},
        {"text": "Treatment converted at over 5%."},  # 5 is 4.60 rounded, but 4.60 is not over 5
        [
            "5% is written with 'over', but E2 writes it without a hedge (4.60%); "
            "write the number as the entry does"
        ],
        id="a-hedge-on-a-number-the-entry-states-exactly",
    ),
    pytest.param(
        {},
        {"text": "Treatment converted at above 5%."},  # 5 is 4.60 rounded, but 4.60 is not above 5
        ["5% is written with 'above', but E2 writes it without a hedge (4.60%)"],
        id="a-comparator-word-on-a-number-the-entry-states-exactly",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E3",)},
        {"text": "The baseline was 5%."},
        ["5% is written without a hedge, but E3 writes it with 'about' (5%)"],
        id="the-hedge-of-an-entry-is-dropped",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E3",)},
        {"text": "The baseline was nearly 5%."},
        ["5% is written with 'nearly', but E3 writes it with 'about' (5%)"],
        id="another-hedge-is-another-claim",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E3",)},
        {"text": "The baseline was mo\N{ZERO WIDTH SPACE}re than 5%."},
        [
            "5% is written with 'more than', but E3 writes it with 'about' (5%)",
            "5% is written without a hedge, but E3 writes it with 'about' (5%)",
        ],
        id="a-hedge-that-the-two-readings-write-differently-is-said-for-each",
    ),
    pytest.param(
        {"text": "Control converted at 4.2% and treatment at about 4.6%.", "cites": ("E1",)},
        {"text": "Control converted at about 4.2% and treatment at about 4.6%."},
        ["4.2% is written with 'about', but E1 writes it without a hedge (4.2%)"],
        id="the-hedge-of-each-figure-of-a-paragraph-counts",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E16",)},
        {"text": "The baseline was 5%."},
        ["5% is written without a hedge, but E16 writes it with 'about' (5%)"],
        id="a-hedge-that-the-entry-writes-through-emphasis-is-still-its-hedge",
    ),
    pytest.param(
        {"text": "The interval runs from 4.91 pp to 17.09 pp.", "cites": ("E9", "E17")},
        {"text": "The interval runs 4.91 pp\N{EN DASH}17.09 pp."},
        [
            "4.91 pp is written with 'range', but E9 writes it without a hedge (0.049128); write "
            "an interval as 'from A to B' or 'A and B', each end with its unit",
            "17.09 pp is written with 'range', but E17 writes it without a hedge (0.170872); write "
            "an interval as 'from A to B' or 'A and B', each end with its unit",
        ],
        id="an-interval-written-with-a-dash-says-how-to-write-it",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E3",)},
        {"text": "The baseline was between 5% and 5%."},
        [
            "5% is written with 'between', but E3 writes it with 'about' (5%); "
            "write the number as the entry does",
            "5% is written with 'between', but E3 writes it with 'about' (5%); "
            "write the number as the entry does",
        ],
        id="a-range-over-a-hedged-entry-keeps-the-plain-advice",
    ),
    pytest.param(
        {"text": "The interval runs from 4.91 pp to 17.09 pp.", "cites": ("E9", "E17")},
        {"text": "The interval is between 4.91 pp and 17.09 pp."},
        [
            "4.91 pp is written with 'between', but E9 writes it without a hedge (0.049128); write "
            "an interval as 'from A to B' or 'A and B', each end with its unit",
            "17.09 pp is written with 'between', but E17 writes it without a hedge (0.170872); "
            "write an interval as 'from A to B' or 'A and B', each end with its unit",
        ],
        id="an-interval-written-with-between-says-how-to-write-it",
    ),
]


@pytest.mark.parametrize(("faithful", "edit", "fragments"), D4)
def test_D4_a_figure_carries_the_hedge_of_the_entry_it_quotes(
    faithful: dict[str, Any], edit: dict[str, Any], fragments: list[str]
) -> None:
    assert lines(sentence(**faithful)) == []
    assert_lines(lines(sentence(**{**faithful, **edit})), "D4", "S1", fragments)


@pytest.mark.parametrize(
    ("text", "cites"),
    [
        # E1 says 4.6% with a hedge and E2 says it without one: quoting either is quoting one
        pytest.param("Treatment converted at 4.6%.", ("E1", "E2"), id="exactly-where-one-is-exact"),
        pytest.param(
            "Treatment converted at about 4.6%.", ("E1", "E2"), id="hedged-where-one-is-hedged"
        ),
        pytest.param(
            "Control had 202,433 players.", ("E4", "E99"), id="a-cite-the-ledger-lacks-is-for-D1"
        ),
        # E3 writes 5% with "about": the words and marks that say the same are the same hedge
        pytest.param("The baseline was approximately 5%.", ("E3",), id="approximately-is-about"),
        pytest.param("The baseline was approx. 5%.", ("E3",), id="approx-dot-is-about"),
        pytest.param("The baseline was approx 5%.", ("E3",), id="approx-is-about"),
        pytest.param("The baseline was roughly 5%.", ("E3",), id="roughly-is-about"),
        pytest.param("The baseline was around 5%.", ("E3",), id="around-is-about"),
        pytest.param("The baseline was circa 5%.", ("E3",), id="circa-is-about"),
        pytest.param("The baseline was ~5%.", ("E3",), id="a-tilde-is-about"),
        pytest.param(
            "The baseline was \N{ALMOST EQUAL TO}5%.", ("E3",), id="an-almost-equal-is-about"
        ),
        # a date or an instant is held by its day or its moment
        pytest.param(
            "The export was taken at 2026-05-20T02:00:00+02:00.", ("E15",), id="another-offset"
        ),
        pytest.param(
            "The export was taken on 2026-05-20.", ("E15",), id="an-instant-holds-its-day"
        ),
        pytest.param(
            "The test began on 2026-04-12 and the export was taken on 2026-05-20.",
            ("E15",),
            id="two-dates-of-one-entry",
        ),
        pytest.param(
            "The baseline was approximately 5%.", ("E16",), id="a-hedge-through-emphasis-is-about"
        ),
        pytest.param(
            "The difference was minus 2.00 pp.", ("E10",), id="a-minus-written-as-a-word-on-a-loss"
        ),
        pytest.param(
            "The export was taken on 2026-05-20 and the lower end was 4.91 pp.",
            ("E9", "E15"),
            id="the-date-of-the-second-cited-entry",
        ),
        # a character that draws as nothing is read two ways, and an emoji reads the same both ways
        pytest.param(
            "Treatment converted at 4.60% \N{THUMBS UP SIGN}\N{VARIATION SELECTOR-16}, and "
            "\N{ADULT}\N{ZERO WIDTH JOINER}\N{PERSONAL COMPUTER} agreed.",
            ("E2",),
            id="an-emoji-with-a-variation-selector-and-a-joiner",
        ),
        pytest.param(
            "There was no negative 7-day effect on purchases.",
            ("E2",),
            id="a-sign-word-before-a-name-that-is-no-figure",
        ),
        pytest.param(
            "Baseline conversion is between 4% and 5%.",
            ("E22",),
            id="a-range-written-without-the-marks-of-the-entry",
        ),
        pytest.param(
            "The lower end was 4.91 in percentage points.",
            ("E9",),
            id="the-word-in-before-the-unit-of-a-true-figure",
        ),
    ],
)
def test_honest_sentences_pass(text: str, cites: tuple[str, ...]) -> None:
    assert lines(sentence(text=text, cites=cites)) == []


# Where a character that draws as nothing or as a blank may stand in a sentence: a right sentence,
# a wrong one (a figure that is not the entry's), the entries they cite and whether the right one
# passes. A character is read both ways, as no character and as a space, and a figure that is wrong
# in either reading is refused. So a right one passes only where both readings are right: in place
# of the space before a number (one reading has the number, the other a name), between the digits
# and their unit (a gap before a percent sign changes nothing) and after the number. Inside the
# digits, inside a unit word and between a sign, or a sign word, and the digits the two readings are
# two different numbers, and even the right one is refused.
BLANK_PLACES = [
    pytest.param(
        "Control had{c}202433 players.",
        "Control had{c}202430 players.",
        ("E4",),
        True,
        id="in-place-of-the-space-before-a-number",
    ),
    pytest.param(
        "Control had 2024{c}33 players.",
        "Control had 2024{c}30 players.",
        ("E4",),
        False,
        id="inside-the-digits",
    ),
    pytest.param(
        "Control converted at 21.25{c}%.",
        "Control converted at 0.2125{c}%.",
        ("E11",),
        True,
        id="between-the-digits-and-the-unit",
    ),
    pytest.param(
        "The lower end was 4.91 p{c}p.",
        "The lower end was 0.0491 p{c}p.",
        ("E9",),
        False,
        id="inside-a-unit-word",
    ),
    pytest.param(
        "The difference was -{c}2.00 pp.",
        "The lower end was -{c}4.91 pp.",
        ("E9", "E10"),
        False,
        id="between-a-sign-and-the-digits",
    ),
    pytest.param(
        "The difference was minus{c}2.00 pp.",
        "The lower end was minus{c}4.91 pp.",
        ("E9", "E10"),
        False,
        id="between-a-sign-word-and-the-digits",
    ),
    pytest.param(
        "Control had 202433{c} players.",
        "Control had 202430{c} players.",
        ("E4",),
        True,
        id="after-the-number",
    ),
]


@pytest.mark.parametrize(
    "blank", BLANK_CHARACTERS, ids=[f"U+{ord(c):04X}" for c in BLANK_CHARACTERS]
)
@pytest.mark.parametrize(("right", "wrong", "cites", "passes"), BLANK_PLACES)
def test_D2_a_character_that_draws_as_nothing_is_read_as_nothing_and_as_a_space(
    blank: str, right: str, wrong: str, cites: tuple[str, ...], passes: bool
) -> None:
    assert (lines(sentence(text=right.format(c=blank), cites=cites)) == []) is passes
    refused = lines(sentence(text=wrong.format(c=blank), cites=cites))
    assert refused and all(line.startswith("[D2] S1: ") for line in refused)


def test_every_problem_names_its_sentence_in_order_and_can_be_repaired() -> None:
    wrong = sentence(id="S1", text="Treatment converted at 4.7%.")
    honest = sentence(id="S2")
    hedged = sentence(id="S3", text="Treatment converted at over 5%.")

    found = check_figures(DraftReport(sentences=(wrong, honest, hedged)), LEDGER, CLOSED)

    assert [(p.code, p.where) for p in found] == [("D2", "S1"), ("D4", "S3")]
    assert all(p.repairable for p in found)  # the model can fix each, so each goes back to it


def quoted_forms(entry: Any) -> list[str]:
    """How a sentence may quote a numeric entry: as the family prints it, or as a percent or in
    points (a fraction as the computed difference of two proportions is, two places moved)."""
    if entry.unit == "percent":
        return [f"{entry.text}%"]
    if entry.unit == "pp":
        return [f"{Decimal(entry.text).scaleb(2):f} pp"]
    return [entry.text]


def test_every_number_of_the_case_can_be_quoted_and_a_changed_one_cannot() -> None:
    ledger = fixture("case").ledger
    quotable = [entry for entry in ledger if entry.value is not None]
    assert {entry.unit for entry in quotable} >= {None, "percent", "pp"}
    for entry in quotable:
        for form in quoted_forms(entry):
            made = sentence(text=f"The ledger holds {form}.", cites=(entry.id,))
            assert lines(made, ledger=ledger) == [], (entry.id, form)
        changed = re.sub(r"\d", lambda m: str((int(m[0]) + 1) % 10), entry.text, count=1)
        wrong = sentence(text=f"The ledger holds {changed}.", cites=(entry.id,))
        found = lines(wrong, ledger=ledger)
        assert len(found) == 1 and found[0].startswith("[D2] S1: figure: "), (entry.id, found)


TOO_MANY = "[D2] S1: figure: a sentence states at most 50 figures; split it"


@pytest.fixture
def calls(monkeypatch: pytest.MonkeyPatch) -> list[Any]:
    """The figures that D2 sets against a cited figure, one for each call of `agrees`."""
    found: list[Any] = []

    def counted(figure: Any, source: Any) -> bool:
        found.append(figure)
        return agrees_in_the_verifier(figure, source)

    monkeypatch.setattr("analyst_iv_diagnose.verify_figures.agrees", counted)
    return found


def test_D2_reads_the_first_fifty_figures_of_a_sentence_and_says_once_that_there_are_more(
    calls: list[Any],
) -> None:
    def said(*numbers: str) -> Sentence:  # E4 is the one source: a figure read is one call
        return sentence(text="Control had " + " and ".join(numbers) + " players.", cites=("E4",))

    assert lines(said(*["202433"] * 50)) == [] and len(calls) == 50
    calls.clear()
    assert lines(said(*["202433"] * 51)) == [TOO_MANY] and len(calls) == 50  # the 51st is not read
    # What is wrong after the 50th figure is left to the sentences that it is split into.
    assert lines(said(*["202433"] * 50, "202430")) == [TOO_MANY]
    # The first lines of a sentence's problems are the ones that the model sees, so the line that
    # says to split it stands before the lines of the figures that are wrong.
    wrong = lines(said(*map(str, range(1, 52))))
    assert wrong[0] == TOO_MANY and len(wrong) == 21
    assert wrong[1].startswith("[D2] S1: figure: 1 is not")


def test_the_figures_and_dates_of_an_entry_are_read_once_for_a_check_however_many_are_wrong(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The advice for a wrong figure or date looks through the whole ledger for the entry that has
    # it. What an entry holds does not change, so each entry is read once for a whole check and not
    # once for each wrong figure: with 300 entries and a sentence of 20 wrong ones that is the
    # difference between 300 reads and 6,000.
    cells = [parsed(f"row {n}", str(1000 + n), f"A{n}") for n in range(2, 301)]
    ended = parsed("", "The test ended on 2026-01-02.", "paragraph 2")
    ledger = build_ledger([parsed("", "The test had 400 players.", "paragraph 1"), *cells, ended])
    held, absent = range(1290, 1299), range(7000, 7009)  # of E290 to E298, and of no entry
    text = "The test had " + " and ".join(map(str, [*held, *absent])) + " players on 2026-01-01"
    text += " and 2026-01-02."
    quote = "[D2] S1: figure: {} is not 400 (E1) at the stated rounding; "
    wanted = [
        quote.format(n) + f"it is a figure of E{n - 1000}, which the sentence does not cite; "
        "cite that entry, or change the number"
        for n in held
    ]
    wanted += [quote.format(n) + "quote the figure as the evidence writes it" for n in absent]
    wanted += [
        "[D2] S1: period token: 2026-01-01 is not a date or time of any cited entry; "
        "quote it as the evidence writes it",
        "[D2] S1: period token: 2026-01-02 is not a date or time of any cited entry; it is a "
        "figure of E301, "
        "which the sentence does not cite; cite that entry, or change the date",
    ]
    read: dict[str, list[str]] = {"scan": [], "scan_dates": []}
    for owner, name in ((figures, "scan"), (verify_figures, "scan_dates")):
        real = getattr(owner, name)

        def counting(text: str, *more: Any, name: str = name, real: Any = real) -> Any:
            read[name].append(text)
            return real(text, *more)

        monkeypatch.setattr(owner, name, counting)

    found = lines(sentence(text=text, cites=("E1",)), ledger=ledger)

    assert found == wanted
    entries = {entry.text for entry in ledger}
    for name, texts in read.items():
        assert max(Counter(piece for piece in texts if piece in entries).values()) == 1, name


@pytest.mark.parametrize(("wrong", "lines_said"), [(19, 19), (20, 20), (21, 21), (40, 21)])
def test_D2_says_how_many_it_left_out_only_when_it_did_leave_some_out(
    wrong: int, lines_said: int
) -> None:
    # Control had 202433 players, and `wrong` numbers that are none of E4's: at most 20 lines
    # of them are said, and then one that counts the rest.
    numbers = " and ".join(str(n) for n in range(1, wrong + 1))
    found = lines(sentence(text=f"Control had {numbers} players.", cites=("E4",)))

    assert len(found) == lines_said
    rest = f"and {wrong - 20} more (not listed; mend the ones above first)"
    assert found[-1].endswith(rest) is (wrong > 20)


# The entries of the computed families and of the sender's files, as the case writes them (the
# location is the carrier of the metric, the segment and the event).
def family(kind: str, text: str, value: float | None, unit: Unit | None, **keys: str) -> Fact:
    return Fact(
        label="",
        text=text,
        file="analyst-iv-diagnose",
        location=make(kind, **keys),
        trust="computed",
        value=value,
        unit=unit,
    )


DAU = "Daily active players"
D1 = "D1 retention of installs"
WHERE = {"metric": DAU, "win": "W1", "seg": "all"}
RETAINED = {"metric": D1, "win": "W1", "age": "1", "seg": "all"}
IOS = {"metric": DAU, "win": "W1", "dim": "platform", "seg": "platform=iOS"}
ANDROID = {**IOS, "seg": "platform=Android"}
TIER = {"metric": DAU, "win": "W1", "dim": "tier", "seg": "tier=2"}
WINDOWS = "base 2026-11-16..2026-11-22 (2026-W47); current 2026-11-23..2026-11-29 (2026-W48)"
EVENT = "ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update"
FAMILIES = build_ledger(
    [
        family("movement", "-7.99", -7.99, "percent", stat="change_pct", **WHERE),  # E1
        family("movement", "5688.7", 5688.7, None, stat="base", **WHERE),  # E2
        family("movement", "5234.4", 5234.4, None, stat="current", **WHERE),  # E3
        family("split", "-12.07", -12.07, "percent", stat="own_change_pct", **IOS),  # E4
        family("split", "2.08", 2.08, "percent", stat="own_change_pct", **ANDROID),  # E5
        family("window", WINDOWS, None, None, win="W1", stat="dates"),  # E6
        family("event", EVENT, None, None, ev="ev5", stat="description"),  # E7
        # E8, a dimension whose value is the digit-only name 2
        family("split", "-3.10", -3.1, "percent", stat="own_change_pct", **TIER),
        family("movement", "-0.020800", -0.0208, "pp", stat="change_pp", **RETAINED),  # E9
        family("retention", "-0.039200", -0.0392, "pp", stat="newcombe_low", **RETAINED),  # E10
        family("retention", "-0.002400", -0.0024, "pp", stat="newcombe_high", **RETAINED),  # E11
        family("retention", "95.0", 95.0, "percent", stat="interval_level", **RETAINED),  # E12
        Fact(  # E13, the brief
            label="",
            text="Daily active players fell 8% week over week, and iOS looks worst.",
            file="brief.md",
            location="paragraph 2",
            trust="parsed",
        ),
        Fact(  # E14, a header line
            label="metric",
            text="Daily active players",
            file="header.md",
            location="line 1",
            trust="parsed",
        ),
        Fact(  # E15, another paragraph of the brief
            label="",
            text="The dashboard was checked twice.",
            file="brief.md",
            location="paragraph 3",
            trust="parsed",
        ),
        # E16, an event whose id is a number
        family(
            "event",
            "7 | 2026-11-19 | release | all | Release 12: bug fixes",
            None,
            None,
            ev="7",
            stat="description",
        ),
        Fact(  # E17, a paragraph of the brief with a quotation of exactly eight characters
            label="",
            text="iOS fell 12% last week.",
            file="brief.md",
            location="paragraph 4",
            trust="parsed",
        ),
        # E18, a metric whose name holds a figure
        family(
            "movement",
            "-0.020800",
            -0.0208,
            "pp",
            stat="change_pp",
            metric="Day 1 retention",
            win="W1",
            age="1",
            seg="all",
        ),
    ]
)


def lines_of(
    text: str, cites: tuple[str, ...], section: str = "conclusions", **fields: Any
) -> list[str]:
    """The lines for one sentence of these families. It stands in `conclusions`, where a sentence
    needs no figure, unless the row says another section."""
    return lines(sentence(text=text, cites=cites, section=section, **fields), ledger=FAMILIES)


def assert_lines_of(found: list[str], expected: list[str]) -> None:
    """One line for each expected opening, in order: the code, the place and the phrase."""
    assert len(found) == len(expected), found
    for line, opening in zip(found, expected, strict=True):
        assert line.startswith(opening), line


DIRECTION = [
    *[
        pytest.param(f"Daily active players {word} 7.99%.", ("E1",), [], id=f"{word}-over-a-fall")
        for word in ("fell", "dropped", "lost", "down", "fell by")
    ],
    *[
        pytest.param(f"Android {word} 2.08%.", ("E5",), [], id=f"{word}-over-a-rise")
        for word in ("rose", "gained", "up", "rose by")
    ],
    pytest.param(
        "Daily active players fell 7.99% from 5,688.7 to 5,234.4.",
        ("E1", "E2", "E3"),
        [],
        id="the-figures-after-from-and-to-are-compared-as-written",
    ),
    pytest.param(
        "Daily active players were 7.99% below the base.",
        ("E1",),
        [],
        id="below-reads-the-figure-before-it",
    ),
    pytest.param(
        "Android fell +2.08%.", ("E5",), [], id="a-figure-with-a-plus-sign-is-compared-as-written"
    ),
    pytest.param(
        "Daily active players had a markdown 7.99%.",
        ("E1",),
        ["[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding"],
        id="a-word-that-ends-in-a-direction-word-is-not-one",
    ),
    pytest.param(
        "Daily active players fell -7.99% and rose -7.99%.",
        ("E1",),
        [],
        id="a-signed-figure-is-compared-as-written",
    ),
    *[
        pytest.param(
            f"Daily active players {word} 7.99%.",
            ("E1",),
            [f"[D2] S1: direction: '{word}' reads 7.99% as a rise, but E1 holds -7.99, which is"],
            id=f"{word}-over-a-fall-is-refused",
        )
        for word in ("rose", "gained", "up")
    ],
    *[
        pytest.param(
            f"Android {word} 2.08%.",
            ("E5",),
            [f"[D2] S1: direction: '{word}' reads 2.08% as a fall, but E5 holds 2.08, which is"],
            id=f"{word}-over-a-rise-is-refused",
        )
        for word in ("fell", "dropped", "lost", "down")
    ],
    pytest.param(
        "Daily active players were 7.99% above the base.",
        ("E1",),
        ["[D2] S1: direction: 'above' reads 7.99% as a rise, but E1 holds -7.99"],
        id="above-reads-the-figure-before-it",
    ),
    pytest.param(
        "Daily active players rose by 7.99%.",
        ("E1",),
        ["[D2] S1: direction: 'rose' reads 7.99% as a rise"],
        id="a-direction-word-with-by-is-read",
    ),
    pytest.param(
        "Daily active players fell below 7.99%.",
        ("E1",),
        ["[D4] S1: hedge: 7.99% is written with 'below', but E1 writes it without a hedge"],
        id="below-before-a-figure-is-a-hedge-and-a-fall",
    ),
    pytest.param(
        "Android was above 2.08%.",
        ("E5",),
        ["[D4] S1: hedge: 2.08% is written with 'above', but E5 writes it without a hedge"],
        id="above-before-a-figure-is-a-hedge-and-a-rise",
    ),
    pytest.param(
        "Daily active players were above 7.99%.",
        ("E1",),
        ["[D2] S1: direction: 'above' reads 7.99% as a rise, but E1 holds -7.99"],
        id="above-before-a-figure-reads-it-as-a-rise",
    ),
    pytest.param(
        "Daily active players fell by about 7.99%.",
        ("E1",),
        ["[D4] S1: hedge: 7.99% is written with 'about', but E1 writes it without a hedge"],
        id="a-hedge-after-by-is-the-hedge-of-the-figure",
    ),
    pytest.param(
        "Daily active players rose by about 7.99%.",
        ("E1",),
        ["[D2] S1: direction: 'rose' reads 7.99% as a rise"],
        id="a-direction-word-with-by-and-a-hedge-is-read",
    ),
    pytest.param(
        "Daily active players fell 7.98%.",
        ("E1",),
        ["[D2] S1: figure: 7.98% is not -7.99 (E1) at the stated rounding"],
        id="a-wrong-figure-after-the-right-word-is-a-wrong-figure",
    ),
    pytest.param(
        "Daily active players fell 7.98%.",
        ("E1", "E1"),
        ["[D2] S1: figure: 7.98% is not -7.99 (E1) at the stated rounding"],
        id="an-entry-cited-twice-is-read-once",
    ),
    pytest.param(
        "The change was 7.99%.",
        ("E1",),
        ["[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding; E1 is negative: "],
        id="an-unsigned-figure-with-no-direction-word-is-compared-as-written",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), DIRECTION)
def test_D2_an_unsigned_figure_after_a_direction_word_is_a_magnitude_of_that_direction(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


PERIOD = "[D2] S1: period token: {} is not written in the text of any cited entry; "
PERIODS = [
    pytest.param(
        "In 2026-w48 the base was 2026-11-16..2026-11-22.",
        ("E6",),
        [],
        id="a-lower-case-week-and-a-range",
    ),
    pytest.param(
        "In 2026-w49 mean daily active players were 5,234.4.",
        ("E3", "E6"),
        [PERIOD.format("2026-w49") + "write it as a cited entry does"],
        id="a-lower-case-week-that-no-cited-entry-writes",
    ),
    pytest.param(
        "In 2026-W48 mean daily active players were 5,234.4.",
        ("E3",),
        [
            PERIOD.format("2026-W48") + "it is written in E6, which the sentence does not cite; "
            "cite that entry (the window entry for a window), or change the period"
        ],
        id="a-week-of-a-window-that-is-not-cited",
    ),
    pytest.param(
        "The base was 2026-11-16..2026-11-22.",
        ("E3",),
        [PERIOD.format("2026-11-16..2026-11-22") + "it is written in E6, which the sentence"],
        id="a-range-of-a-window-that-is-not-cited-is-said-once",
    ),
    pytest.param(
        "In 2026-W49 mean daily active players were 5,234.4.",
        ("E3", "E6"),
        [PERIOD.format("2026-W49") + "write it as a cited entry does"],
        id="a-week-no-cited-entry-writes",
    ),
    pytest.param(
        "The base was 2026-11-16..2026-11-23.",
        ("E6",),
        [PERIOD.format("2026-11-16..2026-11-23") + "write it as a cited entry does"],
        id="a-range-that-no-cited-entry-writes-though-it-holds-both-dates",
    ),
    pytest.param(
        "The current window began on 2026-11-24.",
        ("E6",),
        ["[D2] S1: period token: 2026-11-24 is not 2026-11-16 (E6), 2026-11-22 (E6), 2026-11-23"],
        id="a-date-no-cited-entry-holds",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), PERIODS)
def test_D2_a_week_a_range_and_a_date_are_taken_out_and_must_be_written_by_a_cited_entry(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


FIGURE = "[D2] S1: figure: "
NAMES = [
    pytest.param("iOS 3.4 is dated 2026-11-19.", ("E7",), [], id="an-event-name-with-a-figure"),
    pytest.param("ios 3.4 is dated 2026-11-19.", ("E7",), [], id="the-name-ignores-case"),
    pytest.param(
        "iOS 3.4 is dated 2026-11-19.",
        ("E3",),
        [FIGURE + "3.4 is not 5234.4 (E3)", "[D2] S1: period token: 2026-11-19 is not"],
        id="an-event-name-that-no-cited-entry-holds-is-a-figure",
    ),
    pytest.param(
        "iOS 3.41 is dated 2026-11-19.",
        ("E7",),
        [FIGURE + "3.41 is not a figure of any cited entry"],
        id="a-longer-name-is-another-name",
    ),
    pytest.param(
        "biOS 3.4 is dated 2026-11-19.",
        ("E7",),
        [FIGURE + "3.4 is not a figure of any cited entry"],
        id="a-name-inside-a-longer-word-is-no-name",
    ),
    pytest.param(
        "The count was 3.",
        ("E7",),
        [FIGURE + "3 is not a figure of any cited entry; quote the figure as the evidence"],
        id="the-3-of-an-event-name-is-no-figure-of-its-description",
    ),
    pytest.param(
        "iOS fell 12.07% in Daily active players.", ("E4",), [], id="a-metric-and-a-segment-value"
    ),
    pytest.param(
        "Release 12 is dated 2026-11-19.", ("E16",), [], id="an-event-name-of-digits-after-a-word"
    ),
    pytest.param(
        "The count was 7.",
        ("E16",),
        [FIGURE + "7 is not a figure of any cited entry"],
        id="the-id-of-an-event-is-no-figure-of-its-description",
    ),
    pytest.param("Tier `2` fell 3.10%.", ("E8",), [], id="a-digit-only-name-between-backticks"),
    pytest.param(
        "Tier 2 fell 3.10%.",
        ("E8",),
        [FIGURE + "2 is not -3.10 (E8) at the stated rounding"],
        id="a-digit-only-name-with-no-backticks-is-a-figure",
    ),
    pytest.param(
        "Tier `3` fell 3.10%.",
        ("E8",),
        [FIGURE + "3 is not -3.10 (E8) at the stated rounding"],
        id="a-digit-only-name-that-no-cited-entry-holds-is-a-figure",
    ),
    pytest.param(
        "Tier `2` fell 12.07%.",
        ("E4",),
        [FIGURE + "2 is not -12.07 (E4) at the stated rounding"],
        id="a-digit-only-name-of-an-entry-that-is-not-cited-is-a-figure",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), NAMES)
def test_D2_the_names_that_a_cited_entry_holds_are_taken_out_and_the_others_are_figures(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


INTERVAL = (
    "The Newcombe interval of the -2.08 pp change in D1 retention of installs is {} "
    "at the 95% level."
)
INTERVALS = [
    pytest.param("-3.92 to -0.24 pp", [], id="the-unit-written-once-is-the-unit-of-both"),
    pytest.param(
        "-3.92 to -0.24%",
        [FIGURE + "-3.92 is not ", FIGURE + "-0.24% is not "],  # both ends are percent, not pp
        id="the-unit-of-the-second-end-is-the-unit-of-both",
    ),
    pytest.param(
        "-3.92 pp to -0.24%",
        [FIGURE + "-3.92 pp to -0.24% writes a different unit at each end"],
        id="two-units-are-refused-once-for-the-two-ends",
    ),
]


@pytest.mark.parametrize(("interval", "expected"), INTERVALS)
def test_D2_the_unit_written_once_after_the_second_end_of_an_interval_is_the_unit_of_both(
    interval: str, expected: list[str]
) -> None:
    # E9 is the change, E10 and E11 the ends and E12 the level
    found = lines_of(INTERVAL.format(interval), ("E9", "E10", "E11", "E12"))
    assert_lines_of(found, expected)


AGES = [
    pytest.param("D1 retention fell 2.08 pp.", ("E9",), [], id="D1-is-no-figure"),
    pytest.param("Wk2 retention fell 2.08 pp.", ("E9",), [], id="Wk2-is-no-figure"),
    pytest.param("1-day retention fell 2.08 pp.", ("E9",), [], id="N-day-is-left-to-D19"),
    pytest.param(
        "Day-1 retention fell 2.08 pp.",
        ("E9",),
        [FIGURE + "1 is not -0.020800 (E9) at the stated rounding"],
        id="Day-1-is-the-figure-1",
    ),
    pytest.param(
        "Day 1 retention fell 2.08 pp.",
        ("E9",),
        [FIGURE + "1 is not -0.020800 (E9) at the stated rounding"],
        id="day-1-is-the-figure-1",
    ),
    pytest.param(
        "Day 1 retention fell 2.08 pp.",
        ("E18",),
        [],
        id="a-metric-that-a-cited-entry-holds-is-a-name",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), AGES)
def test_D2_an_age_written_D_n_is_no_figure_and_day_1_is_the_figure_1(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


def test_D3_parsed_entries_may_be_cited_by_a_premise_sentence_only() -> None:
    brief = 'The brief says "fell 8% week over week".'
    assert lines_of(brief, ("E13",), section="premise") == []
    outside = "[D3] S1: parsed entry outside the premise: E13 (paragraph 2) is a brief paragraph"
    for section in ("what_moved", "range", "where", "coincides", "conclusions"):
        # the quotation is the brief's words in the premise only: elsewhere it is read
        found = lines_of(brief, ("E13",), section=section)
        assert len(found) == 2, (section, found)
        assert found[0].startswith(outside), section
        assert found[1].startswith("[D2] S1: direction: 'fell' reads 8% as a fall"), section
    header = lines_of("The metric is Daily active players.", ("E14", "E1"), section="where")
    assert header[0].startswith("[D3] S1: parsed entry outside the premise: E14 (line 1) is")
    cites = ("E13", "E14", "E15", "E1")
    many = lines_of("The metric is Daily active players.", cites, section="where")
    assert "E13 (paragraph 2), E14 (line 1), E15 (paragraph 3) is" in many[0]


QUOTES = [
    pytest.param(
        'The brief says "fell 8% week over week".', ("E13",), [], id="a-verbatim-quotation"
    ),
    pytest.param(
        "The brief says \N{LEFT DOUBLE QUOTATION MARK}Fell 8% week over  week"
        "\N{RIGHT DOUBLE QUOTATION MARK}.",
        ("E13",),
        [],
        id="curly-marks-case-and-spacing-are-no-difference",
    ),
    pytest.param(
        "The brief says fell 8% week over week.",
        ("E13",),
        ["[D2] S1: direction: 'fell' reads 8% as a fall, but E13 holds 8%, which is a rise"],
        id="the-same-words-without-quotation-marks-are-read",
    ),
    pytest.param(
        'The brief says "fell 9% week over week".',
        ("E13",),
        [FIGURE + "9% is not 8% (E13) at the stated rounding"],
        id="a-quotation-that-is-not-verbatim-is-read",
    ),
    pytest.param(
        'The brief says "fell 8%".',
        ("E13",),
        ["[D2] S1: direction: 'fell' reads 8% as a fall"],
        id="a-quotation-under-eight-characters-is-read",
    ),
    pytest.param(
        'The brief says " fell 8% ".',
        ("E13",),
        ["[D2] S1: direction: 'fell' reads 8% as a fall"],
        id="the-spaces-in-the-marks-are-not-counted",
    ),
    pytest.param(
        'The brief says "fell 12%".',
        ("E17",),
        [],
        id="a-quotation-of-eight-characters-is-not-read",
    ),
    pytest.param(
        'The brief says "fell 8% week over week".',
        ("E15",),
        [FIGURE + "8% is not a figure of any cited entry"],
        id="a-quotation-of-a-paragraph-that-the-sentence-does-not-cite-is-read",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), QUOTES)
def test_D3_a_verbatim_quotation_of_a_cited_brief_paragraph_is_not_read_in_the_premise(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites, section="premise"), expected)


NO_FIGURE = "[D2] S1: no figure: the sentence writes no figure or date that a cited entry holds"
NO_FIGURES = [
    pytest.param("what_moved", "describes", "iOS fell 12.07%.", ("E4",), [], id="a-figure"),
    pytest.param(
        "where", "describes", "The window ran 2026-11-23..2026-11-29.", ("E6",), [], id="a-period"
    ),
    pytest.param("where", "describes", "The window began on 2026-11-23.", ("E6",), [], id="a-date"),
    *[
        pytest.param(
            section,
            kind,
            "Android stays about where it was.",
            ("E5",),
            [NO_FIGURE],
            id=f"none-in-{section}-{kind}",
        )
        for section, kind in (
            ("what_moved", "describes"),
            ("range", "describes"),
            ("where", "describes"),
            ("where", "accounts"),
        )
    ],
    pytest.param(
        "conclusions",
        "describes",
        "Android stays about where it was.",
        ("E5",),
        [],
        id="none-needed-in-another-section",
    ),
    pytest.param(
        "where",
        "coincides",
        "Android stays about where it was.",
        ("E5",),
        [],
        id="none-needed-in-another-kind",
    ),
    pytest.param(
        "where",
        "describes",
        "Android fell 2.08%.",
        ("E5",),
        ["[D2] S1: direction: 'fell' reads 2.08% as a fall, but E5 holds 2.08"],
        id="a-figure-of-the-wrong-direction-is-held-all-the-same",
    ),
    pytest.param(
        "what_moved",
        "describes",
        "Daily active players fell about 7.99%.",
        ("E1",),
        ["[D4] S1: hedge: 7.99% is written with 'about', but E1 writes it without a hedge"],
        id="a-figure-of-the-wrong-hedge-is-held-all-the-same",
    ),
    *[
        pytest.param(
            "where",
            "describes",
            f"iOS is the only platform that {word}.",
            ("E4",),
            [],
            id=f"the-enumeration-that-{word}-needs-none",
        )
        for word in ("fell", "rose")
    ],
    pytest.param(
        "range",
        "describes",
        "The change cannot be judged: history too short.",
        ("E3",),
        [],
        id="the-registered-phrase-needs-none",
    ),
    pytest.param(
        "where",
        "describes",
        "Android fell 9.99%.",
        ("E5",),
        [FIGURE + "9.99% is not 2.08 (E5)", NO_FIGURE],
        id="a-wrong-figure-holds-nothing",
    ),
]


@pytest.mark.parametrize(("section", "kind", "text", "cites", "expected"), NO_FIGURES)
def test_D2_a_sentence_of_what_moved_range_and_where_writes_a_figure_or_date_a_cited_entry_holds(
    section: str, kind: str, text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites, section=section, kind=kind), expected)


def test_D2_a_quantity_in_words_is_refused_whatever_it_counts() -> None:
    spelled = "[D2] S1: spelled quantity: '{}' is a quantity written in words"
    found = lines_of("Two data checks could not be run.", ("E1",))
    assert_lines_of(found, [spelled.format("Two data checks")])
    assert lines_of("Daily active players fell 7.99%, one hypothesis for it.", ("E1",)) == []
    assert lines_of("A change of -7.99%, which is one of 6 listed events.", ("E1",))[0].startswith(
        FIGURE + "6 is not"
    )
```

### Step 2 — run them and watch them fail

```bash
# expect: fail
python -m pytest tests/test_figures.py tests/test_verify_figures.py -q
```

The first collection error:

```text
tests/test_figures.py:15: in <module>
    from analyst_iv_diagnose.figures import (
E   ModuleNotFoundError: No module named 'analyst_iv_diagnose.figures'
```

and the summary:

```text
=========================== short test summary info ============================
ERROR tests/test_figures.py
ERROR tests/test_verify_figures.py
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
2 errors in 0.XXs
```

Both files stop at collection: `tests/test_figures.py` imports from `analyst_iv_diagnose.figures` and `tests/test_verify_figures.py` imports `figures` and `verify_figures` from the package, and neither module exists yet; with a collection error pytest runs no test, so no row of either file is run (the lines of the traceback that name the interpreter's import machinery or a path on the machine are left out of the quote).

### Step 3 — write the implementation

`figures.py` is slice 1's number matcher with the three edits of design 3: the eight nouns of a test and the `95% interval` alternative are taken out of what the scan skips (`_EXEMPT`, `_PARTS`), so `3 arms` and the 95% of an interval are figures like any other, and `one` or `two`, then at most two words, then one of the 21 nouns of `_COUNTED`, is a quantity in words that `spelled_quantities` lists and D2 refuses whatever it counts (contract 8.7); everything else, the reading of a number as it is written, the cell grammar and the hedge words, is as slice 1 wrote it. `check_figures(report, ledger, closed)` makes each sentence plain in three steps before the scan (in a premise sentence, the verbatim quotations of a cited brief paragraph are taken out; the names that the cited entries hold are taken out, ignoring case, with the name and the id of an event blanked from its description before its figures are read; the period tokens are taken out and must be written in the text of a cited entry), judges each figure against the figures of the cited entries with `agrees`, reads an unsigned figure after a direction word as a magnitude of that direction and refuses the word that disagrees with the sign of the entry, and only then judges the hedge of the figures that D2 accepted. The problems of a sentence come in the order of its text, at most `MAX_PROBLEM_LINES` and then one line that counts the rest, no more than `MAX_FIGURES` figures are read (a line first says to split a longer sentence), and each message begins with the phrase that the rows of the rules assert; the `closed` argument is part of the signature of every check and is not read here, since the names come from the locations of the cited entries. The first lines of each file name its origin (slice 1's file as its plan tree wrote it, which is not on main) and what it keeps, adapts, leaves out and adds; they carry no section number.

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/figures.py -->
```python
# Origin: slice 1's figures.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: every other definition.
# Adapted here: _EXEMPT, _PARTS, _SPELLED, spelled_quantities (its docstring only).
# New here: _COUNTED.
"""Literal-preserving number matcher, cell grammar and hedge detection (pure leaf).

Everything that decides "is this the same number at the stated rounding" lives here, so D2 and D4
(`verify_figures`) and the other modules that read digits all read them the same way. Imports only
`vocab`.

Reading. A number is read as it is written: sign, decimals (4.20 has two), unit (a percent sign or
word, points, a currency sign or code), a size (24.3k, 2 million, 400 lakh, 400 K) and nothing
more. 6.72961e-10 is one figure whose decimals are those of its significand; a/b is the quotient; a
dash of any kind right before the digits, or the word minus or negative right before a figure, is
a minus. The text is first made plain: character references decoded, NFKC, every character that has
a digit value written 0 to 9, the underscores of emphasis (_5_, __5__) read as spaces, the emphasis
between a sign and its digits dropped, and a character that draws as nothing or as a blank (see
`is_blank`) read as nothing, or as a space for the Braille blank. A text that holds such a
character can be read two ways, as nothing and as a space (see `readings`), and the verifier reads
it both ways, so that the character cannot be at once the gap before a number and a part of it.
Not returned, because they are not claims about the data: ledger ids, rule ids (RES-001),
versions, "7-day" and ISO dates, which `scan_dates` reads. Returned: "21 days", "5%", "95%
interval", "3 arms", "5 checks", every other number. A unit makes a number a figure wherever it
stands (x99%, p7 percent); a number with no unit that follows a letter, a digit or the underscore
of a name is a name (x10, x_5) and is not read; digits joined by underscores that are no groups of
three (400_0000) are one figure that cannot be compared, like a dotted chain that is no version
(1.234.567).

Units. The words that mean points are the unit pp (pp, ppt, pps, pts, point, percentage point,
with white space or a hyphen between the digits and the unit and between the words), the words that
mean percent are the unit percent, and basis points and a percentile are units that no entry has,
so that they equal nothing but the same words in a text. The word in may stand before a unit (11 in
pp, 32.25 in percent). A word that is plain English too (point, percentage) is a unit right after
digits only.

Matching. A sentence figure agrees with a source when it equals the source rounded to the decimals
the sentence writes, and the sentence writes no more decimals than the source has. The tie rule is
half up on the decimal representation: a tie goes away from zero (1.25 gives 1.3, -1.25 gives
-1.3), and the digits of a float are the ones Python prints for it, never its binary expansion.

Limits, stated in the README: a comma decimal is not read (1,5 is the figures 1 and 5); a range
written with "to" is two exact figures (an interval is written that way); a hedge is attached to
the figure it stands next to, through emphasis marks, quotes, brackets, commas and dashes, and
with another word between them it is not; a name such as RES-001, x1000 or a 90-day period keeps
its digits; a minus separated from its digits by a space is a dash; a quantity in words is found
by `spelled_quantities` from three up, as a big unit, a fraction, a ratio or a multiple, and for one
or two only within two words before a noun that the ledger counts (two checks, one other listed
event); not for a vague amount (most), a name or a size after digits (1.2 million is a figure).
"""

from __future__ import annotations

import html
import math
import re
import unicodedata
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

from analyst_iv_diagnose.vocab import Unit

_MINUS = "\N{MINUS SIGN}"  # the minus sign that spreadsheets and models write
_NEAR = 40  # how far from a figure a hedge is looked for (the longest hedge has 12 characters)
_LONGEST_NUMBER = 80  # a longer cell is text: no number is written in so many characters


class NumberFormatError(ValueError):
    """A cell looks like a number but is in a format this tool does not read (1,5 or 1 021)."""


@dataclass(frozen=True, kw_only=True)
class Figure:
    """One number exactly as written in a text, with what was written around it."""

    text: str  # the characters as written, e.g. "-3.2%" or "6.72961e-10"
    start: int  # offset of text in the scanned string (the plain text, as `scan` reads it)
    end: int
    value: float  # signed, as written: "-3.2%" is -3.2; "1/3" is 0.3333333333333333
    decimals: int  # digits after the decimal point as written; scientific: those of the significand
    unit: Unit | None  # "percent", "pp", "money", "basis_points" or "percentile": only when written
    hedge: str | None  # hedge or comparator attached to it ("about", "over", "~"), else None


_SIGN = r"[+\-\N{MINUS SIGN}]"  # the sign of a cell and of an exponent
# In a sentence any dash from the hyphen to the horizontal bar may stand for a minus, and so may the
# other characters that look like one (a heavy, a modifier and a dot minus, a hyphen bullet, a
# two-em dash, a set minus) and the words minus and negative.
_TEXT_SIGN = (
    r"[+\-\N{MINUS SIGN}\N{HYPHEN}-\N{HORIZONTAL BAR}\N{HEAVY MINUS SIGN}"
    r"\N{MODIFIER LETTER MINUS SIGN}\N{HYPHEN BULLET}\N{TWO-EM DASH}\N{DOT MINUS}\N{SET MINUS}]"
)
_CURRENCY = r"[$€£]"
_EXPONENT = rf"[eE]{_SIGN}?[0-9]+"
_WRITTEN_EXPONENT = re.compile(rf"[eE]({_SIGN}?[0-9]+)")
# Digits in groups of three are joined by commas (24,310) or by single underscores (400_000).
_INTEGER = r"(?:[0-9]{1,3}(?:(?:,[0-9]{3})+|(?:_[0-9]{3})+)(?![0-9])|[0-9]+)"
_GROUPED = r"[0-9]{1,3}(?:_[0-9]{3})+(?!_*[0-9])"
# A size after the digits: 24.3k means 24,300. A lower case k is a size only right after the digits;
# bn, mn, MM and the upper case K, M and B may follow after one space, but a lower case m or b is a
# metre, a minute or a letter, a lower case mm a millimetre and a spaced k no size. Beyond the
# English words: mil and mio are a million, Mrd a billion, tn a trillion, lakh and lac a hundred
# thousand and crore ten million.
_OTHER_SIZES = "mil|mio|mrd|tn|lakh|lac|crore"
_SIZE = (
    rf"(?:\s?(?P<suffix>(?<!\s)(?:k|(?i:{_OTHER_SIZES}))|[KMB]|MM|(?i:bn|mn))\b"
    rf"|\s+(?P<word>(?i:thousand|million|billion|trillion|hundred|{_OTHER_SIZES}))\b)"
)
_WRITTEN_SIZE = re.compile(rf"(?<=[0-9.]){_SIZE}")
_POWER = {
    "k": 3,
    "m": 6,
    "mm": 6,
    "mil": 6,
    "mio": 6,
    "mn": 6,
    "b": 9,
    "bn": 9,
    "mrd": 9,
    "tn": 12,
    "lac": 5,
    "lakh": 5,
    "crore": 7,
    "hundred": 2,
    "thousand": 3,
    "million": 6,
    "billion": 9,
    "trillion": 12,
}

# A hedge stands right before its figure (about 5%, p < 0.001) or right after it (5% give or take).
# A comparator is a hedge too: above 5 pp is false for 4.91, which rounds to 5.
_APPROXIMATORS = r"about|roughly|approximately|approx\.?|around|circa|nearly|almost|close\s+to"
_HEDGE_WORDS = (
    rf"{_APPROXIMATORS}|over|under|less\s+than|more\s+than|at\s+least|at\s+most|up\s+to"
    r"|give\s+or\s+take|between|above|below|beyond|exceed(?:s|ed|ing)?|in\s+excess\s+of"
    r"|upwards?\s+of|(?:greater|higher|lower|fewer|smaller|larger)\s+than"
)
_HEDGE_MARKS = r"<=|>=|[~≈±<>≤≥]|\+/-"
_BEFORE = rf"(?:(?<!\w)(?i:{_HEDGE_WORDS})|{_HEDGE_MARKS})"
_AFTER = (
    r"(?:(?i:give\s+or\s+take|or\s+so"
    r"|or\s+(?:more|less|higher|lower|fewer|better|worse|above|below|over|under)"
    r"|and\s+(?:above|below))(?!\w)|\(\s*(?i:about)\s*\))"
)
_ARTICLE = r"(?:(?i:an?)\s+)?"
# A hedge in a brief may be set off from its figure by emphasis, quotes, brackets, commas or dashes
# (about **5%**, nearly "5%", roughly a 5% mark; the underscores of emphasis are spaces by then),
# and so may the two ends of a range (between **4%** and **5%**, (4%)-(5%)), which keep their hedge.
# A full stop, a letter and a hedge mark are not among them: "about. 5%" is two sentences and
# "about every 5%" is no hedge. The article the may stand between a word that says about and its
# figure (roughly the 5% mark) but not between a comparator and its figure: "more than the 418
# required" compares with 418, which is exact.
_MARK_CHARS = (
    r"\s*`'\"\N{LEFT SINGLE QUOTATION MARK}\N{RIGHT SINGLE QUOTATION MARK}"
    r"\N{LEFT DOUBLE QUOTATION MARK}\N{RIGHT DOUBLE QUOTATION MARK}()\[\]{},:;"
)
_DASHES = r"\-\N{HYPHEN}-\N{HORIZONTAL BAR}"
_JOIN = r"[\s\-\N{HYPHEN}]"  # between the words of a unit, and between a count and its word
_MARKS = rf"[{_MARK_CHARS}]"
_SKIPPED = rf"[{_MARK_CHARS}{_DASHES}]"
_HEDGE_BEFORE = re.compile(rf"(?P<hedge>{_BEFORE}){_SKIPPED}*(?:(?i:an?){_SKIPPED}+)?\Z")
_HEDGE_BEFORE_THE = re.compile(
    rf"(?P<hedge>(?<!\w)(?i:{_APPROXIMATORS})){_SKIPPED}*(?i:the){_SKIPPED}+\Z"
)
_HEDGE_AFTER = re.compile(rf"{_SKIPPED}*(?P<hedge>{_AFTER})")

# An ISO date, with a time and a zone when it has them. `scan` drops it, because its digits are no
# figure, and `scan_dates` reads it.
_DATE = (
    r"(?P<year>[0-9]{4})-(?P<month>[0-9]{2})-(?P<day>[0-9]{2})"
    r"(?:[T ](?P<hour>[0-9]{2}):(?P<minute>[0-9]{2})"
    r"(?::(?P<second>[0-9]{2})(?:\.(?P<subsecond>[0-9]+))?)?"
    r"(?:Z|(?P<zsign>[+-])(?P<zhour>[0-9]{2})(?::?(?P<zminute>[0-9]{2}))?)?)?"
)
_STAMPS = re.compile(_DATE)
# What is not a claim about the data. Each alternative is matched and dropped before a number is
# looked for, so its digits are never returned.
_EXEMPT = (
    r"(?<![A-Z])[A-Z]{2,}-[0-9]+"  # a rule id: RES-001 (from the first capital of a run)
    rf"|{_DATE}"
    r"|[0-9]{1,2}(?:\.[0-9]{1,2}){2,}"  # a version: 0.1.0
    r"|(?<![0-9])[0-9]+-(?i:day|week|hour|month|year)\b"  # 7-day
)
# The same without group names, to look ahead: a sign word before one of them is a plain word.
_EXEMPT_AHEAD = re.sub(r"\(\?P<\w+>", "(?:", _EXEMPT)
# The words of a unit, one list for each unit, right after the digits with white space or a hyphen
# between them and between the words (11 percentage-point, an 11-point gain, 32.25 pct), and the
# word in may stand before them (11 in pp, 32.25 in percent). Words that are also plain English
# (point, percentage) are a unit right after digits only, not after a letter or a number word (E12
# points to, at one point), and the spelled form of a number reads them behind a hyphen
# (twelve-point). Basis points and a percentile are units that no entry has, so they equal nothing
# but the same words in a text.
_POINT_WORDS = rf"(?:percent(?:age)?{_JOIN}+points?|pp(?:ts?|s)?|p\.p\.|pts?)"
_PERCENT_WORDS = rf"(?:per{_JOIN}?cents?|pct)"
_BASIS_WORDS = rf"(?:bps?|basis{_JOIN}+points?)"
_PLAIN_POINTS = "points?"
_PLAIN_PERCENT = "percentages?"
_POINTS = rf"(?i:{_POINT_WORDS}|{_PLAIN_POINTS})(?!\w)"
_PERCENT = rf"(?i:{_PERCENT_WORDS}|{_PLAIN_PERCENT})(?!\w)"
_BASIS = rf"(?i:{_BASIS_WORDS})(?!\w)"
_PERCENT_SIGNS = r"[%\N{ARABIC PERCENT SIGN}]"
_PERCENTILE = r"(?i:percentiles?)(?!\w)"
_CODE = r"(?i:USD|EUR|GBP)\b"
# One currency sign or code at the end of the text before a figure, and the white space behind it:
# a code before the digits (USD 2) and a sign that a space sets off (€ 2, $ 2) are no part of the
# figure, and a hedge stands before them (about USD 2) as it does before $2.
_CURRENCY_BEFORE = re.compile(rf"(?:{_CURRENCY}|(?<!\w){_CODE})\s*\Z")
_UNIT_AFTER = (
    rf"(?:{_JOIN}*(?:(?i:{_POINT_WORDS}|{_PERCENT_WORDS}|{_BASIS_WORDS})(?!\w)|{_PERCENT_SIGNS})"
    rf"|\s*{_CODE})"
)
# A figure may not start right after a letter, a digit or an underscore (E12, v2 and x1000 keep
# their digits) nor right after "digit." (the 15 of 3.14.15), but it may follow a full stop or an
# ellipsis. A number that carries a unit (x99%, p7 percent, x$5) cannot be a name, so it is a
# figure wherever it stands.
_CARRIES_A_UNIT = rf"(?={_CURRENCY}|[0-9][0-9,.]*{_UNIT_AFTER})"
_EDGE = rf"(?:(?<!\w)(?<!\d\.)|(?<=[^\W\d]){_CARRIES_A_UNIT})"
# A dotted chain that is not a version (1.234.567) and digits joined by underscores that are no
# groups of three (400_0000, 400__000) are not a number this tool reads: each is one figure that is
# not a number, so that no digit of it can be changed unseen.
_CHAIN = rf"(?P<chain>{_EDGE}(?:[0-9]+(?:\.[0-9]+){{2,}}|(?!{_GROUPED})[0-9]+(?:_+[0-9]+)+))"
_FIGURE = (
    rf"{_EDGE}"
    rf"(?P<sign>(?<!/)(?<!{_PERCENT_SIGNS}){_TEXT_SIGN}|(?i:minus|negative)\s+(?!{_EXEMPT_AHEAD}))?"
    rf"(?P<currency>{_CURRENCY})?"
    r"(?P<number>"
    r"(?P<numerator>[0-9]+)[/\N{FRACTION SLASH}]"
    r"(?P<denominator>[0-9]*[1-9][0-9]*)"
    r"|(?P<digits>"
    rf"(?:{_INTEGER}(?:\.(?P<fraction>[0-9]+))?|(?<!\.)\.(?P<bare>[0-9]+))(?:{_EXPONENT})?"
    rf"){_SIZE}?"
    r")"
    rf"(?:{_JOIN}*(?i:in\s+)?(?:(?P<points>{_POINTS})|(?P<basis>{_BASIS})"
    rf"|(?P<percentile>{_PERCENTILE})|(?P<percent>{_PERCENT}|{_PERCENT_SIGNS}))"
    rf"|\s*(?P<code>{_CODE}))?"
)
_TOKEN = re.compile(rf"(?P<exempt>{_EXEMPT})|{_CHAIN}|{_FIGURE}")
# The vulgar fractions: NFKC would glue the digit before one to its numerator (1½ is 11/2).
_VULGAR = re.compile(
    r"(?<=\d)(?=[\N{VULGAR FRACTION ONE QUARTER}-\N{VULGAR FRACTION THREE QUARTERS}"
    r"\N{VULGAR FRACTION ONE SEVENTH}-\N{FRACTION NUMERATOR ONE}\N{VULGAR FRACTION ZERO THIRDS}])"
)
_BRACKET_OPEN = re.compile(r"\(\s*\Z")
_BRACKET_CLOSE = re.compile(r"\s*\)")
# The characters that draw as nothing or as a blank: the default-ignorable code points of Unicode
# (format characters, the Hangul fillers, which are letters, and marks such as the variation
# selectors), written once as ranges because the standard library has no such property; the other
# format characters; and the Braille blank, a symbol that is drawn as a blank. Such a character can
# cut the digits, the unit and the sign of a figure from each other, or stand for the space before
# a number, without a trace.
_IGNORABLE = frozenset(
    code
    for low, high in (
        (0x00AD, 0x00AD),  # soft hyphen
        (0x034F, 0x034F),  # combining grapheme joiner
        (0x061C, 0x061C),  # Arabic letter mark
        (0x115F, 0x1160),  # Hangul choseong and jungseong fillers
        (0x17B4, 0x17B5),  # Khmer inherent vowels
        (0x180B, 0x180F),  # Mongolian free variation selectors and vowel separator
        (0x200B, 0x200F),  # zero-width space and joiners, left-to-right and right-to-left marks
        (0x202A, 0x202E),  # embeddings and overrides of the text direction
        (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
        (0x3164, 0x3164),  # Hangul filler
        (0xFE00, 0xFE0F),  # variation selectors
        (0xFEFF, 0xFEFF),  # zero-width no-break space
        (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
        (0xFFF0, 0xFFF8),  # unassigned
        (0x1BCA0, 0x1BCA3),  # shorthand format controls
        (0x1D173, 0x1D17A),  # musical symbol beam and slur controls
        (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
    )
    for code in range(low, high + 1)
)
_BRAILLE_BLANK = "\N{BRAILLE PATTERN BLANK}"


def is_blank(char: str) -> bool:
    """True for a character that draws as nothing or as a blank: a default-ignorable code point, any
    other format character (category Cf) or the Braille blank. The report shows each as \\uXXXX, and
    the word rules of the verifier read the same characters through this predicate."""
    return ord(char) in _IGNORABLE or char == _BRAILLE_BLANK or unicodedata.category(char) == "Cf"


# A decimal character reference, as `html.unescape` finds it.
_DECIMAL_REFERENCE = re.compile(r"&#([0-9]+);?")


def _within_the_limit(found: re.Match[str]) -> str:
    """A decimal reference without the zeros in front, and U+FFFD for a number above U+10FFFF, which
    has at least 8 digits: `html.unescape` writes that character for it too, but it stops with
    ValueError at a reference of more than 4,300 digits."""
    digits = found[1].lstrip("0")
    return "\ufffd" if len(digits) > 7 else f"&#{digits or '0'};"


def unescaped(text: str) -> str:
    """The text with its character references written out (`&nbsp;`, `&#8212;`, `&#x201C;`), as a
    renderer shows them. Python refuses a decimal reference of more than 4,300 digits, which is no
    character: that one is written as U+FFFD, as `html.unescape` writes any number above U+10FFFF,
    and every other reference is written out as before. Every reader of a sentence, a paragraph or
    a cell that writes the references out calls this and no other."""
    try:
        return html.unescape(text)
    except ValueError:
        return html.unescape(_DECIMAL_REFERENCE.sub(_within_the_limit, text))


def _folded(text: str) -> str:
    """The text with its character references decoded, in NFKC, a space put between a digit and a
    vulgar fraction, which NFKC would glue to its numerator."""
    return unicodedata.normalize("NFKC", _VULGAR.sub(" ", unescaped(text)))


def readings(text: str) -> tuple[str, ...]:
    """What a blank character of the text may stand for: nothing, and when the text holds one, a
    space too. A blank can be the gap before a number or a part of it (a unit, a sign), and no
    single reading closes both, so the verifier reads such a text both ways (`scan` takes this as
    `blank`) and refuses a figure that is wrong in either."""
    return ("", " ") if any(map(is_blank, _folded(text))) else ("",)


# An underscore run that does not stand between two letters or digits is Markdown emphasis (_5_,
# __5__), not part of a name (x_5, __init__2). A run is looked at from its first underscore only,
# so that a long one costs a pass and not one for each of its underscores.
_EMPHASIS = re.compile(r"(?<!\w)_+|(?<!_)_+(?!\w)")
# Emphasis between a sign, or a sign word, and its digits would hide the sign (-**11 pp**), so it is
# dropped there. That holds for a dash that starts a word, after white space or an opening mark: a
# dash right after a figure is a range (4%-**5%**) and keeps its marks, which `scan` allows around
# the dash of a range.
_EMPHASIS_MARKS = "*_`~"
_SIGN_MARKS = re.compile(
    rf"(?<![^\s(\[{{,:;])(?P<sign>{_TEXT_SIGN})[{_EMPHASIS_MARKS}]+(?={_CURRENCY}?\.?[0-9])"
    rf"|(?<!\w)(?P<word>(?i:minus|negative))"
    rf"(?P<between>[{_EMPHASIS_MARKS}]*\s[{_EMPHASIS_MARKS}\s]*)(?={_CURRENCY}?\.?[0-9])"
)
_WITHOUT_MARKS = str.maketrans("", "", _EMPHASIS_MARKS)


def _plain(text: str, blank: str | None = None) -> str:
    """The text as the scanner reads it: character references decoded, NFKC, a blank character read
    as `blank` (by default the Braille blank as a space and every other as nothing), digits written
    0 to 9, emphasis between a sign and its digits dropped, other emphasis underscores as spaces."""
    kept = []
    for char in _folded(text):
        if is_blank(char):
            read_as = " " if char == _BRAILLE_BLANK else ""
            kept.append(read_as if blank is None else blank)
        elif (digit := unicodedata.digit(char, None)) is not None:
            kept.append(str(digit))
        else:
            kept.append(char)
    signed = _SIGN_MARKS.sub(
        lambda found: found["sign"] or found["word"] + found["between"].translate(_WITHOUT_MARKS),
        "".join(kept),
    )
    return _EMPHASIS.sub(lambda run: " " * len(run[0]), signed)


def scanned_text(text: str, blank: str | None = None) -> str:
    """The text as `scan` reads it: the offsets of its figures (`Figure.start`, `.end`) are in it.
    It is the text itself unless the text holds a character reference, a blank character, digits
    that NFKC changes, emphasis between a sign and its digits or underscores of emphasis. `blank`
    is as for `scan`."""
    return _plain(text, blank)


def _decimals_of(value: float) -> int:
    """The decimals of the digits Python prints for a float (0 for infinity and nan)."""
    exponent = Decimal(repr(value)).as_tuple().exponent
    return max(-exponent, 0) if isinstance(exponent, int) else 0


def _figure(match: re.Match[str], plain: str) -> Figure:
    """The figure of one match of `_FIGURE` or `_CHAIN`, with the hedge that stands next to it.

    A hedge stands before one currency sign or one code of USD, EUR or GBP, with or without a space
    (about $1.90, about $ 1.90, about USD 1.90), or before the figure and its code (about 1.90 USD).
    It is lost when the token is written with marks round it (about **USD** 2), as two tokens
    (about US$ 2, about $ USD 2), with a colon (about USD: 2) or as another code (about CHF 2)."""
    start, end = match.span()
    before = plain[max(0, start - _NEAR) : start]
    if match["chain"] is not None:
        value, decimals = math.nan, 0
    elif match["numerator"] is not None:
        value = float(match["numerator"]) / float(match["denominator"])
        decimals = _decimals_of(value)
    else:
        written = match["digits"].replace(",", "").replace(_MINUS, "-")
        value = float(written)
        decimals = len(match["fraction"] or match["bare"] or "")
        if power := _POWER.get((match["suffix"] or match["word"] or "").lower(), 0):
            # Moved in the digits, not multiplied: 1.1 times 1000 is 1100.0000000000002.
            value = math.nan if "e" in written.lower() else float(f"{written}e{power}")
    if match["sign"] and match["sign"] != "+":
        value = -value
    if match["percent"]:
        unit: Unit | None = "percent"
    elif match["percentile"]:
        unit = "percentile"
    elif match["basis"]:
        unit = "basis_points"
    elif match["points"]:
        unit = "pp"
        if not match["sign"] and _BRACKET_OPEN.search(before) and _BRACKET_CLOSE.match(plain, end):
            value = math.nan  # unsigned points in brackets: how a spreadsheet writes a negative
    else:
        unit = "money" if match["currency"] or match["code"] else None
    hedge_before = _CURRENCY_BEFORE.sub("", before, count=1)
    near = (
        _HEDGE_BEFORE.search(hedge_before)
        or _HEDGE_BEFORE_THE.search(hedge_before)
        or _HEDGE_AFTER.match(plain, end)
    )
    words = near["hedge"].lower().replace("(", " ").replace(")", " ").split() if near else []
    return Figure(
        text=match.group(0),
        start=start,
        end=end,
        value=value,
        decimals=decimals,
        unit=unit,
        hedge=" ".join(words) or None,
    )


# What may stand between the two ends of a range: marks around the word and or around a dash.
_BETWEEN_AND = re.compile(rf"{_MARKS}*and{_MARKS}*", re.IGNORECASE)
_RANGE_DASH = re.compile(rf"{_MARKS}*[{_DASHES}]{_MARKS}*")


def scan(text: str, blank: str | None = None) -> tuple[Figure, ...]:
    """Return the claimable numbers of a text; ids, versions and constants are not returned, and
    dates are read by `scan_dates`.

    A range written with a dash (5-7%) hedges both ends and so does "between 5% and 7%", also when
    emphasis, quotes or brackets set its ends off; a range written with "to" ("from 4.2% to 4.6%")
    does not: each end must then equal an entry. `blank` is what each character that draws as
    nothing or as a blank is read as ("" or " "; see `readings`); by default the Braille blank is
    read as a space and every other as nothing.
    """
    plain = _plain(text, blank)
    found = [_figure(m, plain) for m in _TOKEN.finditer(plain) if m["exempt"] is None]
    for i in range(1, len(found)):
        before, here = found[i - 1], found[i]
        between = plain[before.end : here.start]
        if before.hedge == "between" and _BETWEEN_AND.fullmatch(between):
            found[i] = replace(here, hedge="between")
        elif _RANGE_DASH.fullmatch(between):
            found[i - 1] = replace(before, hedge="range")
            found[i] = replace(here, hedge="range")
    return tuple(found)


@dataclass(frozen=True, kw_only=True)
class Stamp:
    """An ISO date or instant as written in a text."""

    text: str  # the characters as written, e.g. "2026-05-20T02:00:00+02:00"
    day: str  # the calendar day as written; the whole text when it is no date or time that exists
    moment: datetime | None  # the instant (with its zone) when a time is written, else None

    def holds(self, stated: Stamp) -> bool:
        """True when this stamp, quoted from an entry, is what a sentence's stamp says: the same
        day for a date (an instant of that day holds it too), the same moment for an instant."""
        if stated.moment is None:
            return self.day == stated.day
        return self.moment == stated.moment


def _stamp(match: re.Match[str]) -> Stamp:
    """The stamp of one match of `_DATE`; no time zone is UTC."""
    text = match.group()
    try:
        day = date(int(match["year"]), int(match["month"]), int(match["day"]))
        if match["hour"] is None:
            return Stamp(text=text, day=day.isoformat(), moment=None)
        offset = timedelta(hours=int(match["zhour"] or 0), minutes=int(match["zminute"] or 0))
        clock = time(
            int(match["hour"]),
            int(match["minute"]),
            int(match["second"] or 0),
            int((match["subsecond"] or "")[:6].ljust(6, "0")),
        )
        zone = timezone(-offset if match["zsign"] == "-" else offset)
        moment = datetime.combine(day, clock, tzinfo=zone)  # two instants compare by their moment
        return Stamp(text=text, day=day.isoformat(), moment=moment)
    except ValueError:  # a month 13, an hour 24, a zone of 99 hours
        return Stamp(text=text, day=text, moment=None)


def scan_dates(text: str) -> tuple[Stamp, ...]:
    """Return the ISO dates and instants of a text, which `scan` leaves out of its figures: V2
    holds a date that a sentence states to the entries it cites."""
    return tuple(_stamp(match) for match in _STAMPS.finditer(_plain(text)))


# What a cell may be, in ASCII digits only: [sign] [currency] digits [.digits] [%], or a bare .5.
_CELL = re.compile(
    rf"(?P<sign>{_SIGN})?(?P<currency>{_CURRENCY})?"
    r"(?:(?P<integer>[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.(?P<fraction>[0-9]+))?"
    r"|\.(?P<bare>[0-9]+))"
    r"(?:\s*(?P<percent>%))?"
)
_APOSTROPHES = r"'\N{RIGHT SINGLE QUOTATION MARK}"
# What looks like a number but is not one of those: a decimal comma, a space or apostrophe between
# digits, 1.234,56, accounting brackets, a trailing minus. A lone "1." is a list marker: text.
_NUMBERISH = re.compile(
    rf"{_SIGN}?{_CURRENCY}?[0-9][0-9,.{_APOSTROPHES}\s]*[0-9]\s*%?"
    r"|\([0-9][0-9,.]*\)"
    r"|[0-9][0-9,.]*-"
)
# What such a cell is, when it is more than one number: a date or a version number written with
# dots (30.11.2026, 2.3.1), a date with spaces (30 11 2026) or a list (1,2,3; 2025, 2026).
_DATE_OR_VERSION = re.compile(
    r"[0-9]+(?:\.[0-9]+){2,}|[0-9]+(?:\s+[0-9]+){2,}|[0-9]+(?:,\s*[0-9]+){2,}|[0-9]+(?:,\s+[0-9]+)+"
)
_HEDGED_CELL = re.compile(
    rf"(?:(?P<before>{_BEFORE})\s*{_ARTICLE})?(?P<body>.*?)(?:\s*(?P<after>{_AFTER}))?",
    re.DOTALL,
)


def read_figure(text: str) -> tuple[float | None, Unit | None]:
    """Read a cell or figure string as (value, unit); NumberFormatError if unreadable.

    The value is set only when the whole text is one number: 4.20%, 24,310, $1,234.50, -5 (also
    U+2212), .5. A unit is given only when the text carries it, never from a header. A hedge
    around the number ("about 5%") is read past: it stays in the text, where the verifier finds
    it. A number in another format (1,5 and 4,20%, 1 021, 1.234,56, 24'310, brackets, a trailing
    minus) raises, with a message of its own for a chain that is more likely a date or a version
    number (30.11.2026, 2.3.1, 1,2,3); everything else is text: 1e3, NaN, 1_000, a date, "n/a".
    """
    if len(text) <= _LONGEST_NUMBER:
        parts = _HEDGED_CELL.fullmatch(text)
        assert parts is not None  # the body takes whatever the hedges leave, so it always matches
        body = parts["body"]
        number = _CELL.fullmatch(body)
        if number is not None:
            literal = (number["integer"] or "").replace(",", "")
            fraction = number["fraction"] or number["bare"]
            value = float(literal + ("." + fraction if fraction else ""))
            if number["sign"] in ("-", _MINUS):
                value = -value
            unit: Unit | None = "percent" if number["percent"] else None
            if number["currency"]:
                unit = "money"
            return value, unit
        if _NUMBERISH.fullmatch(body):
            if _DATE_OR_VERSION.fullmatch(body):
                raise NumberFormatError(
                    f"{text[:40]!r} looks like a date or a version number: write a date as "
                    "2026-11-30 and a version with a word (v2.3.1), or put the text in a sentence; "
                    "a number is written like 1234.5 or 1,234.5"
                )
            raise NumberFormatError(
                f"{text[:40]!r} is a number in a format this tool does not read (a decimal comma, "
                "a space or an apostrophe between digits, brackets, a trailing minus); "
                "write it like 1234.5 or 1,234.5"
            )
    return None, None


def entry_figures(text: str, value: float | None, unit: Unit | None) -> tuple[Figure, ...]:
    """Return the figures a ledger entry may be quoted as (its value with unit, else its text's).

    An entry with a value is one number, the one its text writes, in the entry's unit: the digits
    written in the text give the decimals, the unit comes from the entry (0.354 as a fraction can be
    quoted as 35.4% or as 0.354). An entry without a value (a paragraph) is quoted as the figures
    of its text, each with the hedge written next to it; points written in it (0.4 pp) are kept as
    the fraction that a computed difference of rates is (0.004), so that they are quoted the same
    way.
    """
    figures = scan(text)
    if value is None:
        return tuple(_as_fraction(f) if f.unit == "pp" else f for f in figures)
    return tuple(replace(figure, unit=unit) for figure in figures)


def _as_fraction(points: Figure) -> Figure:
    """The points of a text as the fraction a computed entry holds: 0.4 pp is 0.004, at two more
    decimals."""
    if not math.isfinite(points.value):
        return points
    moved = float(Decimal(repr(points.value)).scaleb(-2))
    return replace(points, value=moved, decimals=points.decimals + 2)


# How a sentence may quote a source: (source unit, sentence unit) -> the places its digits sit left
# of the source's. A fraction is quoted as a percent (2) or as it is (0), a difference of rates in
# points (2) or as it is (0); nothing else crosses a unit, and a percent is only a percent.
_SHIFT: dict[tuple[Unit | None, Unit | None], int] = {
    (None, None): 0,
    ("percent", "percent"): 0,
    ("fraction", "percent"): 2,
    ("fraction", None): 0,
    ("pp", "pp"): 2,
    ("pp", None): 0,
    ("money", "money"): 0,
    ("money", None): 0,
    ("percentile", "percentile"): 0,  # a text that writes a percentile can be quoted as written
    ("basis_points", "basis_points"): 0,  # and so can one that writes basis points
}


def _places(figure: Figure) -> int:
    """Digits after the decimal point once the exponent and the size are applied (5 decimals,
    e-10: 15; 1 decimal, k: -2, the hundreds)."""
    exponent = _WRITTEN_EXPONENT.search(figure.text)
    size = _WRITTEN_SIZE.search(figure.text)
    shift = int(exponent[1].replace(_MINUS, "-")) if exponent else 0
    if size is not None:
        shift += _POWER[(size["suffix"] or size["word"]).lower()]
    return figure.decimals - shift


def agrees(sentence: Figure, source: Figure) -> bool:
    """True when the sentence figure equals the source at the sentence's decimals, unit and sign.

    The source is rounded half up to the decimals the sentence writes (a tie goes away from zero:
    1.25 gives 1.3, -1.25 gives -1.3) and must equal the sentence; the sentence may not write more
    decimals than the source has, scaled for a percent or points. Units are read as
    `vocab.UNITS` describes them. A hedge is not read here: V6 reads `Figure.hedge`. Never raises: a
    figure that no rounding can compare (1e999, a dotted chain) does not agree.
    """
    shift = _SHIFT.get((source.unit, sentence.unit))
    if shift is None:
        return False
    try:
        places = _places(sentence)
        if places > max(_places(source) - shift, 0):
            return False
        target = Decimal(repr(source.value)).scaleb(shift)
        wanted = target.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
        return wanted == Decimal(repr(sentence.value))
    except (ArithmeticError, ValueError):
        return False


_NUMBER_WORDS = (
    "zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen"
    "|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy"
    "|eighty|ninety|hundred|thousand|million|billion|trillion"
)
# A count starts with a number word from three up (two arms and one-sided are plain prose), or
# with a big unit, alone or in the plural: hundreds of players.
_COUNT_WORDS = (
    "three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen"
    "|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety"
    r"|(?:hundred|thousand|million|billion|trillion|dozen)s?|scores(?=\s+of\b)"
)
_SMALL_WORDS = "a|an|one|two|three|four|five|six|seven|eight|nine"
_FRACTIONS = "(?:third|quarter|fourth|fifth|sixth|seventh|eighth|ninth|tenth)s?"
# What a test is made of (arms, variants, groups, reviews, checks, rules, comparisons, sided) no
# longer makes a count a part of a test: three arms and five checks are quantities of the run, as
# the digits 3 and 5 are figures.
_PARTS = ""
_RUN = rf"(?:[\s-]+(?:{_NUMBER_WORDS}|and)){{0,5}}"
# The nouns that a count of the run names, singular or plural: one or two of them is a quantity in
# words too (two checks, one other listed event). `window` is not one: a comparison has two.
_COUNTED = (
    r"(?:check|event|segment|cohort|day|week|install|player|platform|source|change|look"
    r"|dimension|metric|cell|age|step|cut|blocker|sentence)s?|countr(?:y|ies)"
)
_SPELLED = re.compile(
    r"(?<!\w)(?i:"
    # a percent or a multiple: twelve%, ten per cent, a ten-percentage-point gain, three times; the
    # words that are plain English too (point, percentage) count behind a hyphen: twelve-point
    rf"(?:{_NUMBER_WORDS}){_RUN}"
    rf"(?:{_JOIN}+(?:{_POINT_WORDS}|{_PERCENT_WORDS}|{_BASIS_WORDS}|times|x)(?!\w)"
    rf"|[\-\N{{HYPHEN}}](?:{_PLAIN_POINTS}|{_PLAIN_PERCENT})(?!\w)|\s*{_PERCENT_SIGNS})"
    rf"|(?:{_NUMBER_WORDS})-?fold"
    r"|halv(?:e|ed|ing)|doubl(?:e|es|ed|ing)|twice|tripl(?:e|es|ed|ing)|thrice"
    r"|(?:quadr|quint|sext|sept|oct|dec)upl(?:e|es|ed|ing)|trebl(?:e|es|ed|ing)"
    # a fraction: half, a third, two thirds, one-fifth
    rf"|(?:(?:{_SMALL_WORDS})[\s-]+)?(?:half|halves)"
    rf"|(?:{_SMALL_WORDS})[\s-]+{_FRACTIONS}{_PARTS}"
    # a ratio: one in five, nine out of ten
    rf"|(?:{_NUMBER_WORDS})\s+(?:in|out\s+of)\s+(?:{_NUMBER_WORDS})"
    # a count: nine hundred and one, a dozen, hundreds of
    rf"|(?:{_COUNT_WORDS}){_RUN}{_PARTS}"
    # one or two, then at most two words, then a noun of the run: two checks, one other listed event
    rf"|(?:one|two)(?:\s+[\w-]+){{0,2}}\s+(?:{_COUNTED})"
    r")(?![\w-])"
)
_NUMBER_WORD = re.compile(rf"(?<!\w)(?i:{_NUMBER_WORDS})(?![\w-])")


def spelled_quantities(text: str, blank: str | None = None) -> tuple[str, ...]:
    """Return quantities written in words that code cannot check: a percent or a multiple
    (ten percent, doubled), a fraction (half, a third), a ratio (one in five) or a count from three
    up (nine hundred players, a dozen) or one or two within two words before a noun that the ledger
    counts (two data checks); not the size after digits (1.2 million), which is part of the figure
    that `scan` reads: only that word is left out, so a run of number words that goes on after it
    (4 hundred and fifty) is listed. `blank` is as for `scan`."""
    plain = _plain(text, blank)
    sizes = {
        match.start("word"): match.end("word") for match in _TOKEN.finditer(plain) if match["word"]
    }
    found = []
    for match in _SPELLED.finditer(plain):
        size_end = sizes.get(match.start())
        if size_end is None or _NUMBER_WORD.search(match.group(), size_end - match.start()):
            found.append(match.group(0))
    return tuple(found)
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/verify_figures.py -->
```python
# Origin: slice 1's verify_figures.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: _NAMED, MAX_FIGURES, _LEVEL, Source, Held, Refusal, Keyed, _ABOUT,
# _UNIT_ADVICE, _same_hedge, _written, _listed, _way.
# Adapted here: _near_miss (the advice for a sign), check_figures (codes D2, D3 and D4, the
# phrase that opens each message, no arms, no test of a hypothesis).
# Left out here: _ARM_PLACE, _arms_with_digits (a diagnosis has no arms).
# New here: _DIRECTION, _WORDS, _BEFORE, _AFTER, _BY, _TO, _DAY, _PERIODS, _QUOTED,
# _CHECKED_SECTIONS, _NO_FIGURE_EXEMPT, _NO_FIGURE, _signed, _word_for, _event,
# _without_event_name, _names, _without_quotations, _periods.
"""D2 (every figure, date and period token of a sentence is a cited entry's), D3 (parsed entries
stand only in the premise) and D4 (a figure carries the hedge of the figure it quotes).

D2 takes every figure that `figures.scan` finds in a sentence and looks for it among the figures
of the entries the sentence cites, each as `figures.entry_figures` gives it. `figures.agrees`
decides: sign, unit, the decimals the sentence writes, never more than the entry has. Before the
scan a sentence is made plain in three steps. In a premise sentence the text between quotation
marks that is a verbatim snippet of a cited brief paragraph (`quotes.quote_in`) is taken out. The
names that a cited entry holds are taken out ignoring case: its metric, the values of its segment
and the name of an event whose description it is (a name of digits only, `2` or `18-24`, only
between backticks, so a bare 7% stays a figure); the name and the id of an event are taken out of
its description too, before its figures are read, so the 3 of `iOS 3.4` holds no figure 3. The
period tokens, ISO weeks (2026-W48) and ranges (2026-11-16..2026-11-22), are taken out and must be
written in the text of a cited entry; a date or an instant that no cited entry holds is refused in
the same way (`figures.scan_dates`).

An unsigned figure right after a direction word (fell, dropped, lost, rose, gained, up, down,
below, above; after `by` and a hedge too) is compared by magnitude, and the word must agree with
the sign of the entry that holds it; `below` and `above` read the figure before them as well. A
signed figure is compared as written. `A to B pp`: the unit written once after the second figure
is the unit of both, and two different units are refused. A percent that stands before a word of a
level (95% level, a 5% significance level) may be the registered alpha or the confidence level,
which a sentence cites like any other value. A quantity written in words (ten percent, doubled,
two checks) is refused: code cannot compare it. A sentence that holds a character that draws as
nothing or as a blank is read twice (`figures.readings`), once with each such character removed
and once with each as a space: a figure that is wrong in either reading is refused, and said once
for the same text.

A `describes` or `accounts` sentence of `what_moved`, `range` and `where` must write at least one
figure or date that a cited entry holds (the enumeration `S is the only <noun> that fell` and the
phrase `cannot be judged: history too short` need none). A parsed entry, a brief paragraph or a
header line, may be cited by a premise sentence only.

D4 judges the figures that D2 accepted, by their hedge: a figure carries the hedge of the figure
it quotes, no more and no less. So `over 5%` for 4.60% and `5%` for `about 5%` are refused and
`about 5%` for `about 5%` is not; the words that say "about" (approximately, roughly, around,
circa, ~) are one hedge, and any other word is another claim (nearly 5% is not about 5%). The hedge
of an entry is read from its text by the same scan, so a paragraph is judged figure by figure. A
figure that equals several cited figures passes when one of them has its hedge. A figure that D2
refused gets no D4 line: it is a wrong number first.

The figures of a sentence are judged up to MAX_FIGURES of them: each is set against every figure
of the cited entries, so a sentence of thousands of numbers over an entry of thousands would take
minutes. The rest are not classified; one line, first, says that the sentence states more than
MAX_FIGURES and must be split. A sentence's problems come in the order of its text, so the model
sees them in one round: the first MAX_PROBLEM_LINES of them, and then one line that counts the
rest (the message of a figure is written only for the lines that are said). A sentence cites each
entry once and `MAX_CITES` at most as far as this rule goes (`Sentence.distinct_cites`; D1
refuses a repeat and a longer list). A cite that is not in the ledger is skipped (D1 says so) and
a withheld entry has no text, so no figure. Not caught here: a right number on the wrong metric
or segment (check 3 reads the typed fields), a quantity in words beyond
`figures.spelled_quantities`. A message starts with the phrase that names its fault
(`direction`, `period token`, `figure`, `no figure`, `spelled quantity`, `parsed entry outside
the premise`, `hedge`); the rules of the rows assert it. The `closed` sets are part of the
signature of every check; the names come from the cited entries' locations.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Iterator
from dataclasses import replace
from functools import partial

from analyst_iv_diagnose.draft import (
    MAX_PROBLEM_LINES,
    ClosedSets,
    DraftReport,
    more_lines,
)
from analyst_iv_diagnose.figures import (
    Figure,
    Stamp,
    agrees,
    entry_figures,
    readings,
    scan,
    scan_dates,
    scanned_text,
    spelled_quantities,
)
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.quotes import MIN_QUOTE_CHARS, quote_in
from analyst_iv_diagnose.vocab import Unit

_NAMED = 4  # figures that a message names before it only counts the rest
# The figures of one sentence that D2 reads: each is set against every figure of the entries it
# cites, so a sentence of thousands of numbers over an entry of thousands would take minutes. An
# honest sentence states fewer than ten.
MAX_FIGURES = 50
# A figure in percent that a word of a level follows (95% level, a 5% significance level, a 95%
# two-sided confidence interval) may be the registered alpha or the confidence level.
_LEVEL = re.compile(r"\s*(?:[\w-]+\s+){0,2}?(?:level|confidence|significance)\b", re.IGNORECASE)

Source = tuple[str, Figure]  # a figure that a cited entry can be quoted as, and the entry's id
Held = tuple[str, Stamp]  # a date or an instant that a cited entry writes, and the entry's id
Refusal = tuple[str, Callable[[], str]]  # the code of a problem and how to write its message
Keyed = tuple[tuple[str, str | None], Refusal]  # a refusal and what it is about: a text, its hedge

# The words and marks that all say "about": one hedge, so that a sentence may use another of them.
_ABOUT = frozenset(
    {
        "about",
        "approximately",
        "approx",
        "approx.",
        "roughly",
        "around",
        "circa",
        "~",
        "\N{ALMOST EQUAL TO}",
    }
)
# How a figure is written when its digits fit an entry in another unit, by that unit.
_UNIT_ADVICE: dict[Unit | None, str] = {
    "percent": "as a percent: write %",
    "pp": "in points: write pp",
    "money": "as money: write the currency sign",
    None: "as a plain number: write no unit",
}
# The words that make an unsigned figure a fall (-1) or a rise (1).
_DIRECTION = {
    "fell": -1,
    "dropped": -1,
    "lost": -1,
    "down": -1,
    "below": -1,
    "rose": 1,
    "gained": 1,
    "up": 1,
    "above": 1,
}
_WORDS = "|".join(_DIRECTION)
_BEFORE = re.compile(rf"(?<!\w)({_WORDS})$", re.IGNORECASE)  # ends the text before a figure
_AFTER = re.compile(r"\s*(below|above)(?!\w)", re.IGNORECASE)  # `5 pp below`: after a figure
_BY = re.compile(r"(?<!\w)by$", re.IGNORECASE)
_TO = re.compile(r"\s+to\s+", re.IGNORECASE)  # the whole gap of `A to B pp`
_DAY = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
# A period token: a range of two ISO dates or an ISO week, taken out of a sentence as a whole.
_PERIODS = re.compile(
    rf"(?<![\w-])(?:{_DAY}\.\.{_DAY}|[0-9]{{4}}-W[0-9]{{2}})(?!\w)", re.IGNORECASE
)
_QUOTED = re.compile(
    r'"([^"]*)"|\N{LEFT DOUBLE QUOTATION MARK}([^\N{RIGHT DOUBLE QUOTATION MARK}]*)'
    r"\N{RIGHT DOUBLE QUOTATION MARK}"
)
# The sentences that must write a figure or a date that a cited entry holds, and what they need not.
_CHECKED_SECTIONS = ("what_moved", "range", "where")
_NO_FIGURE_EXEMPT = re.compile(
    r"(?<!\w)is the only [\w-]+ that (?:fell|rose)(?!\w)|cannot be judged: history too short",
    re.IGNORECASE,
)
_NO_FIGURE = (
    "no figure: the sentence writes no figure or date that a cited entry holds; quote at least "
    "one of the cited entries as it writes it"
)


def _same_hedge(one: str | None, other: str | None) -> bool:
    return one == other or (one in _ABOUT and other in _ABOUT)


def _written(figure: Figure) -> str:
    """The figure as its entry writes it, hedge included, which is how a sentence must quote it."""
    return f"{figure.hedge} {figure.text}" if figure.hedge else figure.text


def _listed(written: list[tuple[str, str]]) -> str:
    """What a wrong figure is set against: the first few of the cited ones, then how many more."""
    rest = written[_NAMED:]
    shown = ", ".join(f"{text} ({entry_id})" for entry_id, text in written[:_NAMED])
    return shown + (f" and {len(rest)} more" if rest else "")


def _way(hedge: str | None) -> str:
    return f"with '{hedge}'" if hedge else "without a hedge"


def _signed(figure: Figure) -> bool:
    """True when the sentence writes the sign: a figure with a sign is compared as written."""
    return figure.value < 0 or figure.text.startswith("+")


def _word_for(plain: str, figure: Figure) -> str | None:
    """The direction word that reads a figure: the one right before it, after `by` and a hedge, or,
    for below and above, the one right after it (`5 pp below`)."""
    if figure.hedge in ("below", "above"):  # `below 5 pp`: the scan reads it as a hedge
        return figure.hedge
    before = plain[: figure.start].rstrip()
    if figure.hedge and before.lower().endswith(figure.hedge.lower()):
        before = before[: -len(figure.hedge)].rstrip()
    before = _BY.sub("", before).rstrip()
    if found := _BEFORE.search(before) or _AFTER.match(plain, figure.end):
        return found.group(1).lower()
    return None


def _near_miss(figure: Figure, sources: list[Source]) -> str | None:
    """What to change when the digits fit a cited entry with another unit or the other sign. An
    entry that writes the figure with the word points (5-point, 3 points) is read as points
    whatever the word counts, so it is not told to write pp: the word may be a count."""
    for entry_id, other in sources:
        for unit, how in _UNIT_ADVICE.items():
            if agrees(replace(figure, unit=unit), other):
                if unit == "pp" and any(written.unit == "pp" for written in scan(other.text)):
                    return (
                        f"{entry_id} writes it with the word points ({other.text}): "
                        "write it as the entry does"
                    )
                return f"it fits {entry_id} {how}"
        if agrees(replace(figure, value=-figure.value), other):
            if other.value < 0:
                return (
                    f"{entry_id} is negative: quote it with its minus sign, or right after a "
                    "word that says the fall (fell, dropped, lost, down, below)"
                )
            return f"{entry_id} is positive: write it without a minus sign"
    return None


def _event(entry: Entry) -> tuple[str, str] | None:
    """The id and the name of an event's description (`ev5 | 2026-11-19 | release | platform=iOS |
    iOS 3.4: new tutorial and SDK update`: ev5 and iOS 3.4), or None for any other entry."""
    if family_of(entry.location) != "event":
        return None
    if parse(entry.location).keys.get("stat") != "description":
        return None
    fields = entry.text.split(" | ")
    return (fields[0], fields[-1].partition(": ")[0]) if len(fields) > 1 else None


def _without_event_name(entry: Entry) -> str:
    """The text of an entry as its figures are read: an event's description without its id and
    its name, so that the digits of `ev5` and `iOS 3.4` are no figures."""
    if (event := _event(entry)) is None:
        return entry.text
    fields = entry.text.split(" | ")
    fields[0] = " "
    fields[-1] = fields[-1].replace(event[1], " ", 1)
    return " | ".join(fields)


def _names(entries: list[Entry]) -> re.Pattern[str] | None:
    """The names that the cited entries hold, as one pattern: the metric of an entry's location,
    each value of its segment and an event's name; a name with no letter (`2`, `18-24`) only
    between backticks. Whole words, without regard to case, the longest first."""
    held: set[str] = set()
    for entry in entries:
        if family_of(entry.location) is None:
            continue
        keys = parse(entry.location).keys
        if metric := keys.get("metric"):
            held.add(metric)
        for part in keys.get("seg", "all").split(";"):
            _, equals, value = part.partition("=")
            if equals and value:
                held.add(value)
        if (event := _event(entry)) is not None and event[1]:
            held.add(event[1])
    plain = (name for name in held if any(char.isalpha() for char in name))
    digits = (name for name in held if not any(char.isalpha() for char in name))
    found = [rf"(?<!\w){re.escape(name)}(?!\w)" for name in sorted(plain, key=len, reverse=True)]
    found += [f"`{re.escape(name)}`" for name in sorted(digits, key=len, reverse=True)]
    return re.compile("|".join(found), re.IGNORECASE) if found else None


def _without_quotations(text: str, brief: list[Entry]) -> str:
    """The text without the quotations that are a verbatim snippet of a cited brief paragraph (at
    least MIN_QUOTE_CHARS characters): they are the brief's words, not the sentence's."""

    def verbatim(found: re.Match[str]) -> str:
        quoted = (found.group(1) if found.group(1) is not None else found.group(2)).strip()
        if len(quoted) >= MIN_QUOTE_CHARS and any(quote_in(e.text, quoted) for e in brief):
            return " "
        return found.group(0)

    return _QUOTED.sub(verbatim, text)


def _periods(text: str) -> tuple[str, list[str]]:
    """The text without its period tokens, and the tokens in order."""
    return _PERIODS.sub(" ", text), [found.group(0) for found in _PERIODS.finditer(text)]


def check_figures(report: DraftReport, ledger: Ledger, closed: ClosedSets) -> tuple[Problem, ...]:
    """Return one Problem per violation of D2, D3 or D4, naming the offending literal; at most
    MAX_PROBLEM_LINES for a sentence, and then one that counts the rest."""

    # What an entry holds is read once for the whole check: the advice for a wrong figure or date
    # looks through every entry of the ledger, so a sentence of many wrong ones would read each
    # entry again for each of them. The two caches live as long as this call and no longer.
    figures_read: dict[str, tuple[Figure, ...]] = {}
    dates_read: dict[str, tuple[Stamp, ...]] = {}

    def figures_of(entry: Entry) -> tuple[Figure, ...]:
        if entry.id not in figures_read:
            figures_read[entry.id] = entry_figures(
                _without_event_name(entry), entry.value, entry.unit
            )
        return figures_read[entry.id]

    def dates_of(entry: Entry) -> tuple[Stamp, ...]:
        if entry.id not in dates_read:
            dates_read[entry.id] = scan_dates(entry.text)
        return dates_read[entry.id]

    def hedged(figure: Figure, match: Source) -> str:
        entry_id, other = match
        how = "write the number as the entry does"
        if figure.hedge in ("range", "between") and other.hedge is None:  # both ends are hedged
            how = "write an interval as 'from A to B' or 'A and B', each end with its unit"
        return (
            f"hedge: {figure.text} is written {_way(figure.hedge)}, but {entry_id} writes it "
            f"{_way(other.hedge)} ({other.text}); {how}"
        )

    def refused(figure: Figure, sources: list[Source], level: bool = False) -> str:
        """Why no cited entry has this number. Its advice may look through the whole ledger, so
        it is written only for the lines that are said."""
        if math.isnan(figure.value):
            return (
                f"figure: {figure.text} cannot be compared with a cited number: points in "
                "brackets read as a negative figure, and a number with several dots or with "
                "underscores that are no groups of three as none; write it as the evidence "
                "writes it, with a minus sign for a negative figure"
            )
        named = "a figure of any cited entry"
        if sources:
            shown = _listed([(entry_id, _written(other)) for entry_id, other in sources])
            named = f"{shown} at the stated rounding"
        advice = "quote the figure as the evidence writes it"
        if (fit := _near_miss(figure, sources)) is not None:
            advice = fit
        elif bracketed := next(  # the entry writes it in a form that no sentence can match
            (e for e, other in sources if math.isnan(other.value) and other.text == figure.text),
            None,
        ):
            advice = (
                f"{bracketed} has it in brackets, which read as a negative figure and cannot be "
                "compared; use an entry that writes it with its sign, or leave it out"
            )
        elif elsewhere := next(  # a cited entry that had the figure would be a match: it is uncited
            (e.id for e in ledger if any(agrees(figure, other) for other in figures_of(e))), None
        ):
            advice = (
                f"it is a figure of {elsewhere}, which the sentence does not cite; "
                "cite that entry, or change the number"
            )
        elif level:
            advice = (
                "it may be the registered alpha or the confidence level: cite the entry that has "
                "it or leave it out"
            )
        return f"figure: {figure.text} is not {named}; {advice}"

    def turned(figure: Figure, word: str, match: Source) -> str:
        entry_id, other = match
        fall, rise = ("a fall", "a rise") if _DIRECTION[word] < 0 else ("a rise", "a fall")
        return (
            f"direction: '{word}' reads {figure.text} as {fall}, but {entry_id} holds "
            f"{other.text}, which is {rise}; write the word that agrees with the sign "
            "(fell for a negative figure, rose for a positive one)"
        )

    def mixed(first: Figure, second: Figure) -> str:
        return (
            f"figure: {first.text} to {second.text} writes a different unit at each end; write "
            "the unit once, after the second figure, and it is the unit of both"
        )

    def judge(
        figure: Figure, word: str | None, sources: list[Source], level: bool
    ) -> tuple[Refusal | None, bool]:
        """The refusal that a figure earns (None when it is quoted faithfully) and whether a cited
        entry holds its digits at all. An unsigned figure right after a direction word is a
        magnitude: it is held by an entry of the sign that the word says."""
        wanted, reverse = figure, None
        if word is not None and not _signed(figure):
            flipped = replace(figure, value=-figure.value)
            wanted, reverse = (flipped, figure) if _DIRECTION[word] < 0 else (figure, flipped)
        matches = [(entry_id, other) for entry_id, other in sources if agrees(wanted, other)]
        if not matches and reverse is not None:
            turns = [(entry_id, other) for entry_id, other in sources if agrees(reverse, other)]
            if turns and word is not None:
                return ("D2", partial(turned, figure, word, turns[0])), True
        if not matches:
            return ("D2", partial(refused, figure, sources, level)), False
        if any(_same_hedge(other.hedge, figure.hedge) for _, other in matches):
            return None, True
        return ("D4", partial(hedged, figure, matches[0])), True

    def undated(stamp: Stamp, held: list[Held]) -> str:
        """Why no cited entry holds this date or instant, with the same advice as for a figure."""
        named = "a date or time of any cited entry"
        if held:
            named = _listed([(entry_id, other.text) for entry_id, other in held])
        advice = "quote it as the evidence writes it"
        if elsewhere := next(
            (e.id for e in ledger if any(other.holds(stamp) for other in dates_of(e))), None
        ):
            advice = (
                f"it is a figure of {elsewhere}, which the sentence does not cite; "
                "cite that entry, or change the date"
            )
        return f"period token: {stamp.text} is not {named}; {advice}"

    def untold(token: str) -> str:
        """Why no cited entry writes this ISO week or range."""
        advice = "write it as a cited entry does"
        if elsewhere := next((e.id for e in ledger if token.casefold() in e.text.casefold()), None):
            advice = (
                f"it is written in {elsewhere}, which the sentence does not cite; "
                "cite that entry (the window entry for a window), or change the period"
            )
        return f"period token: {token} is not written in the text of any cited entry; {advice}"

    def outside(parsed: list[Entry]) -> str:
        ids = [f"{entry.id} ({entry.location})" for entry in parsed]
        rest = f" and {len(ids) - _NAMED} more" if len(ids) > _NAMED else ""
        shown = ", ".join(ids[:_NAMED]) + rest
        return (
            f"parsed entry outside the premise: {shown} is a brief paragraph or a header line, "
            "which only a premise sentence may cite; cite the computed entry that holds the figure"
        )

    def spelled(words: str) -> str:
        return (
            f"spelled quantity: '{words}' is a quantity written in words, which code cannot "
            "check; write it in digits, as a cited entry writes it"
        )

    def wrong_figures(
        text: str, blank: str, sources: list[Source], room: int, quoted: list[str]
    ) -> Iterator[Keyed]:
        plain = scanned_text(text, blank)
        found = scan(text, blank)[:room]
        skipped: set[int] = set()
        for number, figure in enumerate(found):
            if number in skipped:
                continue
            after = found[number + 1] if number + 1 < len(found) else None
            if after is not None and _TO.fullmatch(plain[figure.end : after.start]):
                if figure.unit is None and after.unit is not None:
                    figure = replace(figure, unit=after.unit)  # `A to B pp`: the unit of both
                elif after.unit is not None and figure.unit not in (None, after.unit):
                    skipped.add(number + 1)
                    key = (f"{figure.text} to {after.text}", None)
                    yield key, ("D2", partial(mixed, figure, after))
                    continue
            level = figure.unit == "percent" and _LEVEL.match(plain, figure.end) is not None
            word = _word_for(plain, figure)
            refusal, holds = judge(figure, word, sources, level)
            if holds:
                quoted.append(figure.text)
            if refusal is not None:
                yield (figure.text, figure.hedge), refusal

    def wrong_words(text: str, blank: str) -> Iterator[Keyed]:
        for words in spelled_quantities(text, blank):
            yield (words, None), ("D2", partial(spelled, words))

    def in_each_reading(text: str, wrong: Callable[[str], Iterator[Keyed]]) -> Iterator[Refusal]:
        """What is wrong in a text in any of its readings; what an earlier reading already found is
        not said again."""
        said: set[tuple[str, str | None]] = set()
        for blank in readings(text):
            found = list(wrong(blank))
            yield from (refusal for key, refusal in found if key not in said)
            said.update(key for key, _ in found)

    def refusals(
        text: str, sources: list[Source], held: list[Held], room: int, quoted: list[str]
    ) -> Iterator[Refusal]:
        yield from in_each_reading(
            text, lambda blank: wrong_figures(text, blank, sources, room, quoted)
        )
        for stamp in scan_dates(text):
            if any(other.holds(stamp) for _, other in held):
                quoted.append(stamp.text)
            else:
                yield "D2", partial(undated, stamp, held)
        yield from in_each_reading(text, lambda blank: wrong_words(text, blank))

    problems: list[Problem] = []
    for sentence in report.sentences:
        entries = [
            entry for cite in sentence.distinct_cites if (entry := ledger.get(cite)) is not None
        ]
        sources = [(entry.id, figure) for entry in entries for figure in figures_of(entry)]
        held = [(entry.id, stamp) for entry in entries for stamp in dates_of(entry)]
        text = sentence.text
        parsed = [entry for entry in entries if entry.trust == "parsed"]
        if sentence.section == "premise":
            text = _without_quotations(text, [e for e in parsed if e.location.startswith("para")])
        if (names := _names(entries)) is not None:
            text = names.sub(" ", text)
        text, tokens = _periods(text)
        found: list[Refusal] = []
        if parsed and sentence.section != "premise":
            found.append(("D3", partial(outside, parsed)))
        quoted: list[str] = []  # what the sentence quotes right: its figures, dates and tokens
        for token in tokens:
            if any(token.casefold() in entry.text.casefold() for entry in entries):
                quoted.append(token)
            else:
                found.append(("D2", partial(untold, token)))
        found += refusals(text, sources, held, MAX_FIGURES, quoted)
        if len(scan(text)) > MAX_FIGURES:  # said first: the figures beyond the last read are not
            too_many = f"figure: a sentence states at most {MAX_FIGURES} figures; split it"
            found.insert(0, ("D2", partial(str, too_many)))
        if (
            sentence.section in _CHECKED_SECTIONS
            and sentence.kind in ("describes", "accounts")
            and not quoted
            and _NO_FIGURE_EXEMPT.search(sentence.text) is None
        ):
            found.append(("D2", partial(str, _NO_FIGURE)))
        problems += [
            Problem(code=code, where=sentence.id, message=say())
            for code, say in found[:MAX_PROBLEM_LINES]
        ]
        if len(found) > MAX_PROBLEM_LINES:
            code = found[MAX_PROBLEM_LINES][0]
            rest = more_lines(len(found) - MAX_PROBLEM_LINES)
            problems.append(Problem(code=code, where=sentence.id, message=rest))
    return tuple(problems)
```

### Step 4 — run the tests and lint and watch them pass

```text
$ python -m pytest tests/test_figures.py tests/test_verify_figures.py -q
........................................................................ [  9%]
........................................................................ [ 18%]
........................................................................ [ 28%]
........................................................................ [ 37%]
........................................................................ [ 46%]
........................................................................ [ 56%]
........................................................................ [ 65%]
........................................................................ [ 74%]
........................................................................ [ 84%]
........................................................................ [ 93%]
.................................................                        [100%]
769 passed in 0.XXs
```

```text
$ ruff check src/analyst_iv_diagnose/figures.py src/analyst_iv_diagnose/verify_figures.py tests/test_figures.py tests/test_verify_figures.py
All checks passed!
```

The rows of the rules, which now hold the 15 of this task beside the 4 of Check 1 and run through both checks:

```text
$ python -m pytest tests/test_rules.py -q
....................                                                     [100%]
20 passed in 0.XXs
```

The whole suite and the linter over everything built so far, which also run the scaffold's guard over the new files (nothing here imports Referee, numpy, scipy or yaml, or assigns to an attribute of a slice 1 module). The output is not quoted: it changes with every task.

```bash
python -m pytest -q && ruff check src tests
```

### Step 5, evidence (a record, not a step)

The writers made **101 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. Every one was refused by at least one test.
The changes are to the matcher (each of the three edits and each counted noun, both bounds of the gap and the start of `one` and `two`, and the exemptions that stay) and to Check 2: each direction word and its place (after `by`, after a hedge, after the figure with `below` and `above`, with a plus sign), the turned and the wrong-sign logic, the comparison of the hedge, an interval's one unit and two units, the weeks, ranges and dates that are taken out and must be written (in any case, in the held entry), the names (metric, segment, event, event name and id, digits between backticks, whole words, case), D3 (cited by the premise only, the quotation's length at both bounds, curly marks, the cited paragraph, the premise only), the `no figure` rule (its sections, its kinds, the exemptions, a figure held with the wrong direction or hedge), the cap of fifty figures and of twenty lines with the count of the rest, a cite repeated, the two readings, and the phrase that opens each message.

Four rows were left out as redundant: three rows of `test_verify_figures.py` that were written and then cut (a week written as a week by a cited window, a date that a cited window holds, and a unit written at both ends of an interval) and the row of `test_figures.py` that showed that only an interval at 95% was exempt, which no interval is now. Each of the then 99 changes was run without stopping at the first failing test, and none of the four rows failed for any of them; the first is also the Pass of D2 for a period token in `figures.json`, and the reinstated `95% interval` exemption is still refused by the row that reads the 95% of an interval as a figure. The 101 changes above were run on the tests without the four rows, and each is refused by a test that stays.

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/src/analyst_iv_diagnose/figures.py analyst-iv-diagnose/src/analyst_iv_diagnose/verify_figures.py analyst-iv-diagnose/tests/test_figures.py analyst-iv-diagnose/tests/test_verify_figures.py analyst-iv-diagnose/tests/data/rules/figures.json &&
  git commit -m "feat(analyst-iv-diagnose): check 2 (figures and quotations)"
)
```

**Limits.**
- No model was called and nothing needs the network or a key: every sentence is typed by hand from a row or a test, and the data is the synthetic case. Of the contract's 165 example sentences, 18 run (the 4 of Check 1 and the 14 of D2 to D4 that the case's ledger can hold) and one of its 9 battery rows (S7). Eight rows of D2 wait for entries that no task has written yet (the names row needs the change log's event entry and the relation and coverage entries; the interval and age rows, and the Fail of the counts row, need the movement and retention entries of D1 retention): a row whose cite has no entry fails loudly (`LookupError`) and is not left out silently. The Pass of the counts row says `3 checks could not be run`, and the harness's case fixture holds 4 checks that could not be run (its players tie-out among them), so the check refuses the 3 as it should (`3 is not 4`); the row waits for a fixture with a players file. The second Pass of D3 and the Fail of D8 beside it wait for the words check.
- The tests of names, intervals and ages use a ledger of 18 entries typed in the form of the families, not the entries of a run: an event name taken out of a description is tested on events written in the form `id | date | kind | scope | name: text`, which the change-log task is to write, and the rows that run through the case wait for it.
- A right number on the wrong metric or segment, and the quantities in words that `spelled_quantities` does not list, are not seen here (Check 3 reads the typed fields). That a figure which only a parsed entry holds says it is the brief's is not checked: D3 here asks only that a parsed entry stand in the premise. A direction word is read literally: an entry that holds a positive level (a retention of 5%) quoted as `below 5%` is refused as a direction and as a hedge, because `below` is read as a bound and as the sign of a change. A segment value `(other)` of a split is taken out of a sentence like any other name, and no test reads it.
- The changes of Step 5 are hand-made and not exhaustive, and the three rows that were cut were judged by those changes only.
