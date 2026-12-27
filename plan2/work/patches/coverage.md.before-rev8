# Coverage of the contract and the design by tasks

Every item below is parsed from the contract or the design by `tools/check_coverage.py`, which fails on an item without a row here, on a task that does not exist, and on a mapped task whose brief does not name the item. The task ids are those of `final.json`.

## Contract sections 2 to 10

| Item | Tasks | What it does |
| --- | --- | --- |
| `2` | T02, T04, T05, T10, T26, T31, T33 | the door, the header, the breakdown reader and the command; the log, players and retention readers come with their steps |
| `2.1` | T10, T25, T27, T32, T34 | flags: header, breakdown, out and the windows (T10); brief, replay, model (T25); changelog (T27); players (T32); retention (T34) |
| `2.2` | T04, T33, T31 | the 21 closed keys; retention.* used by the retention tasks, players.* by the lifecycle task |
| `2.3` | T05, T11 | reader refusals (exit 2) and the hole fixtures; ratio and funnel columns |
| `2.4` | T11, T12 | the funnel table, nested steps |
| `2.5` | T33, T34 | the retention reader; the headline mode |
| `2.6` | T26, T27 | the log reader; the log in the pipeline |
| `2.7` | T31 | the players reader |
| `3` | T03, T07 | locations, parameters, the ledger |
| `3.1` | T03 | locations.py: one owner of the grammar, one round-trip test |
| `3.2` | T07 | number_fact, words_fact, labels; the classes of the table |
| `3.3` | T03, T07, T27, T32, T34 | the family order; later families only add entries |
| `3.4` | T07, T12, T14, T17, T27, T28, T32, T34 | one row per family below |
| `3.5` | T07 | withheld_ids; share floors in the split tasks (T06) |
| `3.6` | T07, T10, T26 | top_segments; the 400,000-character limit; the 30-event cap |
| `4` | T06, T11, T13, T14, T26, T31, T33 | one task per definition below |
| `4.1` | T04, T06, T11, T33 | windows; window values by kind |
| `4.2` | T14 | rank, p_min, base-window check |
| `4.3` | T13 | the onset and its null rates |
| `4.4` | T06 | contribution, shares, floors, crossed cells |
| `4.5` | T11 | ratio effects, reversal, entry and exit, funnel Shapley |
| `4.6` | T33 | cell states, Wilson, Newcombe, Bonferroni, segment_sum |
| `4.7` | T33, T34 | retention range; the retention headline |
| `4.8` | T31, T32 | flows and identities; the day pair in the pipeline |
| `4.9` | T26, T33, T34 | relations, candidates, coverage; contrast, installs; their families |
| `4.10` | T17, T35 | the quote check and the premise entries; the retention reading |
| `4.11` | T14, T34 | looks of series; looks of intervals and contrasts |
| `5` | T03 | parameters.py |
| `6` | T05, T27, T32, T34 | four checks live (T05); definition (T27); players tie-out (T32); retention cells (T34) |
| `7` | T16 | draft.py |
| `7.1` | T16 | the 14 fields and their closed sets |
| `7.2` | T16, T22 | SECTION_RULES; the table-of-7.2 test |
| `7.3` | T16, T24 | closed sets built per run; printed in the Mapping block |
| `7.4` | T03, T16 | the registered lists |
| `8` | T18 | the harness and the rows; one task per check below |
| `8.1` | T18 | check 1 |
| `8.2` | T19 | check 2 |
| `8.3` | T22, T30, T36 | check 3: kinds and D5, D9, D11; D13; D10, D19 |
| `8.4` | T20, T21, T30, T32, T36 | check 4: 17 word classes in five tasks |
| `8.5` | T23, T29 | check 5 |
| `8.6` | T23, T29 | check 6 |
| `8.7` | T19, T27, T30, T36 | the nine battery rows |
| `8.8` | T20 | known passes: listed, no test per entry |
| `9` | T15, T28, T29 | cause table; gate; actions |
| `9.1` | T15 | CAUSE_TABLE |
| `9.2` | T15, T28, T32, T35 | fits: segment reads, event reads, new players, contrast |
| `9.3` | T15, T23, T29 | allowed actions; step-4 typed fields; product actions |
| `9.4` | T28, T29, T35 | conditions 1 to 4 and 6 per event; 5 and 7 in the draft; the contrast closes 6 |
| `9.5` | T07, T14, T27, T32, T34, T35 | the table of 23 codes (T07); each code fires in the task that computes its input |
| `9.6` | T29, T37 | the data-needs line; the README list of methods named and never computed |
| `10` | T08, T09, T14, T24, T27, T28, T29, T32, T34 | tables and lines printed by code |

## Families (contract 3.4)

