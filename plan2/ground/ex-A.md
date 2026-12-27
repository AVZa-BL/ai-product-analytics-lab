# ex-A: export of the example sentences of contract section 8

Reader A, independent of ex-B (no file of ex-B and no other export was opened). Source: `plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md` (626 lines, revision 8). Output: `oracle-reuse/data/examples.A.json` (168 records), checked by `ex-A.check.py`. Line numbers below are lines of the contract.

## 1. Method

1. `work-ex-A/extract.py` splits the section 8 tables on unescaped pipes outside backticks (8.1 to 8.6: 58 rows with a Pass and a Fail cell; 8.3's claim-kind table, the 8.7 battery and the 8.8 known passes have no Pass/Fail cells and are not exported; `battery` is false everywhere). Every row has the same column count.
2. `work-ex-A/list.py` cuts each Pass and Fail cell at `<br>` into items: **183 printed items** (81 Pass, 102 Fail), one line each in `work-ex-A/items.txt`.
3. `work-ex-A/lib.py` parses the bracket notation of contract line 9 (section; kind, default `describes`; `W0`; segment; event; cause/predicts/check; action; fixture; `after ACQ[, CAMP, REL]`; cites), expands the cite groups EVC, F4C, PA, INST (line 9; INST in its `rise` form with `days_above_base`, `first_day_above_base` for fixture `rise`), and applies the declared-segment and declared-event defaults to give `cites` (`family.stat(segment, event)`; `[D1]` suffix kept). `notation_cites` holds the same cites with the defaults left out, as the contract writes them.
4. `work-ex-A/build.py` turns every item into a record. A cell with a full bracket is parsed (`fresh`). A cell that says `as in Pass N but X` or `the Pass but X` or `Pass N with A replaced by B` is built from its base record by the edits X (`D`, `PT` in the code). A cell whose text repeats another cell's text is a textual repeat (`rep`): all fields are copied from the original cell and `repeat_of` names its cell number. `work-ex-A/dump.py` writes the file with `ensure_ascii=False, indent=1`.
5. `work-ex-A/verify.py` (run): for all 168 records `ok` equals the cell's Pass or Fail column, `why` equals the text after the dash of a Fail cell, `line` and `row` equal the table row, and for every cell that prints its sentence between quotes the record's `text` equals the printed sentence (0 differences). The text of a derived sentence (`Pass 1 with A replaced by B`) cannot be compared with a printed sentence; it is the base text with the stated edit.
6. Cell numbers (`cell`) run 1 to 170 over the 170 printed cells that carry their own text; the two D17 cells hold numbers 122 and 123 but have no record, so the file holds 168 records. The 13 cells that print only a pointer have no number.

Record fields: the 20 anchor keys in the order of the task, then `row` (`8.x <row name>`), `cell`, `line` (contract line of the row), `repeat_of` (cell number or null), `battery` (false), `notation_cites`. `id` is the rule id of the row (`D1`, `D1c` for the conclusions row; rows of 8.4 that name two ids join them with `+`: `D14+D15`, `D9+D13`). The first four records equal the old anchors (D1 Pass, D1 Fail `cites nothing`, D1 Fail `text over the cap`, D1c Pass), as `ex-A.check.py` asserts.

## 2. Counts per contract section

| section | rows | printed items (Pass/Fail) | pointer-only cells | report-text cells | records (Pass/Fail) | textual repeats | derived by `as in Pass N but X` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 8.1 | 2 | 5 (2/3) | 0 | 0 | 5 (2/3) | 0 | 3 |
| 8.2 | 12 | 26 (13/13) | 2 | 0 | 24 (12/12) | 0 | 11 |
| 8.3 | 15 | 45 (20/25) | 2 | 0 | 43 (19/24) | 0 | 23 |
| 8.4 | 17 | 48 (20/28) | 6 | 0 | 42 (14/28) | 2 | 16 |
| 8.5 | 4 | 16 (10/6) | 0 | 2 | 14 (9/5) | 2 | 4 |
| 8.6 | 8 | 43 (16/27) | 3 | 0 | 40 (13/27) | 1 | 26 |
| total | 58 | 183 (81/102) | 13 | 2 | 168 (69/99) | 5 | 83 |

Of the 168 records, 5 are textual repeats of another record, so 163 are distinct sentences: 80 are printed in full with their own bracket and 83 are derived (41 print the sentence and derive only fields and cites; 42 also derive the sentence text from the base). 55 of the 58 rows have records; the three rows without a record are D2 (8.2, line 379: both cells point to the rows below), `D13, slots` (8.3, line 416: both cells are pointers) and D17 (8.5, line 454: both cells are report texts).

Per row (document order; `P/F` printed items; `ptr` pointer-only cells; `rec` records Pass/Fail; `rep` textual repeats; `der` derived cells; `cells` the record cell numbers):

| row | line | P/F | ptr | rec | rep | der | cells |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 8.1 D1 | 372 | 1/2 | 0 | 1/2 | 0 | 2 | 1-3 |
| 8.1 D1 (conclusions) | 373 | 1/1 | 0 | 1/1 | 0 | 1 | 4-5 |
| 8.2 D2 | 379 | 1/1 | 2 | 0/0 | 0 | 0 | - |
| 8.2 D2, direction word | 380 | 1/1 | 0 | 1/1 | 0 | 1 | 6-7 |
| 8.2 D2, period tokens | 381 | 1/1 | 0 | 1/1 | 0 | 1 | 8-9 |
| 8.2 D2, names | 382 | 1/1 | 0 | 1/1 | 0 | 1 | 10-11 |
| 8.2 D2, digit-only names | 383 | 1/1 | 0 | 1/1 | 0 | 1 | 12-13 |
| 8.2 D2, interval | 384 | 1/1 | 0 | 1/1 | 0 | 1 | 14-15 |
| 8.2 D2, age | 385 | 1/1 | 0 | 1/1 | 0 | 1 | 16-17 |
| 8.2 D2, counts | 386 | 1/1 | 0 | 1/1 | 0 | 1 | 18-19 |
| 8.2 D2, lists | 387 | 1/1 | 0 | 1/1 | 0 | 1 | 20-21 |
| 8.2 D2, a figure | 388 | 1/1 | 0 | 1/1 | 0 | 1 | 22-23 |
| 8.2 D3 | 389 | 2/2 | 0 | 2/2 | 0 | 1 | 24-27 |
| 8.2 D4 | 390 | 1/1 | 0 | 1/1 | 0 | 1 | 28-29 |
| 8.3 D5 | 406 | 1/1 | 0 | 1/1 | 0 | 1 | 30-31 |
| 8.3 D5, crossed cells | 407 | 1/1 | 0 | 1/1 | 0 | 1 | 32-33 |
| 8.3 D5, enumerations | 408 | 1/2 | 0 | 1/2 | 0 | 2 | 34-36 |
| 8.3 D5, metrics | 409 | 1/1 | 0 | 1/1 | 0 | 1 | 37-38 |
| 8.3 D9 | 410 | 1/1 | 0 | 1/1 | 0 | 1 | 39-40 |
| 8.3 D10 | 411 | 2/2 | 0 | 2/2 | 0 | 1 | 41-44 |
| 8.3 D10, reversal | 412 | 1/2 | 0 | 1/2 | 0 | 2 | 45-47 |
| 8.3 D11 | 413 | 1/1 | 0 | 1/1 | 0 | 1 | 48-49 |
| 8.3 D13 | 414 | 4/4 | 0 | 4/4 | 0 | 4 | 50-57 |
| 8.3 D13, F3 and F6 | 415 | 2/3 | 0 | 2/3 | 0 | 3 | 58-62 |
| 8.3 D13, slots | 416 | 1/1 | 2 | 0/0 | 0 | 0 | - |
| 8.3 D13, contrast | 417 | 1/1 | 0 | 1/1 | 0 | 1 | 63-64 |
| 8.3 D13, installs | 418 | 1/1 | 0 | 1/1 | 0 | 1 | 65-66 |
| 8.3 D13, absence | 419 | 1/2 | 0 | 1/2 | 0 | 2 | 67-69 |
| 8.3 D19, binding | 420 | 1/2 | 0 | 1/2 | 0 | 2 | 70-72 |
| 8.4 Causal (D14) | 428 | 1/1 | 1 | 0/1 | 0 | 0 | 73-73 |
| 8.4 Confidence (D14) | 429 | 1/1 | 0 | 1/1 | 0 | 1 | 74-75 |
| 8.4 Quantifier, size, evaluation (D6) | 430 | 1/3 | 0 | 1/3 | 2 | 1 | 76-79 |
| 8.4 Counterfactual (D6) | 431 | 1/1 | 0 | 1/1 | 0 | 1 | 80-81 |
| 8.4 Equivalence (D6) | 432 | 1/2 | 1 | 0/2 | 0 | 0 | 82-83 |
| 8.4 Noise and size of result (D8) | 433 | 1/1 | 0 | 1/1 | 0 | 1 | 84-85 |
| 8.4 Range phrases (D8) | 434 | 2/5 | 0 | 2/5 | 0 | 3 | 86-92 |
| 8.4 Time words (D6) | 435 | 1/2 | 0 | 1/2 | 0 | 2 | 93-95 |
| 8.4 Forecast and persistence (D6) | 436 | 1/1 | 1 | 0/1 | 0 | 0 | 96-96 |
| 8.4 Verdict, proof, refutation, fit (D14, D15) | 437 | 1/2 | 0 | 1/2 | 0 | 1 | 97-99 |
| 8.4 Direction (D6) | 438 | 1/1 | 0 | 1/1 | 0 | 1 | 100-101 |
| 8.4 Share and coincidence (D9, D13) | 439 | 1/1 | 1 | 0/1 | 0 | 0 | 102-102 |
| 8.4 Singling out (D13) | 440 | 1/1 | 1 | 0/1 | 0 | 0 | 103-103 |
| 8.4 Closed world (D12) | 441 | 1/2 | 0 | 1/2 | 0 | 2 | 104-106 |
| 8.4 Mix and rate (D10) | 442 | 1/1 | 1 | 0/1 | 0 | 0 | 107-107 |
| 8.4 Retention and lifecycle (D19) | 443 | 3/2 | 0 | 3/2 | 0 | 2 | 108-112 |
| 8.4 Premise agreement (D18) | 444 | 1/1 | 0 | 1/1 | 0 | 1 | 113-114 |
| 8.5 D7 | 452 | 1/1 | 0 | 1/1 | 0 | 1 | 115-116 |
| 8.5 D8 | 453 | 4/1 | 0 | 4/1 | 0 | 1 | 117-121 |
| 8.5 D17 | 454 | 1/1 | 2 | 0/0 | 0 | 0 | - |
| 8.5 D18 | 455 | 4/3 | 0 | 4/3 | 2 | 2 | 124-130 |
| 8.6 D15 | 461 | 4/4 | 0 | 4/4 | 1 | 3 | 131-138 |
| 8.6 D15, placement | 462 | 1/1 | 1 | 0/1 | 0 | 0 | 139-139 |
| 8.6 D16 | 463 | 3/2 | 0 | 3/2 | 0 | 1 | 140-144 |
| 8.6 D16, free text | 464 | 2/9 | 0 | 2/9 | 0 | 9 | 145-155 |
| 8.6 D16, order (condition 7) | 465 | 3/6 | 0 | 3/6 | 0 | 7 | 156-164 |
| 8.6 D16, campaigns | 466 | 1/2 | 0 | 1/2 | 0 | 3 | 165-167 |
| 8.6 D16, closed event (conditions 4 and 6) | 467 | 1/2 | 1 | 0/2 | 0 | 2 | 168-169 |
| 8.6 D16, support line | 468 | 1/1 | 1 | 0/1 | 0 | 1 | 170-170 |

## 3. Cells that could not be parsed into a record

15 of the 183 printed items have no record.

| line | row | cell | what it prints | why no record |
| --- | --- | --- | --- | --- |
| 379 | 8.2 D2 | Pass | see the rows | prints only a pointer to other cells; it adds no sentence of its own |
| 379 | 8.2 D2 | Fail | see the rows | prints only a pointer to other cells; it adds no sentence of its own |
| 416 | 8.3 D13, slots | Pass | as D13 | prints only a pointer to other cells; it adds no sentence of its own |
| 416 | 8.3 D13, slots | Fail | the last Fail of D13 (1 and 2 swapped) | prints only a pointer to other cells; it adds no sentence of its own |
| 428 | 8.4 Causal (D14) | Pass | as D5 | prints only a pointer to other cells; it adds no sentence of its own |
| 432 | 8.4 Equivalence (D6) | Pass | as D2, counts | prints only a pointer to other cells; it adds no sentence of its own |
| 436 | 8.4 Forecast and persistence (D6) | Pass | as D4 | prints only a pointer to other cells; it adds no sentence of its own |
| 439 | 8.4 Share and coincidence (D9, D13) | Pass | as D9 | prints only a pointer to other cells; it adds no sentence of its own |
| 440 | 8.4 Singling out (D13) | Pass | as D5 | prints only a pointer to other cells; it adds no sentence of its own |
| 442 | 8.4 Mix and rate (D10) | Pass | as D10 | prints only a pointer to other cells; it adds no sentence of its own |
| 454 | 8.5 D17 | Pass | a renderer test: a report text that holds every printed blocker line | a renderer test: the cell is a report text, not a model sentence (D17); no typed fields |
| 454 | 8.5 D17 | Fail | the same text without the `reversal` line — D17 line missing | a renderer test: the cell is a report text, not a model sentence (D17); no typed fields |
| 462 | 8.6 D15, placement | Pass | as D8 (a `split_by` investigation) | prints only a pointer to other cells; it adds no sentence of its own |
| 467 | 8.6 D16, closed event (conditions 4 and 6) | Pass | as D16, order | prints only a pointer to other cells; it adds no sentence of its own |
| 468 | 8.6 D16, support line | Pass | as D16, order | prints only a pointer to other cells; it adds no sentence of its own |

Pointer reading: `as D5`, `as D2, counts`, `as D4`, `as D9`, `as D10`, `as D13`, `as D16, order`, `as D8 (a split_by investigation)` are references to the Pass of another row; none is a sentence the row adds, and none is a textual repeat in the sense of the contract (the other cell is printed once and the pointer prints no sentence). If a later reader wants them as records, the referent is the row named in the pointer.

## 4. The comparison with contract line 30

Contract line 30: "165 sentences run, in 58 rows of section 8; the tables print 169 cells: four repeat another row's cell, one is a report text, and one example, the D8 Pass on a `within` series, is run but printed only by its W0 twin".

| statement | line 30 | counted here | command or reading |
| --- | --- | --- | --- |
| rows of section 8 | 58 | 58 | `count.py`: 2+12+15+17+4+8 |
| printed cells with text | 169 | 170 | 183 printed items minus 13 pointer-only cells (`items.txt`, `build.py`); the two D17 cells are among the 170 |
| cells that repeat another row's cell | 4 | 5 | D15 Pass 1 = D8 Pass 1; D18 Pass 1 and Fail 1 = the two `Premise agreement` cells of 8.4; `Quantifier` Fail 2 and Fail 3 = `D10, reversal` Fail 1 and Fail 2 (cells 46/78, 47/79, 113/124, 114/128, 117/131 in `repeat_of`) |
| report text | 1 | 1 or 2 | the D17 Pass is a report text; the D17 Fail is the same text without the `reversal` line, also a report text; neither is a sentence with typed fields |
| hidden example | 1 | 1 (not printed, not exported) | the D8 Pass on a `within` series; see below |
| sentences run | 165 | 165 only if the D17 Fail counts as a run sentence | 170 - 5 repeats - 1 (D17 Pass) + 1 hidden = 165; with both D17 cells excluded: 170 - 5 - 2 + 1 = 164 |

So the contract's three printed numbers (169, 4, 165) cannot all be reproduced: I find one more printed cell and one more repeat than line 30 says, which cancel in the total of 165 only if the D17 Fail is counted as a run sentence and the D17 Pass is not. Rev 7 of the design is not available here (`plan2/contract/CONTRACT.md.rev7` is the interface contract for task writers, a different document), so I cannot say which cell rev 8 added or whether the 169 and the 4 of line 30 predate it (unverified guess: a repeat cell was added in rev 8 without the counts being updated). This is an open issue, not a choice.

**The hidden example.** The D8 Pass on a `within` series is run but not printed as a cell (line 30); its W0 twin is printed: cell 87, the Pass 2 of `Range phrases (D8)` (line 434, W0, "The change of the base window, 0.14%, is within the range of the 11 earlier changes; ..."). I did not export it. My reconstruction, not in the contract: the same row's Fail 1 (cell 88, "The change of -7.99% is within the range of the 12 earlier changes; the smallest p this check can give with 12 earlier changes is 0.0769.", cites `range.current, range.n, range.p_min, looks.m`, W1, segment all) is refused on the case only because the total's position there is `beyond_all` (problem `D8 phrase against the position`); on fixture `within` (the total's `range.position` is `within`, line 22) the same sentence is the missing Pass, `ok` true, `section` `what_moved`, `kind` `describes`.

## 5. Cells derived by the `as in Pass N but X` rule

`cell <- base cell`; `fields` = the cell prints its sentence and the record takes typed fields and cites from the base with the changes X; `text` = the sentence too is the base sentence with the printed edit. Base cell numbers are cell numbers of this file.

- fields (41): 5<-4, 7<-6, 13<-12, 15<-14, 17<-16, 19<-18, 21<-20, 23<-22, 29<-28, 31<-30, 36<-34, 38<-37, 40<-39, 46<-45, 47<-45, 49<-48, 60<-58, 61<-59, 62<-59, 66<-65, 68<-67, 71<-70, 72<-70, 75<-74, 77<-76, 81<-80, 85<-84, 88<-86, 89<-86, 94<-93, 95<-93, 98<-97, 101<-100, 105<-104, 106<-104, 111<-109, 112<-110, 114<-113, 116<-115, 129<-125, 130<-113
- text and fields (42): 2<-1, 3<-1, 9<-8, 11<-10, 26<-25, 33<-32, 35<-34, 43<-42, 51<-50, 52<-50, 53<-50, 56<-51, 64<-63, 69<-67, 92<-87, 121<-117, 136<-131, 137<-132, 138<-132, 144<-156, 146<-145, 147<-145, 148<-146, 149<-145, 150<-145, 151<-145, 152<-145, 153<-145, 154<-145, 158<-156, 159<-156, 160<-156, 161<-156, 162<-156, 163<-158, 164<-158, 165<-156, 166<-165, 167<-165, 168<-156, 169<-156, 170<-156

Derived records keep the base's `metric` and `age` literally, and the base's `others`; they are not re-computed from the new cites. Where the new cites then disagree with a kept value (the cite-based default would differ), the cells are 19 (D2 counts Fail: base metric Daily active players, cites carry `[D1]`), 38 (D5 metrics Fail: same) and 81 (Counterfactual Fail: kept retention metric, cites only `movement.change_pct`). See open issue 11.

## 6. Conventions

- `metric`: the header metric `Daily active players` for a sentence about the headline; `D1 retention of installs` (the retention metric of the case, contract line 11) when a cite has `[D1]` or starts with `retention.` or `contrast.`; `?` for a sentence on `lifecycle` entries (cells 109 to 112): the contract names that metric only by the notation token `[players]` (line 9) and gives no name (7.1 row, line 321), so the metric is not stated; `none` for a sentence that cites only `installs` entries and `window` (7.1 `metric` row, line 321). Sentences that cite no metric-carrying entry (cells 2, 5, 18, 20, 21, 25, 26, 27, 82, 106, 115: no cites, or only `coverage`, `check`, `parameters` or `window`) take the header metric, as the old anchor 2 (`D1` Fail, cites nothing) does; the contract is silent.
- `age`: the string `1` for a sentence with `[D1]` cites (key value `age="1"`, line 9), `none` otherwise (7.1 `age` row, line 325).
- `segment`: the enum form `platform=iOS`, `country=US`, `platform=iOS;country=US`, `tier=2`, `all`.
- `prior`: one entry `[action, cause_kind, check, segment]` per earlier `investigate` sentence named after `after` (ACQ, CAMP, REL as defined in line 9; segment platform=iOS), in the order named; an earlier sentence the cell marks as dropped carries a fifth element `"dropped"` (D16 order Fail with `after ACQ (dropped after two repairs)`, cell 162; the old harness leaves a dropped prior out, so a consumer should do the same).
- `others`: null except where the cell is a conclusions sentence (D1c: `others` = the sentence's own cites, as the old anchor has it; the D1c Fail inherits the Pass's).
- `expect` (7.1 `expect` row, line 329: `run_check` only): filled for the `run_check` sentences whose text states the figures (holdout: share 10, duration 2, relation none, within_days none; the pause sentence, cell 167: within_days 14 from `within 14 days`, share and duration none, and `relation` written `?` because the sentence does not say inside_range or outside_range and the contract does not give it for the pause example; the `expect figure` Fail has share 20); `relation` is `none` in the holdout cells because those sentences state no range comparison (`none` is the 7.1 value for unused, line 314); null for every other record, including the rollback Fail (cell 143), whose text states no figure. Metric and segment are the sentence's.
- `windows`: `W1` except where the cell says `W0`; `none` is never used. `fixture`: `case` unless the cell names one.
- Fail `why` is the text after the dash of the cell, starting with the problem code (`D14 causal`). Pass `why` is empty.

## 7. Ambiguities (each is also in open_issues of the summary)

1. Metric name of the players' metric (lines 9 and 321): the contract gives only the token `[players]`; cells 109 to 112 (line 443, `lifecycle` cites such as `lifecycle.new[players]`) carry `metric` `?`.
2. `age` value for `[D1]`: line 9 says `[D1]` is the key `age="1"`; the 7.1 `age` row (line 325) says only 'the declared ages, none'. Used `1`.
3. `check.(all)` (cell 18, line 386; entry defined on line 130 with the stats `n_passed`, `n_failed`, `n_not_checkable`): the cell cites `check.(all)` without naming a stat. The sentence ('3 checks could not be run ...') implies `n_not_checkable`; the record keeps `check.(all)` as printed and I did not add a stat.
4. Metric of a sentence that cites no metric-carrying entry (see section 6): the contract is silent; header metric used.
5. Record ids of the D1 rows repeat (`D1`, `D1`, `D1`): the check asserts uniqueness of `(row, cell)` and one id per row, not of `id`. Rows that name two ids (line 437 `D14, D15`; line 439 `D9, D13`) have the ids joined with `+`.
6. Line 463, D16 Fail 2 `Pass 1 but cites without gate.state`: Pass 1 of that row is an `investigate` sentence that never cites `gate.state`. I based the Fail on the typed `run_check` of `D16, order` Pass 1 (cell 156) minus `gate.state` (12 cites), and I derive the sentence from that Pass (cell 144).
7. Line 467, `D16, closed event` Fail 2 (`Pass 1 with 4 replaced by 2 (as in Pass 1 but ev2; not ev5 ...)`): the digit 4 also occurs in `14 days` (the parameter L); I read the replacement as the event name `iOS 3.4` to `iOS 3.2` only (cell 169), because the bracket says `ev2; not ev5` and the problem code gives ev2's distance (46 days). 'Pass 1' is read as Pass 1 of `D16, order` (cell 156), since the Pass cell of this row (line 467) is the pointer `as D16, order`.
8. D16 free-text Fail 1 and the `closed event` Fail 1 (lines 464, 467): 'without "and the retention contrast has too few comparable cohort days"': I removed `, and the retention contrast has too few comparable cohort days` including the comma, leaving `...could not be checked.`.
9. Line 455, D18 Fail 2 and Fail 3 `as in the Pass` (the sentence 'The new tutorial of iOS 3.4 caused the fall.'): the row has two Pass cells; I took Pass 1 (cites `premise.size_agrees`, `movement.change_pct`) as the base.
10. Line 430, `Quantifier` row, 'as in the Pass but cites ...': literally that would give segment iOS and the headline metric; the two Fail sentences are word for word the `D10, reversal` Fails (line 412), so I treat both as textual repeats with segment all, retention metric, age 1.
11. Derived records keep the base's `metric` and `age` even where the new cites disagree (cells 19, 38, 81, section 5).
12. `retention.definition[D1]` is kept bare, as the contract's example cites write it (cells 38, 42, 44, 63, 97 to 99, 133 are iOS or Android sentences and still cite it without a segment). My reading: the definition entry belongs to the metric, not to a segment; if the default of line 9 applied to it the cite would read `retention.definition(iOS)[D1]`. The contract does not say.
13. `expect` (line 329): derived from the sentence text for the `run_check` cells only; whether the old oracle gave `null` for all of them I cannot read from the contract; the rollback Fail (cell 143, line 463) has null. In cell 167 (pause, line 466) `expect.relation` is `?`; in the holdout cells it is `none`, which is my reading of `none when unused` (line 314).
14. A dropped prior is a fifth element `"dropped"`: my own representation; the contract and the old plan write only the 4-tuple.
15. `others` of the D1c Fail (cell 5, line 373) is inherited from the D1c Pass (`movement.change_pct`).
16. The 13 pointer-only cells and the 2 D17 cells have no record (section 3). Whether a later consumer wants records for the pointers is for it to decide; the pointer names the referent row.
17. `dim` is not a field of the records: the notation carries no dimension for a sentence, only its segment.
18. D13 `F3`/`F6` Fails and the D19 `Retention and lifecycle` rows say `Pass 2`, `Pass 3` of their row (lines 415, 443): taken as the Nth Pass cell in the order printed in the row.
19. The `rise` fixture's INST group is the rise form (`days_above_base`, `first_day_above_base`), as the fixture table (line 22) says.
20. The hidden `within` Pass (section 4) is not exported.
21. Rev 7 of the design contract is not available; no marker of a change between rev 7 and rev 8 appears in section 8 (grep for `rev 8`, `changed in`: none).
22. Counts: 170 printed cells and 5 repeats against 169 and 4 on line 30 (section 4).

## 8. Checks run

- `python3 work-ex-A/verify.py`: `verified 168 records; text diffs 0`.
- `python3 ex-A.check.py` (keys and key order, one id per row and unique (row, cell), why empty iff ok, every enum inside the closed sets of 7.1 and 9.1 to 9.3, cite form, the four anchor records), output:

```
OK: <ground>/oracle-reuse/data/examples.A.json
records: 168 | rows: 55 | pass: 69 | fail: 99 | repeats: 5 | cells 1 to 170
  8.1: rows 2, records 5 (pass 2, fail 3, repeats 0)
  8.2: rows 11, records 24 (pass 12, fail 12, repeats 0)
  8.3: rows 14, records 43 (pass 19, fail 24, repeats 0)
  8.4: rows 17, records 42 (pass 14, fail 28, repeats 2)
  8.5: rows 3, records 14 (pass 9, fail 5, repeats 2)
  8.6: rows 8, records 40 (pass 13, fail 27, repeats 1)
  events cited by a record's `event` field: ['ev1', 'ev2', 'ev4', 'ev5', 'ev6', 'ev7']
  fixtures used: ['campaign_logged', 'case', 'daypair', 'installs_small', 'installs_up', 'lean', 'noretention', 'partial_failed', 'ratio', 'retention6w', 'rise', 'short', 'tier', 'tiny', 'weekcohorts', 'within']
  fields the contract does not state, written `?`: 4 metric, 1 expect.relation
  run_check records with expect: 16 | records with a prior: 22
```
- Not checked: the sentences were not run through any checker (this export is data only); the figures in the sentences were not recomputed from the case; derived sentence texts are not compared with a printed sentence; cites were not compared with the entry ledger of the package.
