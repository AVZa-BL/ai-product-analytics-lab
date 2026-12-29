from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/T36.tpl.md")
t = P.read_text(encoding="utf-8")


def sub(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:80])
    t = t.replace(old, new)


# Why
sub("give a retention figure with no age or two,",
    "give a retention figure with no age, two ages, or another age than the one it declares,")
sub("end the filter of an event with an installs clause that the ledger does not allow,",
    "end the filter of an event, or say on its own, an installs statement whose figures are not the ledger's,")

# Step 1 counts
sub("`tests/test_retention_words.py` holds 6 tests of 24 rows", "`tests/test_retention_words.py` holds 8 tests of 38 rows")
sub("adds 46 rows to `tests/test_rules.py` (19 Pass and 27 Fail:", "adds 51 rows to `tests/test_rules.py` (20 Pass and 31 Fail:")

# the table: two new tests after the reversal test
sub("""| A reversal or a shift written over entries that say otherwise. |
""", """| A reversal or a shift written over entries that say otherwise. |
| `test_a_figure_of_the_installs_statement_that_is_not_its_entrys_is_refused` (12 rows) | The statement `<series> installs fell <x>% and were below the same weekday of the base week on <d> of the <w> days, first on <date>` with one figure changed (the percent, the days below the base week, the days of the window, the first day), in three places (the filter of an event sentence, a sentence of its own, the clause of a product action); each is read against the installs entries of the series and refused with the phrase of its slot. | A statement checked by its shape only, so that `6 of the 7 days` or `2 of the 14 days` passes whatever the ledger holds. |
| `test_a_sentence_writes_the_age_it_declares_on_a_ledger_of_two_ages` (2 rows) | A ledger that holds the retention at D1 and at D7: the sentence of the age 7 that writes `D7` is met, and the same sentence written with `D1` (the age that the label of the metric names) is refused with `D19 the age written is D1`. | An age rule that counts the `D<n>` tokens or compares them with one fixed age, so that a sentence declares one age and writes another. |
""")
sub("The data files hold 209 rows (74 Pass and 135 Fail)", "The data files hold 214 rows (75 Pass and 139 Fail)")
sub("| `tests/data/rules/retention_words.json` (46 rows of `test_rules.py`) |", "| `tests/data/rules/retention_words.json` (51 rows of `test_rules.py`) |")
sub("(both effects, dimension, `marginal`, shares, the reversal form with its entry, its terms and its direction word), the age and definition of D19,",
    "(both effects, dimension, `marginal`, shares, `shifted toward` and `shifted towards`, the reversal form with its entry, its terms and its direction word), the age and definition of D19 (the age a sentence declares, none, a second, and a sentence that cites a contrast entry under another metric),")
sub("the installs clause and the contrast frame, the looks phrase of D8,",
    "the installs clause, the installs statement of a sentence with no event and the contrast frame, the looks phrase of D8,")

# Step 2
sub("so the slot cases get another problem (a figure, a date, or `no frame of D13 stands`) and not the `D13 frame slot` that they assert, the 24 rows that fail are the ones whose rule is new (4 of `contrast.json` and 20 of `retention_words.json`), the 13 forms are not refused,",
    "so the slot cases get another problem (a figure, a date, or `no frame of D13 stands`) or none, and not the `D13 frame slot` that they assert, a sentence of the age 7 that writes `D1` is met, the 28 rows that fail are the ones whose rule is new (4 of `contrast.json` and 24 of `retention_words.json`), the 13 forms are not refused,")
sub("The 26 rows of `retention_words.json` that pass are", "The 27 rows of `retention_words.json` that pass are")
sub("@@INCLUDE /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/T36.red.txt lines=72-132@@",
    "@@INCLUDE /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/T36.red.txt lines=89-166@@")