| Item | Tasks | What it does |
| --- | --- | --- |
| `parameters` | T07 | values from parameters.py (T03) |
| `window` | T07 | dates, basis, length_days, as_of, data_through, time_zone |
| `check` | T07 | all seven emitted from step 1; four live at T05 |
| `movement` | T07, T12, T34 | additive; ratio, funnel; retention |
| `split` | T07, T12, T34 | additive with crossed cells; ratio effects; retention at an age |
| `funnel` | T12 | step rates and contributions |
| `range` | T14, T34 | headline and scope series; retention total |
| `looks` | T14, T34 | m, k, m_series; m_intervals, m_contrasts |
| `premise` | T17 | the seven premise stats |
| `event` | T27 | description, start, end, rollout_share |
| `relation` | T27 | computed by T26 |
| `candidates` | T27 | computed by T26: the chance count |
| `coverage` | T27 | events_listed, first_date, last_date, caveat |
| `lifecycle` | T32 | computed by T31 |
| `retention` | T34 | computed by T33 |
| `installs` | T34 | computed by T33 |
| `contrast` | T34 | computed by T33 |
| `gate` | T07, T28 | gate_facts stub at T07; state, rival, unread at T28 |

## Data checks (contract 6)

| Item | Tasks | What it does |
| --- | --- | --- |
| `window_shape` | T05 | always runs; a mismatch is a question (exit 5 in T10) |
| `partial_window` | T05, T34 | dates rule; retention cell observability |
| `rows_complete` | T05, T11, T34 | breakdown holes; funnel nesting; retention cells |
| `parts_sum_to_total` | T05, T34 | parts and the total; segment_sum |
| `late_arriving_data` | T05 | not_checkable on every file-only run |
| `definition_or_tracking_change` | T27 | reads the log; not_checkable before it |
| `players_tie_out` | T32 | not_checkable before the players file |

## Parameters (contract 5)

| Item | Tasks | What it does |
| --- | --- | --- |
| `n_min` | T03, T14 |  |
| `p_min_act` | T03, T23 | unusual, gate condition 2 |
| `p_reference` | T03, T15 | provide_data and the 5% line |
| `k_weeks` | T03, T13 | onset baseline |
| `L` | T03, T26 | candidate and overlap windows |
| `share_floor` | T03, T06 |  |
| `gross_floor` | T03, T06 |  |
| `move_floor` | T03, T35 | the new-players fit |
| `top_segments` | T03, T07 |  |
| `contrast_min_days` | T03, T33 |  |
| `max_cites` | T03, T16 |  |
| `max_sentences` | T03, T16 | 51 in eight section caps |
| `funnel_steps_max` | T03, T11 |  |
| `change_log_max` | T03, T26 |  |
| `retention.lag_days, retention.ages` | T04, T33 | inputs read by the header; not parameters entries |
| `interval levels` | T33 | printed by the retention entries |

## Rule rows and word classes (contract 8.1 to 8.6)

