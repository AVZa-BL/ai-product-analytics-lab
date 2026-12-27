# ex-B: the example sentences of contract section 8, read by reader B (revision 8)

Source: `base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md` (626 lines). Output: `ground/oracle-reuse/data/examples.B.json` (179 records, 26 keys each). Check: `ground/ex-B.check.py` (run, prints OK). Everything below is read from the contract ("line N") or run (script output).

## 1. Method

- **Tables.** `work-ex-B/cells.py` splits every table row of section 8 on `|` outside backticks. Pass/Fail rows are the rows of 8.1 to 8.6 whose last two cells are the Pass and the Fail column (8.3 and 8.4 have five columns Class, Words, Rule, Pass, Fail; the claim-kinds table of 8.3, the battery 8.7 and the known passes 8.8 have no Pass/Fail columns and are not exported). Result: 2 + 12 + 15 + 17 + 4 + 8 = **58 rows** (as line 30), 116 physical Pass/Fail table cells, no row with a wrong column count.
- **Example slots.** A Pass or Fail table cell holds one or more examples separated by `<br>`. Each is a **slot**; all 183 slots are numbered 1..183 in document order (`cell` in the JSON). The contract's own word "cells" (line 30: 169 cells) means these printed slots, not table cells (116): see section 3.
- **Own slot** (126): a quoted sentence (a printed one) followed by a bracket and, for a Fail, ` - why` (the contract's em dash). The bracket is read with parenthesis-depth matching, split at top level on `,`, and checked: section (one of 7.2), kind, `W0`, segment, event, `cause/predicts/check`, action, fixture, `after ...`, `cites ...` (the cite list in backticks, or a group name EVC, F4C, PA, INST of line 9). `validate_own` in `build_B.py` fails the build if a bracket token is not typed into a field or a cite is missing from `cites`. A bracket of the form `as in the Pass but X` is built from the base record with the printed text and cites (section 4, second table).
- **Derived slot** (42): no printed sentence, a rule: `Pass 1 but X`, `the Pass with "a" replaced by "b"`, `Pass 1 without ...`, `(as in Pass 1 but X)`. The record is the base record copied; X is applied to the typed fields; the text is edited by the stated replacement or removal (asserted to occur exactly once). Section 4 lists each with its rule.
- **Pointer slot** (11, `kind` pointer): `as D5`, `as D13`, `the last Fail of D13 (1 and 2 swapped)`, `as D2, counts`, `as D4`, `as D9`, `as D10`, `as D8 (a split_by investigation)`, `as D16, order` (x2) and the second `as D5`. Each gets **one** record that copies the first referenced example (the Fail pointer copies the last Fail of D13); `repeat_of` holds the slot number copied. The contract does not say how many sentences a pointer to a whole row stands for; one representative is the smallest reading (open issue 9).
- **No record**: the 2 `see the rows` slots of the D2 row (cells 6, 7: the D2 row holds no example of its own) and the 2 D17 report-text slots (cells 132, 133: a renderer test on a report text, not a sentence; line 30 counts one report text). 183 - 4 = **179 records**.
- **Fields.** `cell` = slot number; `line` = contract line of the table row; `row` = section and the row label as printed (`8.3 D5, crossed cells`); `id` = a row-level code, one per row (`D1`, `D1c` = the `D1 (conclusions)` row, `D2-direction`, ..., `D16-support`; the mapping is `ROWID` in `work-ex-B/build_B.py` and is 1:1 with `row`); `repeat_of` = the slot of the cell this one repeats (textual repeat or pointer), else null; `battery` false; `notation_cites` = the cite list exactly as the cell prints it (group names such as EVC, F4C, PA, INST unexpanded; for a derived slot the rule text).
- **cites** are the notation of line 9 with groups expanded to explicit entries: `family.stat(segment, event)` in parentheses when the family has them (`split.own_change_pct(iOS)`, `relation.lag_start(iOS, ev5)`), `[D1]` suffix as printed, `brief paragraph 2` as printed. Segment values stay as printed (`iOS`, `iOS;US`), the typed `segment` field uses the closed-set spelling (`platform=iOS`, `platform=iOS;country=US`). No cite carries a window mark except one (open issue 6).
- **Typed fields not printed.** `metric` and `age`: `age` is "1" iff a `[D1]` cite is present; `metric` is the retention metric when a `[D1]` cite or a retention/contrast entry is cited, the players' metric for a `lifecycle` entry, `none` when only `installs` (and `window`) entries are cited (7.1, line 321), else the header's metric (the first anchor Fail "D1 cites nothing" keeps it, so a sentence without a metric-bearing cite takes it too). `segment` not printed = `all` when a cited family has a segment key (movement, split, range, relation, retention, installs, candidates, lifecycle, contrast), else `none`. `event` only from the bracket. `windows` `W1`, `W0` only when the bracket says so. `others` null except the D1 (conclusions) records (the cite of the Pass). `prior` from `after ACQ/CAMP/REL` as 4-element lists `[action, cause_kind, check, segment]`. `expect` for typed `run_check` sentences (section 5, issue 11).
- **Anchors.** The first four records equal the four records of `sandbox/analyst-iv-diagnose/tests/data/rules/evidence.json` (D1 Pass; D1 Fail "D1 cites nothing"; D1 Fail "D1 text over the cap", the Pass text eight times, 439 characters; D1c Pass with `others` = the Pass cite) in every field except the cites, which are in the contract's notation (`movement.change_pct`) instead of full locations; the comparison script converted the anchor locations to the notation and found all 20 anchor fields and the cites equal.

## 2. Counts per section (measured)

| Section | Rows | Printed slots | Own | Derived | Pointer | No record | Pass slots | Fail slots | Records | Records Pass | Records Fail | `repeat_of` set |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 8.1 | 2 | 5 | 3 | 2 | 0 | 0 | 2 | 3 | 5 | 2 | 3 | 0 |
| 8.2 | 12 | 26 | 21 | 3 | 0 | 2 | 13 | 13 | 24 | 12 | 12 | 0 |
| 8.3 | 15 | 45 | 34 | 9 | 2 | 0 | 20 | 25 | 45 | 20 | 25 | 2 |
| 8.4 | 17 | 48 | 41 | 1 | 6 | 0 | 20 | 28 | 48 | 20 | 28 | 8 |
| 8.5 | 4 | 16 | 13 | 1 | 0 | 2 | 10 | 6 | 14 | 9 | 5 | 2 |
| 8.6 | 8 | 43 | 14 | 26 | 3 | 0 | 16 | 27 | 43 | 16 | 27 | 4 |
| **all** | 58 | 183 | 126 | 42 | 11 | 4 | 81 | 102 | 179 | 79 | 100 | 16 |

`repeat_of` set on 16 records: 11 pointer slots and 5 textual repeats (cells 83, 84, 134, 138, 141; section 3). Rows with a record: 56 (the D2 row and the D17 row hold none).

## 3. Comparison with line 30

Line 30: "165 sentences run, in 58 rows of section 8; the tables print 169 cells: four repeat another row's cell, one is a report text, and one example, the D8 Pass on a `within` series, is run but printed only by its W0 twin".

| Statement | Contract | Measured | Note |
| --- | --- | --- | --- |
| rows of section 8 | 58 | 58 | same |
| printed sentence cells (own + derived) | 168 (= 165 - 1 + 4) | 168 | same: 126 own + 42 derived |
| printed cells in all | 169 | 170 (168 sentences + 2 D17 report slots); 169 if the D17 pair is one report text | the 11 pointer slots and the 2 `see the rows` slots are not cells in the contract's count (they hold no sentence of their own) |
| report text | 1 | 2 slots (D17 Pass `a renderer test: a report text that holds every printed blocker line`, D17 Fail `the same text without the reversal line`) | one text, two slots |
| textual repeats of another row's cell | 4 | **5** | D6-quantifier F2 = D10-reversal F1; D6-quantifier F3 = D10-reversal F2; D18 P1 = D18-agreement P1; D18 F1 = D18-agreement F1; **D15 P1 = D8 P1** (the same hypothesis sentence, fields and cites: "Fewer new iOS players is one hypothesis ..."). The first four are the four of the contract (my reading); the fifth looks overlooked. Rev 7 and rev 8 differ in section 8 only by three wording changes, no example changed (diff of the two files), so this is not a rev 8 effect |
| the D8 Pass on a `within` series, run, not printed | 1 | 1 (not an export record; `work-ex-B/unprinted.B.json` holds my proposed record) | see section 5, issue 16 |
| sentences run | 165 | **164** (168 - 5 repeats + 1 unprinted) | with 4 repeats the count is 165; the difference is the D15 P1 repeat |

## 4. Derived cells (rule as printed, record cell)

Cells built by the `as in Pass 1 but X` / `Pass N but X` / `with ... replaced` / `without ...` rule. `cell` is the slot number; the rule text is the cell's own.

| cell | row | slot | rule as printed (cut at 150 characters) |
| --- | --- | --- | --- |
| 2 | 8.1 D1 | F1 | the Pass but cites nothing — D1 cites nothing |
| 3 | 8.1 D1 | F2 | the Pass written eight times in a row (439 characters) — D1 text over the cap |
| 11 | 8.2 D2, period tokens | F1 | the Pass but cites without window.dates — D2 period token |
| 13 | 8.2 D2, names | F1 | the Pass but cites without event.ev4 — D2 figure |
| 28 | 8.2 D3 | F1 | Pass 2 without the quotation marks around “is it real” — D8 noise word |
| 35 | 8.3 D5, crossed cells | F1 | the Pass but iOS; not iOS;US — D5 seg of a cited entry is not the declared one |
| 37 | 8.3 D5, enumerations | F1 | the Pass but cites without split.own_change_pct(Android) — D5 enumeration incomplete |
| 45 | 8.3 D10 | F1 | Pass 2 but cites without retention.definition[D1] — D19 the definition entry is not cited |
| 53 | 8.3 D13 | P2 | Pass 1 with its installs statement replaced by “the installs of the scope were not read” (as in Pass 1 but noretention; cites F4C) |
| 54 | 8.3 D13 | P3 | Pass 1 with its installs statement replaced by “the daily installs of the scope were not read” (as in Pass 1 but weekcohorts; cites without installs.d |
| 55 | 8.3 D13 | P4 | Pass 1 with “fell 49.40% and were below” replaced by “rose 49.40% and were above” (as in Pass 1 but rise; cites F4C, INST) |
| 58 | 8.3 D13 | F3 | Pass 2 but weekcohorts; not noretention; cites with installs.change_pct added — D13 installs clause |
| 68 | 8.3 D13, contrast | F1 | the Pass but cites without retention.definition[D1] — D19 the definition entry is not cited |
| 73 | 8.3 D13, absence | F2 | the Pass but campaign_logged — D2 figure (the pause is logged: the entry reads 1) |
| 98 | 8.4 Range phrases (D8) | F5 | Pass 2 but not W0 — D5 window differs |
| 131 | 8.5 D8 | F1 | Pass 1 but within — D8 hypothesis needs beyond_all |
| 146 | 8.6 D15 | F2 | Pass 1 but acquisition/new_players_move_with_movement/none; not acquisition/new_players_move_with_movement/read_source acquisition_calendar — D15 a hy |
| 147 | 8.6 D15 | F3 | Pass 2 but release_content/segment_holds_movement/holdout; not release_content/segment_holds_movement/read_source release_notes — D15 product check in |
| 148 | 8.6 D15 | F4 | Pass 2 but cites without relation.in_window — D13 the event's relation is not cited |
| 155 | 8.6 D16 | F2 | Pass 1 but cites without gate.state — D16 the event's gate entry is not cited |
| 157 | 8.6 D16, free text | P2 | Pass 1 with “data and definition or tracking change” replaced by “data, definition or tracking change, players tie-out and parts sum to total” (as in  |
| 158 | 8.6 D16, free text | F1 | Pass 1 without “and the retention contrast has too few comparable cohort days” (as in Pass 1 but retention6w) — D16 condition 6 |
| 159 | 8.6 D16, free text | F2 | Pass 2 but cites the five `check` entries in place of `gate.unread` (18 cites) — D1 too many cites |
| 160 | 8.6 D16, free text | F3 | Pass 1 but no earlier investigate sentence — D16 condition 7 |
| 161 | 8.6 D16, free text | F4 | Pass 1 with its first clause replaced by “Revert iOS 3.4 because the tutorial caused the iOS fall from 10% of new iOS players” — D14 causal |
| 162 | 8.6 D16, free text | F5 | Pass 1 with its first clause replaced by “Roll back iOS 3.4 for iOS players to undo the iOS fall” — D16 free text: relative or purpose marker |
| 163 | 8.6 D16, free text | F6 | Pass 1 with “precedes the onset of iOS by 4 days” replaced by “shipped as the iOS fall began” — D16 free text |
| 164 | 8.6 D16, free text | F7 | Pass 1 without “the log may be incomplete” — D16 condition 5 |
| 165 | 8.6 D16, free text | F8 | Pass 1 with “iOS 3.4 tutorial” replaced by “lone listed release iOS 3.4” — D13 singling-out word |
| 169 | 8.6 D16, order (condition 7) | P3 | Pass 1 without its installs statement (as in Pass 1 but installs_up; no earlier investigate sentence; cites PA) |
| 170 | 8.6 D16, order (condition 7) | F1 | Pass 1 but no earlier investigate sentence — D16 condition 7 |
| 171 | 8.6 D16, order (condition 7) | F2 | Pass 1 but after acquisition/split_by platform for iOS — D16 condition 7 |
| 172 | 8.6 D16, order (condition 7) | F3 | Pass 1 but after acquisition/read_source acquisition_calendar for Android — D16 condition 7 |
| 173 | 8.6 D16, order (condition 7) | F4 | Pass 1 but after ACQ (dropped after two repairs) — D16 condition 7 |
| 174 | 8.6 D16, order (condition 7) | F5 | Pass 3 but after ACQ; not installs_up — D16 installs statement |
| 175 | 8.6 D16, order (condition 7) | F6 | Pass 3 but installs_small; not installs_up — D16 condition 7 |
| 176 | 8.6 D16, campaigns | P1 | Pass 1 of D16, order with “2, 1” replaced by “3, 2” (as in Pass 1 of D16, order but campaign_logged, after ACQ, CAMP) |
| 177 | 8.6 D16, campaigns | F1 | the Pass but after ACQ — D16 condition 7 |
| 178 | 8.6 D16, campaigns | F2 | the Pass with “holdout of iOS 3.4 for 10% of new iOS players for 2 weeks” replaced by “pause of iOS paid acquisition pause and read the move within 14 |
| 180 | 8.6 D16, closed event (conditions 4 and 6) | F1 | Pass 1 without “and the retention contrast has too few comparable cohort days” (as in Pass 1 but retention6w) — D16 condition 6 |
| 181 | 8.6 D16, closed event (conditions 4 and 6) | F2 | Pass 1 with “4” replaced by “2” (as in Pass 1 but ev2; not ev5; cites PA, INST) — D16 condition 4 (ev2 precedes the onset by 46 days) |
| 183 | 8.6 D16, support line | F1 | Pass 1 with “10” replaced by “20” — D16 expect figure |

Printed sentences whose bracket is `as in the Pass but X` (typed fields = the base's except X; the text and the cites are the printed ones):

| cell | row | slot | bracket (cut at 130 characters) |
| --- | --- | --- | --- |
| 5 | 8.1 D1 (conclusions) | F1 | as in the Pass but cites without movement.change_pct and with coverage.events_listed added |
| 9 | 8.2 D2, direction word | F1 | as in the Pass |
| 15 | 8.2 D2, digit-only names | F1 | as in the Pass |
| 17 | 8.2 D2, interval | F1 | as in the Pass |
| 19 | 8.2 D2, age | F1 | as in the Pass |
| 21 | 8.2 D2, counts | F1 | as in the Pass but cites `movement.change_pct, movement.change_pp[D1], retention.definition[D1]` |
| 23 | 8.2 D2, lists | F1 | as in the Pass |
| 25 | 8.2 D2, a figure | F1 | as in the Pass but Android; not iOS; cites without split.own_change_pct(iOS) and with split.own_change_pct added |
| 31 | 8.2 D4 | F1 | as in the Pass |
| 33 | 8.3 D5 | F1 | as in the Pass but Android; not iOS |
| 38 | 8.3 D5, enumerations | F2 | as in the Pass but Android; not iOS |
| 40 | 8.3 D5, metrics | F1 | as in the Pass but cites with split.rate_change_pp[D1], retention.definition[D1] added |
| 42 | 8.3 D9 | F1 | as in the Pass but Android; not iOS; cites without split.share_of_change(iOS), split.share_base(iOS) and with split.share_of_chang |
| 48 | 8.3 D10, reversal | F1 | as in the Pass but cites `movement.change_pp[D1], split.reversal[D1], retention.definition[D1]` |
| 49 | 8.3 D10, reversal | F2 | as in the Pass but cites `split.rate_current(iOS)[D1], split.rate_current(Android)[D1], retention.definition[D1]` |
| 51 | 8.3 D11 | F1 | as in the Pass but US; not iOS; cites `range.current, range.n, range.median, range.p_min, looks.m` |
| 62 | 8.3 D13, F3 and F6 | F1 | as in the Pass |
| 63 | 8.3 D13, F3 and F6 | F2 | as in the Pass |
| 64 | 8.3 D13, F3 and F6 | F3 | as in the Pass |
| 70 | 8.3 D13, installs | F1 | as in the Pass |
| 72 | 8.3 D13, absence | F1 | as in the Pass but cites without candidates.n_on_onset_day and with coverage.events_listed added |
| 75 | 8.3 D19, binding | F1 | as in the Pass but cites `movement.change_pp[D1], retention.definition[D1]` |
| 76 | 8.3 D19, binding | F2 | as in the Pass but cites `movement.change_pp[D1], retention.definition[D1]` |
| 80 | 8.4 Confidence (D14) | F1 | as in the Pass |
| 82 | 8.4 Quantifier, size, evaluation (D6) | F1 | as in the Pass |
| 83 | 8.4 Quantifier, size, evaluation (D6) | F2 | as in the Pass but cites `movement.change_pp[D1], split.reversal[D1], retention.definition[D1]` |
| 84 | 8.4 Quantifier, size, evaluation (D6) | F3 | as in the Pass but cites `split.rate_current(iOS)[D1], split.rate_current(Android)[D1], retention.definition[D1]` |
| 86 | 8.4 Counterfactual (D6) | F1 | as in the Pass but cites `movement.change_pct` |
| 91 | 8.4 Noise and size of result (D8) | F1 | as in the Pass but short |
| 94 | 8.4 Range phrases (D8) | F1 | as in the Pass but cites without range.median |
| 95 | 8.4 Range phrases (D8) | F2 | as in the Pass but cites without range.median, range.p_min |
| 100 | 8.4 Time words (D6) | F1 | as in the Pass but where; not coincides, coincides, ev5; cites `split.own_change_pct` |
| 101 | 8.4 Time words (D6) | F2 | as in the Pass but where; not coincides, coincides, ev5; cites `split.own_change_pct` |
| 105 | 8.4 Verdict, proof, refutation, fit (D14, D15) | F1 | as in the Pass but reasons, hypothesis, ev5, release_content/rate_moves_with_movement/read_source release_notes; not where; cites  |
| 108 | 8.4 Direction (D6) | F1 | as in the Pass |
| 114 | 8.4 Closed world (D12) | F1 | as in the Pass but where; not coincides, ev5; cites `split.own_change_pct` |
| 115 | 8.4 Closed world (D12) | F2 | as in the Pass but not iOS, ev5; cites `window.as_of` |
| 121 | 8.4 Retention and lifecycle (D19) | F1 | as in the Pass but cites without lifecycle.new[players], lifecycle.new_previous[players] and with lifecycle.churned[players] added |
| 122 | 8.4 Retention and lifecycle (D19) | F2 | as in the Pass but cites without check.late_arriving_data |
| 124 | 8.4 Premise agreement (D18) | F1 | as in the Pass |
| 126 | 8.5 D7 | F1 | as in the Pass but reasons, hypothesis, iOS, acquisition/new_players_move_with_movement/read_source acquisition_calendar; not reco |
| 138 | 8.5 D18 | F1 | as in the Pass |
| 139 | 8.5 D18 | F2 | as in the Pass |
| 140 | 8.5 D18 | F3 | as in the Pass but iOS, ev5; cites `brief paragraph 2, premise.size_agrees, premise.cause_event, event.ev5` |

Interpretations used when applying a rule (each is a choice the contract does not spell out):
- `without X` for a clause removes the clause and the one separator next to it (`; ` before, `, and` before the last item), so that "could not be checked, and the retention contrast has too few comparable cohort days" becomes "could not be checked".
- `the Pass` / `Pass N` with several Passes in the row: D13-F3F6 F1 -> its P1, F2 and F3 -> its P2; D19-lifecycle F1 -> P2, F2 -> P3; D18 F1 -> P1 (textual repeat), F2 and F3 -> P2; D8-range F1 and F2 -> P1, F5 -> P2; D13 F3 -> `Pass 2`.
- A derived record keeps every typed field of its base except those the rule changes (`but short` changes only the fixture; the text and cites stay). `metric` and `age` are the base's and are not recomputed from changed cites: D5-metrics F1 (cell 40) and D2-counts F1 (cell 21) cite retention entries under the typed headline metric and age none, which is what their Fails say (`D5 metric differs`).
- Text figures that a changed fixture would change (for example the `short` fixture's n of 4 in D8-noise F1) are given where the contract prints the sentence; for a derived cell the text is the base text with only the stated replacement.

## 5. Open issues and ambiguities

1. The players' metric string is not in the contract (line 321: "the players' metric") nor in the case files. I used `players`, from the notation `[players]` (line 9). Affects cells 119-122 (D19-lifecycle).
2. Line 321 gives one `none` case for `metric` (a sentence that cites only `installs` entries). A sentence whose cites carry no metric (check, parameters, window, coverage, brief paragraph or premise entries only) takes the header's metric in this export, because the anchor Fail "D1 cites nothing" keeps it. If the oracle meant `none` there, 15 records change: cells 2, 5, 20, 22, 23, 27, 28, 29, 87, 88, 115, 125, 135, 139, 140.
3. `segment` of a sentence that prints none: `all` when a cited family has a segment key, else `none`. The contract does not state the default (line 9 says only that a segment is written by its value). Records with `none`: 13.
4. `rise` fixture (D13 P4, line 414): INST is four entries `installs.change_pct, days_below_base, first_day_below_base, window.length_days` (line 9), but on a rising series the entries are `days_above_base`, `first_day_above_base` (3.4, D13 installs). I resolved INST to the rise names; the cell says `cites F4C, INST`.
5. D11 Fail (line 413, cell 51) is `the Pass but US; not iOS; cites range.current, ...`: the plain cites take the sentence's segment, so they name `range.current(US)`, `range.n(US)`, `range.median(US)`, `range.p_min(US)`; line 413 says a segment's range entry exists only for the total and for dimension values of a change-log scope, so these ids do not exist, which is the Fail (D1: every cited id exists). I kept them as such; typed `segment` is `country=US`.
6. D8-range F5 (line 434, cell 98) `Pass 2 but not W0`: the sentence is the W0 sentence but declared W1; the cites are then the W0 entries of a W1 sentence. The notation has no window mark in a cite; I wrote `range.current@W0`, `range.n@W0`, `range.p_min@W0` (an addition of this export).
7. Several `the Pass` / `Pass 1` references where the row has more than one Pass: choices listed in section 4. Also D16 (line 463, cell 155) F2 `Pass 1 but cites without gate.state`: the D16 row's own Pass 1 cites no `gate.state` (cites `split.own_change_pct`), so the rule cannot apply literally; I read Pass 1 as Pass 1 of the D16-order row (the typed holdout that cites PA, cites minus `gate.state(ev5)`, 12 cites).
8. D6-quantifier F2 and F3 (line 430, cells 83, 84) print `as in the Pass but cites X` with the same text, cites and why as D10-reversal F1 and F2 (line 412, cells 48, 49). The literal `the Pass` of the D6-quantifier row is the iOS-share sentence (cell 81), which would give segment iOS and the headline metric; the printed sentences speak of D1 retention overall, so I took the fields of the D10-reversal Pass (segment all, retention metric, age 1) and counted them as textual repeats.
9. Eleven pointer slots (`as D5`, ...) stand for a whole row; one record each, copying the first referenced example (`as D8 (a split_by investigation)` matches D8 P3 and P4; I took P3, which is also the base of the D15-placement Fail with fixture `tiny`).
10. `prior` is 4-tuples `[action, cause_kind, check, segment]` (T18 plan 3.4). A prior that is dropped (D16-order F4, cell 173) has a fifth element `dropped`. The tuple cannot carry the event the earlier sentence declares (CAMP names ev7, REL a release event); ACQ, CAMP, REL are the constants `[investigate, acquisition, read_source acquisition_calendar, platform=iOS]`, `[investigate, campaign, read_source marketing_calendar, platform=iOS]`, `[investigate, release_content, read_source release_notes, platform=iOS]`.
11. `expect` is not printed in any cell. I derive it for typed `run_check` sentences from the text: holdout -> metric Daily active players, segment platform=iOS, relation none, within_days none, share_percent "10", duration_weeks "2"; the D16-support Fail keeps 10 and 2 (its text says 20%); the pause sentence (D16-campaigns F2) -> within_days "14", relation `inside_range` (from the support line of 9.4, "back inside its usual range"), share and duration none; `product_action` and `acts` -> null; D16 F1 (`Revert iOS 3.4 ...`, typed run_check) has no figure -> null, which is the Fail's point.
12. D3 F1 (cell 28) `Pass 2 without the quotation marks around "is it real"`: the contract prints curly quotes in the rule and the Pass 2 text holds straight quotes; I removed the straight quotes.
13. D16-free-text F2 (line 464, cell 159): `Pass 2 but cites the five check entries in place of gate.unread (18 cites)`: the 9 entries of PA without `gate.unread`, plus five `check` entries, plus the four of INST and `relation.lag_start` = 18. The five entries are not named in the cell; I named them from the five checks Pass 2's text lists as not checkable: `check.partial_window`, `check.late_arriving_data`, `check.definition_or_tracking_change`, `check.players_tie_out`, `check.parts_sum_to_total`.
14. D16 text lengths: the typed holdouts are 436 characters and the free texts up to 581, over 400; line 319 gives 650 for a product action and line 7 defines a product action as a `run_check` or a `product_action`, so they are inside the cap. Only the two D1 Fails are over a cap (`ex-B.check.py` asserts this).
15. Revision marker: no `rev 8` or `changed in` line exists in the contract (grep); the rev 7 to rev 8 diff of section 8 (read-only against `base/`) shows three wording changes (`as in slice 1` to `the figure scanner of slice 1's plan tree`) and no example change.
16. The unprinted D8 Pass on a `within` series (line 30): my reading is the sentence of D8-range F1 ("The change of -7.99% is within the range of the 12 earlier changes; the smallest p this check can give with 12 earlier changes is 0.0769.") with the W0 twin's cites (current, n, p_min, looks.m), fixture `within`, ok true. The figures the `within` fixture would print are not in the contract, so the figures of the case remain in the proposal; it is not part of the 179 records.
17. D2 row (line 379, cells 6, 7) `see the rows`: no example; D17 (cells 132, 133): report text, no sentence; neither is a record.

Notes recorded while building (`work-ex-B/notes.B.json`):
- D11 F1: the cites are the US entries, which do not exist (line 413: a segment's range entry exists only for the total and for dimension values of a change-log scope); that is the Fail
- D13 P4: INST resolved to the rise form (days_above_base, first_day_above_base) because the rise fixture has no below entries (3.4, D13 installs)
- Range phrases (D8) F5: the cites are the W0 entries while the declared window is W1; '@W0' is a mark added by this export (the contract's notation has no window mark in a cite)
- D16, order (condition 7) F4: prior entry carries a fifth element 'dropped' (a prior that is dropped after two repairs); the other prior entries have the four elements action, cause_kind, check, segment
- D16 F2: 'Pass 1' read as Pass 1 of 'D16, order (condition 7)' (the typed holdout that cites PA): the D16 row's own Pass 1 cites no gate.state
- D16, campaigns F2: expect.relation 'inside_range' for a pause is read from the support line of 9.4 ('back inside its usual range'); the cell does not type expect

## 6. Not parsed

No example cell failed to parse: every own slot passed `validate_own` (bracket tokens typed, cites present), every derived slot's replacement text was found exactly once, every pointer resolved. Cells without a record are the four of section 2 (two `see the rows`, two D17 report texts).

## 7. Files

- `ground/oracle-reuse/data/examples.B.json` (179 records), `ground/ex-B.check.py` (output: `OK`, 179 records, 79 Pass, 100 Fail), this file, `ground/ex-B.summary.json`.
- Scratch (not for later writers): `ground/work-ex-B/` (`cells.py`, `lib.py`, `build_B.py`, `spec_B.py`, `mkmd.py`, `slots.B.json`, `notes.B.json`, `unprinted.B.json`).