# Step 3
sub("The installs clause of an event filter is compared with what the ledger holds for the series of the frame: the statement where its days are read, `daily` where only its weeks are, `none` where it has no installs entry.",
    "The installs clause of an event filter is compared with what the ledger holds for the series of the frame: the statement where its days are read, `daily` where only its weeks are, `none` where it has no installs entry. A statement is read slot by slot against those entries, in the filter, in a sentence of its own and in the clause of a product action: its percent (with the sign of its verb) against `change_pct`, its days below or above the base week against `days_below_base` or `days_above_base`, the days of the window against the `length_days` of the window and its first day against `first_day_below_base` or `first_day_above_base`; the series is not read from the words, because D5 already refuses a segment that is not the declared one.")
sub("`audience`, `mix shift` and `shifted toward` cite the two shares of the declared segment,",
    "`audience`, `mix shift` and `shifted toward` or `shifted towards` cite the two shares of the declared segment,")
sub("A sentence of a retention metric that the ledger defines and that declares an age cites the definition entry, writes the age as `D<N>` and names one age (D19).",
    "A sentence that declares an age and is about a retention metric that the ledger defines, or cites a contrast entry whatever metric it declares (the contrast entries carry no metric), cites the definition entry, writes the age it declares as `D<N>` and no other age, and writes no age in another form (D19): a sentence that writes `D7` for the age 1, writes no `D<n>` (`Next-day`, `d1`, `W1`, nothing), writes two ages or writes `N-day` is refused. A sentence that cites an installs, relation or event entry is not a retention sentence for that reason: those entries carry the metric of their own sentences.")
sub("`tests/test_event_frames.py` takes the statement as the default installs clause of an event filter (the case ledger holds the days), and loses the two cases that put the daily and the stated clause to the case, which the matrix of `tests/test_retention_words.py` puts to three ledgers.",
    "`tests/test_event_frames.py` takes the statement as the default installs clause of an event filter (the case ledger holds the days), loses the two cases that put the daily and the stated clause to the case, which the matrix of `tests/test_retention_words.py` puts to three ledgers, and expects the statement that rose to be refused as `D13 frame slot`, because the case ledger holds a fall.")
sub("`tests/test_verify_binding.py` cites the definition entry in the case of a relation that carries the headline's metric.",
    "`tests/test_verify_binding.py` declares no age in the case of a relation that carries the headline's metric, since its text is a frame and writes no `D<n>`, which a sentence that declares an age must.")

# Step 5
sub("to D19 (the definition entry, the number of ages, the `N-day` form, the metrics it applies to),",
    "to D19 (the definition entry, the number of ages, the age written against the age declared, no age written, the `N-day` form, the metrics it applies to, the sentence that cites a contrast entry),")
sub("to each of the three installs clauses and the series they are read for,",
    "to each of the three installs clauses and the series they are read for, to each figure of the installs statement (the percent and its sign, the side, the days, the window, the first day) and each place where the statement is read (the filter, a sentence of its own, a product action),")
sub("to the two hypothesis-only forms in either direction,", "to the two hypothesis-only forms in either direction, to `shifted towards`,")

# Limits
sub("- The words `behaviour` and `within <segment>` of D10",
    "- The installs statement is read against the installs entries of the series that the ledger holds, as the clause is, and not against the entries that the sentence cites: a statement whose figures are right but that does not cite the `length_days` of the window is not refused for it. The series words of the statement and the word `day` or `days` after the window are not compared with the entries.\n"
    "- A sentence that declares an age must write `D<n>`, so a sentence of a retention headline that is only a frame (an event, a relation) and writes no `D<n>` must declare no age, as the refusal says. A form that is not `D<n>` (`d1`, `W1`, `Next-day`, a fullwidth digit) is a sentence that writes no age. Of the forms of a shift only `shifted toward` and `shifted towards` are read; `moved toward` is not a form of the contract's list.\n"
    "- The words `behaviour` and `within <segment>` of D10")
P.write_text(t, encoding="utf-8")