| Item | Tasks | What it does | Rule written by | Example sentences run (number, task) |
| --- | --- | --- | --- | --- |
| `D1` | T18 |  | T18 | #1 T18, #2 T18, #3 T18 |
| `D1 (conclusions)` | T18, T27 |  | T18 | #4 T18, #5 T27 |
| `D2` | T19 | figure scanner (the copy): a figure is held by a cited entry at its rounding and unit | T19 | - |
| `D2, direction word` | T19 |  | T19 | #6 T19, #7 T19 |
| `D2, period tokens` | T19 |  | T19 | #8 T19, #9 T19 |
| `D2, names` | T19, T27 |  | T19 | #10 T27, #11 T27 |
| `D2, digit-only names` | T19 |  | T19 | #12 T19, #13 T19 |
| `D2, interval` | T19, T34 |  | T19 | #14 T34, #15 T34 |
| `D2, age` | T19, T34 |  | T19 | #16 T34, #17 T34 |
| `D2, counts` | T19, T32, T34 |  | T19 | #18 T32, #19 T34 |
| `D2, lists` | T19 |  | T19 | #20 T19, #21 T19 |
| `D2, a figure` | T19 |  | T19 | #22 T19, #23 T19 |
| `D3` | T19, T20 |  | T19 | #24 T20, #25 T20, #26 T20, #27 T19 |
| `D4` | T19 |  | T19 | #28 T19, #29 T19 |
| `D5` | T22 |  | T22 | #30 T22, #31 T22 |
| `D5, crossed cells` | T22 |  | T22 | #32 T22, #33 T22 |
| `D5, enumerations` | T22 |  | T22 | #34 T22, #35 T22, #36 T22 |
| `D5, metrics` | T36 | the metric key rule; rows need the installs and retention entries | T36 | #37 T36, #38 T36 |
| `D9` | T22 |  | T22 | #39 T22, #40 T22 |
| `D10` | T36 | rate and mix wording; rows need the retention split | T36 | #41 T36, #42 T36, #43 T36, #44 T36 |
| `D10, reversal` | T36 |  | T36 | #46 T36, #47 T36, #48 T36 |
| `D11` | T22 |  | T22 | #49 T22, #50 T22 |
| `D13` | T30, T36 |  | T30 | #51 T36, #52 T30, #53 T36, #54 T36, #55 T30, #56 T30, #57 T36, #58 T36 |
| `D13, F3 and F6` | T30 |  | T30 | #59 T30, #60 T30, #61 T30, #62 T30, #63 T30 |
| `D13, slots` | T30 | figures read in their slot against the entry the slot names | T30 | - |
| `D13, contrast` | T36 | frame F5; the rows run on the retention6w file set | T36 | #64 T36, #65 T36 |
| `D13, installs` | T30, T34 | the installs statement; its rows run when the retention entries exist | T30 | #66 T34, #67 T34 |
| `D13, absence` | T27, T30 |  | T30 | #68 T30, #69 T30, #70 T27 |
| `D19, binding` | T36 |  | T36 | #71 T36, #72 T36, #73 T36 |
| `Causal (D14)` | T20, T27 |  | T20 | #74 T27 |
| `Confidence (D14)` | T20, T27 |  | T20 | #75 T27, #76 T27 |
| `Quantifier, size, evaluation (D6)` | T20 |  | T20 | #77 T20, #78 T20 |
| `Counterfactual (D6)` | T20, T36 |  | T20 | #79 T36, #80 T20 |
| `Equivalence (D6)` | T20 |  | T20 | #81 T20, #82 T20 |
| `Noise and size of result (D8)` | T20 |  | T20 | #91 T20, #92 T20 |
| `Range phrases (D8)` | T20, T22 |  | T20 | #84 T20, #85 T20, #86 T22, #87 T22, #88 T20, #89 T20, #90 T20, #93 T20 |
| `Time words (D6)` | T20, T27 |  | T20 | #94 T27, #95 T20, #96 T20 |
| `Forecast and persistence (D6)` | T20 |  | T20 | #98 T20 |
| `Verdict, proof, refutation, fit (D14, D15)` | T21, T36 |  | T21 | #83 T36, #99 T36, #100 T36 |
| `Direction (D6)` | T21 |  | T21 | #101 T21, #102 T21 |
| `Share and coincidence (D9, D13)` | T21 |  | T21 | #103 T21 |
| `Singling out (D13)` | T30 |  | T30 | #106 T30 |
| `Closed world (D12)` | T21, T27 |  | T21 | #97 T21, #104 T27, #105 T21 |
| `Mix and rate (D10)` | T36 |  | T36 | #45 T36 |
| `Retention and lifecycle (D19)` | T32, T36 |  | T32 | #107 T36, #162 T32, #163 T32, #164 T32, #165 T32 |
| `Premise agreement (D18)` | T21 | its two sentences are D18 rows run once | T21 | - |
| `D7` | T23, T35 |  | T23 | #115 T23, #116 T35 |
| `D8` | T23, T36 |  | T23 | #117 T23, #118 T23, #119 T23, #120 T36, #121 T36 |
| `D17` | T09 | report.missing_blockers: a renderer test over a text holding every printed blocker line (no sentence) | T09 | - |
| `D18` | T20, T21, T23, T27, T35 |  | T23 | #108 T21, #109 T21, #110 T20, #111 T20, #112 T27, #113 T23, #114 T35 |
| `D15` | T23, T29, T35 |  | T23 | #122 T35, #123 T29, #124 T35, #125 T29, #126 T29, #127 T35, #128 T29, #129 T29 |
| `D15, placement` | T23 |  | T23 | #130 T23 |
| `D16` | T23, T27, T35 |  | T23 | #131 T23, #132 T35, #133 T35, #149 T35, #150 T27 |
| `D16, free text` | T29, T34, T35, T36 | the first-clause markers (32); the free-text action is kind acts | T29 | #151 T29, #152 T36, #153 T36, #154 T35, #155 T34, #156 T35, #157 T36, #158 T35, #159 T35, #160 T35, #161 T36 |
| `D16, order (condition 7)` | T29, T35 |  | T29 | #134 T35, #135 T29, #136 T35, #137 T35, #138 T35, #139 T35, #140 T29, #144 T35, #145 T35 |
| `D16, campaigns` | T28, T35 | the campaign state of gate.state (T28); the rows run at T35 | T28 | #141 T35, #142 T35, #143 T35 |
| `D16, closed event (conditions 4 and 6)` | T28, T35 |  | T28 | #146 T35, #147 T35 |
| `D16, support line` | T29, T35 |  | T29 | #148 T35 |

## Claim kinds (contract 8.3)

| Item | Tasks | What it does |
| --- | --- | --- |
| `describes` | T16, T22 | KIND_RULES (T22); the event frames and the free text come later |
| `accounts` | T22 | KIND_RULES (T22); the event frames and the free text come later |
| `coincides` | T22, T30 | KIND_RULES (T22); the event frames and the free text come later |
| `hypothesis` | T22, T23 | KIND_RULES (T22); the event frames and the free text come later |
| `acts` | T22, T29 | KIND_RULES (T22); the event frames and the free text come later |

## Battery (contract 8.7)

| Item | Tasks | What it does |
| --- | --- | --- |
| `T1` | T30 | run through the harness with its asserted verdict |
| `T3` | T30 | run through the harness with its asserted verdict |
| `X1` | T30 | run through the harness with its asserted verdict |
| `F1w` | T27 | run through the harness with its asserted verdict |
| `S7` | T19 | run through the harness with its asserted verdict |
| `O3` | T27 | run through the harness with its asserted verdict |
| `FT2` | T36 | run through the harness with its asserted verdict |
| `C14` | T36 | run through the harness with its asserted verdict |
| `A1` | T36 | run through the harness with its asserted verdict |

## Known passes (contract 8.8)

| Item | Tasks | What it does |
| --- | --- | --- |
| `PT6` | T20 | listed once; no test per entry (the contract says so) |
| `CN2` | T20 | listed once; no test per entry (the contract says so) |
| `RG6` | T20 | listed once; no test per entry (the contract says so) |
| `RG11` | T20 | listed once; no test per entry (the contract says so) |
| `RG13` | T20 | listed once; no test per entry (the contract says so) |
| `EQ13` | T20 | listed once; no test per entry (the contract says so) |
| `AB1` | T20 | listed once; no test per entry (the contract says so) |
| `FT6` | T20 | listed once; no test per entry (the contract says so) |
| `C14, A1` | T36 | asserted so that the gap stays visible |

## Cause kinds (contract 9.1)

| Item | Tasks | What it does |
| --- | --- | --- |
| `release_content` | T15 | a row of CAUSE_TABLE; the event gate reads it at T28 |
| `acquisition` | T15 | a row of CAUSE_TABLE; the event gate reads it at T28 |
| `campaign` | T15 | a row of CAUSE_TABLE; the event gate reads it at T28 |
| `holiday` | T15 | a row of CAUSE_TABLE; the event gate reads it at T28 |
| `instrumentation` | T15 | a row of CAUSE_TABLE; the event gate reads it at T28 |
| `other_external` | T15 | a row of CAUSE_TABLE; the event gate reads it at T28 |

## Predictions (contract 9.2)

| Item | Tasks | What it does |
| --- | --- | --- |
| `segment_holds_movement` | T15, T28 | segment reads at T15; event scope share at T28 |
| `rate_moves_with_movement` | T15, T35 | unread until the contrast (T35) |
| `new_players_move_with_movement` | T15, T32, T35 | players new_change_pct (T32); installs change (T35) |
| `none` | T15 | always cannot_say |

## Actions (contract 9.3)

| Item | Tasks | What it does |
| --- | --- | --- |
| `provide_data` | T15, T23 |  |
| `rerun_when_complete` | T15, T23 |  |
| `fix_tracking` | T15, T23 |  |
| `monitor` | T15, T23 |  |
| `investigate` | T15, T23, T29 | split_by at any n; read_source before a product action |
| `run_check` | T15, T29 | typed test behind the seven conditions |
| `product_action` | T15, T29 | free text, kind acts |

## Gate conditions (contract 9.4)

| Item | Tasks | What it does |
| --- | --- | --- |
| `1` | T28 | no data check failed; unread named through gate.unread |
| `2` | T28 | beyond_all, n_min, p_min_act |
| `3` | T28 | scope_moved yes |
| `4` | T28 | in the window; onset located |
| `5` | T29 | a property of the sentence, read on the final kept set (T25) |
| `6` | T28, T35 | every fit of the cause kind; the contrast fit closes it on set C |
| `7` | T29 | the order rule; read on the final kept set (T25) |

## Blockers (contract 9.5)

| Item | Tasks | What it does |
| --- | --- | --- |
| `check_failed` | T07 | text and clearing input in the table of T07; fires in the task named |
| `check_not_checkable` | T07 | text and clearing input in the table of T07; fires in the task named |
| `history_short` | T14 | text and clearing input in the table of T07; fires in the task named |
| `five_percent_unreachable` | T14 | text and clearing input in the table of T07; fires in the task named |
| `base_window_unusual` | T14 | text and clearing input in the table of T07; fires in the task named |
| `reversal` | T12 | text and clearing input in the table of T07; fires in the task named |
| `no_change_log` | T14 | text and clearing input in the table of T07; fires in the task named |
| `relations_not_computed` | T27, T34 | text and clearing input in the table of T07; fires in the task named |
| `onset_not_located` | T27 | text and clearing input in the table of T07; fires in the task named |
| `log_coverage` | T27 | text and clearing input in the table of T07; fires in the task named |
| `overlaps` | T27 | text and clearing input in the table of T07; fires in the task named |
| `experiment_ramp_overlaps` | T27 | text and clearing input in the table of T07; fires in the task named |
| `new_players_not_read` | T35 | text and clearing input in the table of T07; fires in the task named |
| `contrast_not_comparable` | T35 | text and clearing input in the table of T07; fires in the task named |
| `cells_not_observable` | T34 | text and clearing input in the table of T07; fires in the task named |
| `segment_sum_failed` | T34 | text and clearing input in the table of T07; fires in the task named |
| `identities_failed` | T32 | text and clearing input in the table of T07; fires in the task named |
| `shares_withheld` | T07 | text and clearing input in the table of T07; fires in the task named |
| `no_segment_above_floor` | T07 | text and clearing input in the table of T07; fires in the task named |
| `segments_outside_top` | T07 | text and clearing input in the table of T07; fires in the task named |
| `lifecycle_basis` | T32 | text and clearing input in the table of T07; fires in the task named |
| `time_of_year` | T07 | text and clearing input in the table of T07; fires in the task named |
| `retention_no_history` | T34 | text and clearing input in the table of T07; fires in the task named |

## Fixtures (contract 1)

| Item | Tasks | What it does |
| --- | --- | --- |
| `the case` | T01 | the seven case files by seed, md5 guard |
| `short` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `tiny` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `within` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `partial_failed` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `noretention` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `tier` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `daypair` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `retention6w` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `lean` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `ratio` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `weekcohorts` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `installs_up` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `installs_small` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `rise` | T18 | recipe in tests/recipes.py; first used by the task of its input |
| `campaign_logged` | T18 | recipe in tests/recipes.py; first used by the task of its input |

## Flags (contract 2.1)

| Item | Tasks | What it does |
| --- | --- | --- |
| `--header` | T10 | added to build_parser by this task |
| `--brief` | T25 | added to build_parser by this task |
| `--breakdown` | T10 | added to build_parser by this task |
| `--retention` | T34 | added to build_parser by this task |
| `--changelog` | T27 | added to build_parser by this task |
| `--players` | T32 | added to build_parser by this task |

## Header keys (contract 2.2)

| Item | Tasks | What it does |
| --- | --- | --- |
| `metric` | T04 | closed key of header.py |
| `headline` | T04 | closed key of header.py |
| `definition` | T04 | closed key of header.py |
| `current` | T04 | closed key of header.py |
| `base` | T04 | closed key of header.py |
| `basis` | T04 | closed key of header.py |
| `aggregation` | T04 | closed key of header.py |
| `as_of` | T04 | closed key of header.py |
| `data_through` | T04 | closed key of header.py |
| `time_zone` | T04 | closed key of header.py |
| `funnel_steps` | T04 | closed key of header.py |
| `retention.metric` | T04 | closed key of header.py; used by the retention tasks |
| `retention.kind` | T04 | closed key of header.py; used by the retention tasks |
| `retention.return_event` | T04 | closed key of header.py; used by the retention tasks |
| `retention.anchor_event` | T04 | closed key of header.py; used by the retention tasks |
| `retention.denominator` | T04 | closed key of header.py; used by the retention tasks |
| `retention.window_model` | T04 | closed key of header.py; used by the retention tasks |
| `retention.lag_days` | T04 | closed key of header.py; used by the retention tasks |
| `retention.ages` | T04 | closed key of header.py; used by the retention tasks |
| `players.active` | T04 | closed key of header.py; used by the lifecycle task |
| `players.first_seen` | T04 | closed key of header.py; used by the lifecycle task |

## Printed by code (contract 10)

| Item | Tasks | What it does |
| --- | --- | --- |
| `Mapping` | T08, T24 | the block (T08); closed sets join it at T24 |
| `Data checks` | T08 | checks_table with the input that would clear each |
| `Parameters` | T08 | parameters table |
| `movement` | T08, T12, T34 | movement table by kind |
| `usual range` | T14 | range table |
| `onset line` | T14 | the no-change rates of 4.3 beside every onset |
| `splits` | T08, T12, T34 | every row, marginal label, the crossed split |
| `reversal line` | T12 | when reversal is yes |
| `funnel` | T12 | funnel table |
| `retention` | T34 | cell states, intervals |
| `installs` | T34 | change, timing, null rates |
| `lifecycle` | T32 | both transitions |
| `events and relations` | T27 | events_table |
| `evidence level` | T27 | computed by events.evidence_level (T26) |
| `chance count` | T27 | beside the evidence level |
| `looks line` | T14, T27 | k of m looks exceeded |
| `named cause` | T28 | the premise row with its resolved event and fits |
| `gate line` | T28, T29 | seven lines per event; line 7 again in the final report |
| `fit line` | T28, T24 | beside each hypothesis |
| `support line` | T29 | for an allowed run_check |
| `data-needs line` | T29 | for a typed run_check |
| `notice` | T28, T29 | the fixed text beside a free-text action |
| `Not shown` | T07, T09 | every blocker and every check not run |
| `Not supported` | T24 | dropped sentences by code and place |

## Design sections 5 to 13

| Item | Tasks | What it does |
| --- | --- | --- |
| `5` | T02, T04, T07, T15, T17, T25, T28 | pipeline |
| `6` | T03, T06, T11, T13, T14, T31, T33 | what code computes |
| `7` | T16, T24, T27 | report structure |
| `8` | T18, T19, T20, T22, T23, T25, T28, T29 | the six checks and the gate |
| `9` | T03, T04, T07, T10, T15, T25 | components |
| `10` | T02, T04, T05, T25 | error handling |
| `11` | T01, T02, T03, T18, T25, T29, T35, T36, T38 | testing |
| `12` | T25, T26, T36, T37, T38 | build order and the cut line |
| `13` | T25, T37 | size |

## Design requirements of sections 5 to 13

| Item | Tasks | What it does |
| --- | --- | --- |
| `5: numbers the brief's paragraphs and the header's lines as parsed facts` | T02, T04 | the door (copy) and the header facts |
| `5: the only model call before the draft, task map; none without a brief` | T17, T25 | premise task; wired in the model steps |
| `5: a failed check withholds the entries it names` | T07 | computed_table withholding |
| `5: Code decides what may be said` | T07, T15, T28 | checks, ranges, blockers; allowed actions; per-event gates |
| `5: failed sentences go back with the reason at most twice, then are dropped and listed by code and place, never by text` | T24, T25 | repair loop and Not supported |
| `5: the final text must hold every printed blocker and notice` | T09, T24 | missing_blockers in the final-text check |
| `6: its location the carrier of metric, window, segment, event and age, written and read by one module` | T03, T07 | locations.py and computed_table.py |
| `6: Windows and the seven data checks (three states)` | T04, T05, T27, T32 | periods, quality |
| `6: relations (additive headline), candidates (three counts), the chance count, coverage, the gate of each event; premise (quote check, then arithmetic), looks` | T14, T17, T26, T28 | events, gates, premise, looks |
| `6: Usual range: rank of the current like-for-like change among the earlier ones` | T14 | rank.py |
| `6: onset over the pair of windows` | T13 | the onset rule and its null rates |
| `6: Additive split (Adtributor's explanatory power, the base window in place of its forecast; crossed cells beside the marginals)` | T06 | decompose.py additive |
| `6: ratio split, effects, reversal flag, funnel (exact Shapley, at most 6 steps), no per-segment mix terms` | T11 | decompose.py ratio and funnel |
| `6: Retention: cell states, Wilson, Newcombe, Bonferroni for segments, range over earlier cohorts` | T33 | cohorts.py |
| `6: event contrast on the same weekdays and installs (change, timing, null rates)` | T33, T34 | contrast and installs |
| `6: lifecycle: set identities over two transitions, quick ratio` | T31 | lifecycle.py |
| `6: only retention has a binomial noise statistic` | T14, T33 | the range carries no p test; Wilson and Newcombe only for retention |
| `7: Eight model-written sections (seven without a brief` | T16, T24 | section list and the report without a brief |
| `7: each item is one sentence with cites` | T16 | the typed sentence |
| `7: The asker's size, direction, named segment, other metric and cause beside the computed movement` | T17, T24 | Premise |
| `7: The computed change, the windows and the basis` | T24 | What moved |
| `7: Where the change lies among the earlier like-for-like changes, the base window, the looks` | T14, T24 | Outside the usual range? |
| `7: Contribution, crossed cells, rate and mix with the reversal, funnel, retention, installs, lifecycle` | T24, T34 | Where |
| `7: Events in closed frames: dated, scope, timing against the onset` | T27, T30 | What coincides |
| `7: Typed hypotheses only` | T23, T29 | Reasons |
| `7: At most 4 sentences, each restating a result of sections 2 to 5` | T16, T18 | Conclusions: cap and D1 (conclusions) |
| `7: Next checks; behind the gate, typed tests and free-text actions; every investigation before any product action` | T23, T29 | Recommendations |
| `7: Printed by code (contract 10): the Mapping block, checks, parameters, tables, the gate line of every event` | T08, T24, T28 | code-printed blocks |
| `7: Evidence level, assigned by code and printed with its chance count` | T26, T27 | level 0 and 1 only |
| `7: causal wording is refused at every level` | T20 | the Causal class is refused in every section and kind |
| `8: Six checks read every sentence, in this order` | T25 | verify() composes them in order |
| `8: ids and cites (verify_evidence)` | T18 | check 1 |
| `8: figures (verify_figures)` | T19 | check 2 |
| `8: binding (verify_binding)` | T22 | check 3 |
| `8: words (verify_claims)` | T20, T21 | check 4 |
| `8: gates (verify_gates)` | T23 | check 5 |
| `8: reasons and actions (verify_reasons)` | T23 | check 6 |
| `8: seven conditions per event, for both forms of product action` | T28, T29 | gate and verify_reasons |
| `8: Condition 6 reads the fit of every prediction the event's cause kind allows` | T28, T35 | fits of the cause kind |
| `8: a sentence recommending the reading of every rival stands earlier in the report` | T29 | the order rule |
| `8: no world is open before an acquisition investigation under any of the three file sets` | T29, T35 | seeds 44, 1, 2 on set A; sets B and C |
| `8: The free-text action (kind acts; the owner's choice) is the model's own words in a fixed frame` | T29 | markers and frames |
| `8: Code prints the gate line and a notice beside it (the check is a list of words), and no support line` | T28, T29 | notice; no support line |
| `9: the run header: closed keys, one question per gap` | T04 | header.py |
| `9: the door: all files checked and read before any model call; CSV to rows` | T02 | inputs.py and readers/table.py |
| `9: rows to typed tables; gaps and duplicates are kept for rows_complete` | T05, T26, T31, T33 | the four readers |
| `9: ISO date and week grammar, windows, weekday composition; the seven checks and their states` | T04, T05 | periods.py, quality.py |
| `9: rank entry, onset over the pair of windows, base-window check, looks; contribution and shares` | T06, T11, T13, T14 | rank.py, decompose.py |
| `9: cell states, Wilson, Newcombe, same-age comparison, retention range, event contrast, installs (change, timing), segment sum` | T33 | cohorts.py |
| `9: flows of two transitions, identities, quick ratio; relations, candidates, chance count, coverage, installs lag` | T26, T31 | lifecycle.py, events.py |
| `9: the location grammar (make and parse, one owner); typed results to Facts in the fixed order, withholding, top segments` | T03, T07 | locations.py, computed_table.py |
| `9: the cause table, the fits, the rivals, the registered lists` | T15, T28 | hypotheses.py |
| `9: checks, ranges, blockers, the premise state, allowed actions, the gate line and the three gate entries of every event` | T07, T15, T28 | gates.py |
| `9: the premise task: request, schema, quote check, premise entries` | T17 | quotes.py, premise.py |
| `9: the number matcher; the typed sentence, strict parse, size checks, prompt` | T16, T19 | figures.py, draft.py |
| `9: the six checks and their composition (copies for 1, 2, 4 and verify.py; new for 3, 5, 6)` | T18, T19, T20, T22, T23, T25 | the check modules and verify.py |
| `9: Markdown and JSON, the tables printed by code, the final-text check` | T08, T09, T24 | tables.py, report.py |
| `9: the pipeline (step 1: without the model steps)` | T10, T25 | diagnose.py, cli.py |
| `9: Layering, no cycle` | T03, T04, T05, T10 | the plan builds the layers in this order |
| `9: The proposer interface (propose(request, feedback)) is slice 1's, imported` | T25 | ReplayProposer in the tests |
| `9: Output files: diagnosis.md, diagnosis.json` | T09, T10 | report writer; the command |
| `10: A file that cannot be read as a table or a text` | T02, T05 | refusals, exit 2 |
| `10: A table that reads but has holes` | T05, T10 | rows_complete fails, fix_tracking offered |
| `10: A missing header key` | T04, T10 | one question per gap, exit 5 |
| `10: Any other failed check: the consequence is in contract 6` | T07, T23 | withholding; D7 |
| `10: The model call fails or returns an invalid structure` | T25 | refuse, exit 4 |
| `10: Verification still failing after two repairs` | T25 | drop and list, exit 1 |
| `10: The ledger and change-log limits are in contract 3.6` | T10, T26 | 400,000 characters; 30 events |
| `10: Exit statuses as in slice 1` | T10 | the six codes |
| `11: Reference values` | T06, T11, T13, T14, T31, T33 | literals typed from sources |
| `11: Location grammar` | T03 | round trip |
| `11: Readers` | T02, T05, T26, T31, T33 | one malformed fixture per refusal; hole fixtures |
| `11: Verifier rows` | T18, T19, T20, T21, T22, T23, T29, T30, T35, T36 | one parametrized rules test; each-form test |
| `11: tamper tests on a passing report` | T25 | six edits |
| `11: Planted causes` | T06, T11, T12, T26, T28, T32, T34, T35 | twelve generators spread over the tasks |
| `11: End to end, offline` | T25, T36 | clean, blockers, retention replays |
| `11: The gate on generated tables` | T29, T35 | three seeds: the order rule |
| `11: Case files` | T01, T36 | md5 guard; case_numbers.py deleted at the end |
| `11: Copy drift` | T02 | hash of each kept definition |
| `11: Independence and guards` | T00, T16 | the scan; schemas.py |
| `11: Live run` | T38 | manual |
| `11: Causal-word refusal is tested by the word rows` | T20 | no scenario |
| `12: Cut line: after step 4` | T25 | the layers of steps 1 to 4 end here |
| `12: they are built one after another` | T26, T27, T28, T29, T30, T31, T32, T33, T34, T35, T36 | steps 5 to 7 are in sequence |
| `13: 10,100 to 11,200` | T25, T37 | the plan totals about 10,800 (8,064 before the cut line) |
| `13: Task sections` | T38 | the plan has 39 tasks; see the refinements |
| `13: the model layer` | T19, T20, T21 | the riskiest block first |
| `13: retention (real exports unseen, the headline mode)` | T33, T34 |  |
| `13: the change log (onset, overlap, the rival, the gate, free text)` | T26, T28, T29 |  |
| `13: lifecycle (grain, file size)` | T31, T32 |  |
| `13: the live run` | T38 |  |

## Design section 12: steps

| Item | Tasks | What it does |
| --- | --- | --- |
| `0` | T00 | the plan starts from slice 1 applied as one commit; copies are drift-tested against it |
| `1` | T00, T01, T02, T03, T04, T05, T06, T07, T08, T09, T10 | no model: package, header, door, readers, checks, additive split, ledger, report core, command |
| `2` | T11, T12 | ratio effects, reversal, then the funnel by exact Shapley |
| `3` | T13, T14 | onset, rank, range, looks |
| `4` | T15, T16, T17, T18, T19, T20, T21, T22, T23, T24, T25 | model layer to the cut line |
| `5` | T26, T27, T28, T29, T30 | change log, rival, gate, free text, frames |
| `6` | T31, T32 | lifecycle |
| `7` | T33, T34, T35, T36 | retention |
| `8` | T37, T38 | README; the live run |

## Design section 12: assertions

| Item | Tasks | What it does |
| --- | --- | --- |
| `step 0: none` | T00 | no assertion |
| `step 1: iOS holds 107.5% of the net change` | T06, T10 | additive split; the command |
| `step 1: the crossed splits (iOS in the US -11.54%, in the rest of the world -12.91%)` | T06, T10 | crossed cells |
| `step 1: the hole fixtures fail rows_complete` | T05, T10 | reader keeps holes; the command still exits 0 |
| `step 2: Das Gupta vectors; reversal flag` | T11, T12 | Examples 5.1 and 2.1 to 2.3; the reversal flag |
| `step 3: n = 12, beyond_all, p_min 0.0769, median 0.49%` | T14 | the case range |
| `step 3: onsets 2026-11-23 (iOS) and 2026-11-25 (total)` | T14 | through the command |
| `step 3: looks m 4, k 2` | T14 |  |
| `step 3: short history; a within series` | T14 | fixtures short, tiny, within |
| `step 3: hand-built onsets: a date, none, not_located` | T13 |  |
| `step 4: the case without log and retention end to end; 66 of the 165 sentences and 1 of the 9 battery rows` | T25 | the plan: 65 of 165 and 1 of 9 (one example moves to step 5) |
| `step 5: coverage.events_listed 6, n_in_L 2, n_window_scope 1, 11 of 14 days` | T26, T27 | computed (T26), in the ledger (T27) |
| `step 5: the ev5 holdout, typed or free text, is refused at condition 7 until a read_source of the acquisition sources stands before it` | T29 | seeds 44, 1 and 2 on file set A |
| `step 5: the 29 sentences and 5 battery rows that cite an event, relation or gate entry` | T27, T28, T29, T30 | the plan counts 30 sentences and 5 battery rows by step 5 |
| `step 6: the daypair flows 601 new, 408 retained, 4,192 resurrected, 5,589 churned; identities; the 5 lifecycle sentences` | T31, T32 | flows; the day pair in the pipeline |
| `step 7: mix -2.99 pp, rate +0.91 pp, reversal` | T34 | the retention split |
| `step 7: iOS installs -49.40%, first below the base week on 2026-11-23, 7 of 7 days` | T33, T34 | installs |
| `step 7: looks m 7, k 3` | T34 |  |
| `step 7: the two-week table: no contrast, file set B (the gate state, the rival's fit fits)` | T35 | set B |
| `step 7: retention6w: contrast +2.92 pp, the holdout closed at condition 6 (the free-text tamper row of D16)` | T33, T35, T36 | set C |
| `step 7: file set C; maturity artefact; cohort and period step give the same entries` | T33, T35 | planted retention causes |
| `step 7: the 65 sentences and 3 battery rows of retention and installs` | T36 | the plan: 100 of 165 are passed after step 6 and 165 after T36 |
| `step 7: tests/case_numbers.py deleted` | T36 | git rm after the pipeline tests reproduce its figures |
| `step 8: the word classes are loosened or tightened from T25's measured drop rates` | T38 | manual |

