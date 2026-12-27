# reconcile: examples.A.json against examples.B.json, and the cite resolution

Contract = `docs/design/2026-12-02-analyst-iv-diagnose-contract.md`, revision 8, cited as "contract line N". Files: `oracle-reuse/data/examples.json` (the result), `unresolved_cites.json`, `oracle-reuse/data/examples.check.py`, `examples.check.out`. Scripts and scratch: `work-reconcile/`.

## 1. What was compared

A has 168 records, B has 179. B keeps 11 extra records for the cells that only point at another row (listed in section 5); without them both hold 168 records keyed by (contract line, Pass or Fail, n-th of that kind on the line), and the two key sets are identical (run: `align.py`, 168 and 168, no key on one side only).

On those 168 records A and B agree on these fields in every record: `text`, `ok`, `why`, `section`, `kind`, `windows`, `event`, `age`, `cause_kind`, `predicts`, `check`, `action`, `fixture`, `others`, `prior`, `row`, `battery`. They differ on `id`, `cell`, `repeat_of`, `notation_cites`, `segment`, `metric`, `expect`, `cites`. Number of records that differ per field (run: Counter over the 168):

| field | records |
| --- | --- |
| `id` | 112 |
| `cell` | 163 |
| `repeat_of` | 5 |
| `notation_cites` | 66 |
| `segment` | 12 |
| `metric` | 4 |
| `expect` | 1 |
| `cites` | 5 |

Independent check of the agreed fields: I split the tables of section 8 myself (58 rows, 183 Pass or Fail items), parsed the 126 printed sentences and their brackets (`work-reconcile/extract.py`, `parse_items.py`, `myparse.py`) and compared them with A and B. All 126 printed sentences are present in both; for the 82 items whose bracket is a full bracket, section, kind, window, event, cause/predicts/check, action, fixture and declared segment equal A and B (0 differ). `why` equals the text after the dash of the contract cell in all 168 (0 differ). The 42 derived records (the cells "as in the Pass but ..." and the like) are the same text in A and B; I read the derived texts against the rule of each cell (section 2.8 of this file lists the ones that need a reading).

## 2. Every difference, with the answer from the contract

### 2.1 `id` (112 records, 41 contract rows)

A writes the rule id (`D2`, `D13`, `D14+D15`, ...), which repeats across rows. B writes one code per contract row. The first column of every table of section 8 is headed "Id" (contract lines 370, 377, 404, 450, 459: `| Id | Rule | Pass | Fail |`) and holds the row label, for example `D2, direction word` (line 380). The anchor file has one id per row (`D1`, `D1c`). The answer: `id` is the row's code of B, which is the row label of the Id column cut to a code; the rule id stays the prefix of the code and of `why` (the Fail text after the dash starts with the rule id, for example `D2 figure`). Where one label holds two rules, B's code takes the row label (see the table).

| contract row label (A `row`) | A id | B id | records |
| --- | --- | --- | --- |
| 8.2 D2, direction word | D2 | D2-direction | 2 (cells 8 to 9) |
| 8.2 D2, period tokens | D2 | D2-period | 2 (cells 10 to 11) |
| 8.2 D2, names | D2 | D2-names | 2 (cells 12 to 13) |
| 8.2 D2, digit-only names | D2 | D2-digit | 2 (cells 14 to 15) |
| 8.2 D2, interval | D2 | D2-interval | 2 (cells 16 to 17) |
| 8.2 D2, age | D2 | D2-age | 2 (cells 18 to 19) |
| 8.2 D2, counts | D2 | D2-counts | 2 (cells 20 to 21) |
| 8.2 D2, lists | D2 | D2-lists | 2 (cells 22 to 23) |
| 8.2 D2, a figure | D2 | D2-figure | 2 (cells 24 to 25) |
| 8.3 D5, crossed cells | D5 | D5-crossed | 2 (cells 34 to 35) |
| 8.3 D5, enumerations | D5 | D5-enum | 3 (cells 36 to 38) |
| 8.3 D5, metrics | D5 | D5-metrics | 2 (cells 39 to 40) |
| 8.3 D10, reversal | D10 | D10-reversal | 3 (cells 47 to 49) |
| 8.3 D13, F3 and F6 | D13 | D13-F3F6 | 5 (cells 60 to 64) |
| 8.3 D13, contrast | D13 | D13-contrast | 2 (cells 67 to 68) |
| 8.3 D13, installs | D13 | D13-installs | 2 (cells 69 to 70) |
| 8.3 D13, absence | D13 | D13-absence | 3 (cells 71 to 73) |
| 8.3 D19, binding | D19 | D19-binding | 3 (cells 74 to 76) |
| 8.4 Causal (D14) | D14 | D14-causal | 1 (cells 78 to 78) |
| 8.4 Confidence (D14) | D14 | D14-confidence | 2 (cells 79 to 80) |
| 8.4 Quantifier, size, evaluation (D6) | D6 | D6-quantifier | 4 (cells 81 to 84) |
| 8.4 Counterfactual (D6) | D6 | D6-counterfactual | 2 (cells 85 to 86) |
| 8.4 Equivalence (D6) | D6 | D6-equivalence | 2 (cells 88 to 89) |
| 8.4 Noise and size of result (D8) | D8 | D8-noise | 2 (cells 90 to 91) |
| 8.4 Range phrases (D8) | D8 | D8-range | 7 (cells 92 to 98) |
| 8.4 Time words (D6) | D6 | D6-time | 3 (cells 99 to 101) |
| 8.4 Forecast and persistence (D6) | D6 | D6-forecast | 1 (cells 103 to 103) |
| 8.4 Verdict, proof, refutation, fit (D14, D15) | D14+D15 | D14-verdict | 3 (cells 104 to 106) |
| 8.4 Direction (D6) | D6 | D6-direction | 2 (cells 107 to 108) |
| 8.4 Share and coincidence (D9, D13) | D9+D13 | D9-share | 1 (cells 110 to 110) |
| 8.4 Singling out (D13) | D13 | D13-singling | 1 (cells 112 to 112) |
| 8.4 Closed world (D12) | D12 | D12-closed | 3 (cells 113 to 115) |
| 8.4 Mix and rate (D10) | D10 | D10-mixrate | 1 (cells 117 to 117) |
| 8.4 Retention and lifecycle (D19) | D19 | D19-lifecycle | 5 (cells 118 to 122) |
| 8.4 Premise agreement (D18) | D18 | D18-agreement | 2 (cells 123 to 124) |
| 8.6 D15, placement | D15 | D15-placement | 1 (cells 150 to 150) |
| 8.6 D16, free text | D16 | D16-free | 11 (cells 156 to 166) |
| 8.6 D16, order (condition 7) | D16 | D16-order | 9 (cells 167 to 175) |
| 8.6 D16, campaigns | D16 | D16-campaigns | 3 (cells 176 to 178) |
| 8.6 D16, closed event (conditions 4 and 6) | D16 | D16-closed | 2 (cells 180 to 181) |
| 8.6 D16, support line | D16 | D16-support | 1 (cells 183 to 183) |

The 56 records where A and B agree on `id` are the rows whose label is the rule id itself (D1, D1c, D3, D4, D5, D7, D8, D9, D10, D11, D13, D15, D16, D18: one row each, with one or more Pass and Fail cells); there the id is that string. The 41 rows of the table above are the rows of the other rule ids (a label with a word, `D2, direction word`, or two rules).

### 2.2 `segment` (12 records)

A wrote `all`, B wrote `none` where the sentence cites no entry that has a `seg` key (only `check`, `parameters`, `window`, `coverage`, brief paragraphs or `premise` entries). Quotes: contract line 406 (D5): "Each declared segment and event is carried by a cited entry (its `seg` or `ev` key, or the scope of a cited event description)" and "`seg` equal or `all`; a key an entry lacks is exempt (brief paragraphs, `parameters`, `coverage`...". A declared `all` has no cited entry that carries it, so a Pass cannot declare `all` (a Pass passes every check, contract line 8: "A Pass sentence passes every check, not only its own"); `none` is in the enum of line 323 (`all`, each `dimension=value`, ... , none). For the derived cells, contract line 9: "`(as in Pass 1 but X)` keeps the typed fields and the cited entries of that sentence but for the changes X (`not F` drops a field ...)": the field is inherited from the Pass, and a dropped field reads `none`. Answer: B's `none` in all 12. (The contract does not state a default segment for a bracket that names none; this is the reading, listed in open issues.)

| line | A cell | B cell | record | A | B | bracket of the cell | answer |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 386 | 18 | 20 | D2-counts P1 | `all` | `none` | what_moved; cites `check.(all), check.partial_window, check.late_arriving_data, check.defi... | `none` |
| 386 | 19 | 21 | D2-counts F1 | `all` | `none` | as in the Pass but cites `movement.change_pct, movement.change_pp[D1], retention.definitio... | `none` |
| 387 | 20 | 22 | D2-lists P1 | `all` | `none` | recommendations, provide_data; cites `parameters.share_percent` | `none` |
| 387 | 21 | 23 | D2-lists F1 | `all` | `none` | as in the Pass | `none` |
| 389 | 25 | 27 | D3 P2 | `all` | `none` | premise; cites `brief paragraph 2` | `none` |
| 389 | 26 | 28 | D3 F1 | `all` | `none` | Pass 2 without the quotation marks around “is it real” — D8 noise word | `none` |
| 389 | 27 | 29 | D3 F2 | `all` | `none` | what_moved; cites `brief paragraph 2` | `none` |
| 432 | 82 | 88 | D6-equivalence F1 | `all` | `none` | what_moved; cites `check.definition_or_tracking_change` | `none` |
| 441 | 106 | 115 | D12-closed F2 | `all` | `none` | as in the Pass but not iOS, ev5; cites `window.as_of` | `none` |
| 452 | 115 | 125 | D7 P1 | `all` | `none` | recommendations, rerun_when_complete, partial_failed; cites `check.partial_window, window.... | `none` |
| 455 | 125 | 135 | D18 P2 | `all` | `none` | premise; cites `brief paragraph 2, premise.cause_event` | `none` |
| 455 | 129 | 139 | D18 F2 | `all` | `none` | as in the Pass | `none` |

Cell B21 (line 386 F1, D2-counts F1) cites `movement` entries whose `seg` is `all`, while it inherits `none` from the Pass: allowed by "`seg` equal or `all`" (line 406); both `all` and `none` pass D5 there; the inherited field decides (line 9).

### 2.3 `metric` of the lifecycle sentences (4 records): NOT SETTLED

Line 443 (D19 row), Pass 2 and Pass 3 and Fail 1 and 2 cite `lifecycle[players]` entries. A wrote `?`, B wrote `players`. The contract names the metric only by the token `[players]` (line 9: "`[players]` the players' metric"), by "the players' own name" (line 141, the `lifecycle` family) and "the players' metric" (line 321, the `metric` field); no line gives the string. I do not choose between the readers: the four records carry `"unsettled": true`; the value written is B's `players` only so that the field is a string, and the `metric` key of the built `lifecycle` locations of these records is the same working value.

| line | A cell | B cell | record | A | B |
| --- | --- | --- | --- | --- | --- |
| 443 | 109 | 119 | D19-lifecycle P2 | `?` | `players` |
| 443 | 110 | 120 | D19-lifecycle P3 | `?` | `players` |
| 443 | 111 | 121 | D19-lifecycle F1 | `?` | `players` |
| 443 | 112 | 122 | D19-lifecycle F2 | `?` | `players` |

### 2.4 `expect` (1 record)

Line 466, Fail 2 (the pause sentence; A cell 167, B cell 178). A wrote `relation: "?"`, B wrote `relation: "inside_range"`; everything else in `expect` agrees (`within_days` `14`, `share_percent` `none`, `duration_weeks` `none`). Contract line 329: `relation: inside_range / outside_range / none`; line 575: "The support line of an allowed `run_check` is written by code from `expect`: for `rollback` and `pause`, \"support: `<metric>` for `<segment>` is back inside its usual range within `<within_days>` days\"". The sentence itself says "pause of iOS paid acquisition pause and read the move within 14 days" and names no relation; the support line for a pause reads "back inside its usual range", which is `inside_range`. Answer: `inside_range`. It is a reading of line 575 against line 329, not a printed value; listed in open issues.

### 2.5 `cites` (5 records)

| line | A cell | B cell | record | A | B | answer |
| --- | --- | --- | --- | --- | --- | --- |
| 415 | 59 | 61 | D13-F3F6 P2 | event.ev6, relation.in_window(ev6), coverage.caveat, relation.lag_star | event.ev6, relation.in_window(all, ev6), coverage.caveat, relation.lag | same entry. Line 415 (D13, F3 and F6): "US Thanksgiving is dated 2026-11-26, 1 day after the onset of the total." with bracket `coincides, coincides, ev6; cites event.ev6, relation.in_window, coverage.caveat, relation.lag_start`: the sentence is about `the total`, so the relation entry read is the `all` series (`seg="all"`, `ev="ev6"`); line 9 leaves the segment out "when they are the sentence's declared ones", and the declared segment of the sentence is `none`/total. Built: `relation|metric="Daily active players"|win="W1"|seg="all"|ev="ev6"|stat=...`. |
| 415 | 61 | 63 | D13-F3F6 F2 | event.ev6, relation.in_window(ev6), coverage.caveat, relation.lag_star | event.ev6, relation.in_window(all, ev6), coverage.caveat, relation.lag | as the line above (as in the Pass). |
| 415 | 62 | 64 | D13-F3F6 F3 | event.ev6, relation.in_window(ev6), coverage.caveat, relation.lag_star | event.ev6, relation.in_window(all, ev6), coverage.caveat, relation.lag | as the line above (as in the Pass). |
| 434 | 92 | 98 | D8-range F5 | range.current, range.n, range.p_min, looks.m | range.current@W0, range.n@W0, range.p_min@W0, looks.m | B. Bracket: "Pass 2 but not W0 — D5 window differs"; Pass 2 is the sentence "The change of the base window, 0.14%, is within the range of the 11 earlier changes ..." (`range, W0; cites range.current, range.n, range.p_min, looks.m`). "Pass 2 but not W0" changes the declared window to W1 and keeps the cites (line 9), which are the W0 entries; D5 (line 406) "`metric`, `win`, `ev`, `age` equal" then fails: that is the code `D5 window differs`. So the three `range` cites are the W0 entries (`win="W0"`) and `looks.m` has no window. `@W0` is B's own mark, not contract notation. |
| 464 | 148 | 159 | D16-free F2 | event.ev5, gate.state(ev5), check.partial_window, check.late_arriving_ | event.ev5, gate.state(ev5), check.partial_window, check.late_arriving_ | NOT SETTLED (order only). Both hold the same five `check` entries (partial window, late-arriving data, definition or tracking change, players tie-out, parts sum to total) in place of `gate.unread`. Line 464 says "Pass 2 but cites the five `check` entries in place of `gate.unread` (18 cites)" and names neither the entries nor an order; line 23 (`lean`) says only "`parts_sum_to_total` and `players_tie_out` `not_checkable` (five checks in all)". A follows the order of the words of Pass 2's text (players tie-out, then parts sum to total); B follows the order of the checks in section 6 (lines 303 and 306: parts_sum_to_total, players_tie_out). The set and the count (18) do not change the outcome of the example (D1 too many cites). The record carries `unsettled`; the list is written in A's order. |

### 2.6 `cell` and `repeat_of` (163 and 5 records)

A numbers the text cells 1 to 170 and leaves the pointer cells and the D17 pair without a number; B numbers every printed Pass or Fail item 1 to 183 in the document order of section 8, pointer cells included. `cell` is a bookkeeping number, not a contract statement; no contract line gives one. Answer: B's numbering, because it is a function of the contract text alone (the n-th Pass or Fail item of section 8). `repeat_of` follows it. The five repeats (same text, same typed fields, same cites; both readers found five, not the contract's four, see section 6):

| record | A cell | B cell | A repeat_of | B repeat_of |
| --- | --- | --- | --- | --- |
| D6-quantifier (line 430) | 78 | 83 | 46 | 48 |
| D6-quantifier (line 430) | 79 | 84 | 47 | 49 |
| D18 (line 455) | 124 | 134 | 113 | 123 |
| D18 (line 455) | 128 | 138 | 114 | 124 |
| D15 (line 461) | 131 | 141 | 117 | 127 |

The harness skips the records with `repeat_of` set: each repeats the sentence of another record that is run; running both would run one sentence twice.

The `cell` of every record, A against B, is in the table of section 2.1 (the B cell numbers) and in `work-reconcile/diffs.json` (all 163 pairs). Check: the 163 A cells and 163 B cells map one to one in document order (run).

### 2.7 `notation_cites` (66 records)

A writes the cites in the notation of contract line 9 (`family.stat(segment, event)`, the groups EVC, F4C, PA, INST kept, defaults left out, and for a derived cell the result of applying the cell's rule). B writes, for a derived cell, the rule text of the bracket (for example `as in the Pass`, `Pass 2 but not W0`) and for the pointer cells the pointer. Answer: A's form. Line 9 defines this notation, and the field is meant to be the cites, not the rule. `cites` (the full locations) are built from the explicit lists, which agree except in the five records of section 2.5. Every record with a difference (A, then B):

| B cell | record | A | B |
| --- | --- | --- | --- |
| 2 | D1 F1 |  | the Pass but cites nothing |
| 3 | D1 F2 | movement.change_pct | the Pass written eight times in a row (439 characters) |
| 5 | D1c F1 | coverage.events_listed | as in the Pass but cites without movement.change_pct and with coverage.events_listed added |
| 9 | D2-direction F1 | movement.change_pct; movement.base; movement.current | as in the Pass |
| 11 | D2-period F1 | movement.current | the Pass but cites without window.dates |
| 13 | D2-names F1 | relation.in_window; coverage.caveat | the Pass but cites without event.ev4 |
| 15 | D2-digit F1 | split.own_change_pct | as in the Pass |
| 17 | D2-interval F1 | movement.change_pp[D1]; retention.newcombe_low[D1]; retention.newcombe_high[D1]; retention.interval_level[D1];... | as in the Pass |
| 19 | D2-age F1 | movement.change_pp[D1]; retention.definition[D1] | as in the Pass |
| 23 | D2-lists F1 | parameters.share_percent | as in the Pass |
| 25 | D2-figure F1 | split.own_change_pct | as in the Pass but Android; not iOS; cites without split.own_change_pct(iOS) and with split.own_change_pct add... |
| 28 | D3 F1 | brief paragraph 2 | Pass 2 without the quotation marks around “is it real” |
| 31 | D4 F1 | movement.change_pct | as in the Pass |
| 33 | D5 F1 | split.contribution_pp; split.share_of_change; movement.change_pct | as in the Pass but Android; not iOS |
| 35 | D5-crossed F1 | split.own_change_pct | the Pass but iOS; not iOS;US |
| 37 | D5-enum F1 | split.own_change_pct | the Pass but cites without split.own_change_pct(Android) |
| 38 | D5-enum F2 | split.own_change_pct; split.own_change_pct(Android) | as in the Pass but Android; not iOS |
| 40 | D5-metrics F1 | installs.change_pct; split.own_change_pct; split.rate_change_pp[D1]; retention.definition[D1] | as in the Pass but cites with split.rate_change_pp[D1], retention.definition[D1] added |
| 42 | D9 F1 | split.share_of_change | as in the Pass but Android; not iOS; cites without split.share_of_change(iOS), split.share_base(iOS) and with ... |
| 45 | D10 F1 | split.share_base[D1]; split.share_current[D1] | Pass 2 but cites without retention.definition[D1] |
| 54 | D13 P3 | event.ev5; relation.lag_start; relation.in_window; coverage.events_listed; parameters.L; candidates.n_in_L; ca... | as in Pass 1 but weekcohorts; cites without installs.days_below_base, window.length_days, installs.first_day_b... |
| 58 | D13 F3 | event.ev5; relation.lag_start; relation.in_window; coverage.events_listed; parameters.L; candidates.n_in_L; ca... | Pass 2 but weekcohorts; not noretention; cites with installs.change_pct added |
| 62 | D13-F3F6 F1 | EVC; relation.lag_start | as in the Pass |
| 63 | D13-F3F6 F2 | event.ev6; relation.in_window; coverage.caveat; relation.lag_start | as in the Pass |
| 64 | D13-F3F6 F3 | event.ev6; relation.in_window; coverage.caveat; relation.lag_start | as in the Pass |
| 68 | D13-contrast F1 | event.ev5; relation.in_window; coverage.caveat; contrast.rate_from[D1]; contrast.rate_before[D1]; contrast.day... | the Pass but cites without retention.definition[D1] |
| 70 | D13-installs F1 | installs.change_pct; installs.days_below_base; window.length_days; installs.first_day_below_base | as in the Pass |
| 72 | D13-absence F1 | range.onset; coverage.caveat; coverage.events_listed | as in the Pass but cites without candidates.n_on_onset_day and with coverage.events_listed added |
| 73 | D13-absence F2 | candidates.n_on_onset_day; range.onset; coverage.caveat | the Pass but campaign_logged |
| 80 | D14-confidence F1 | EVC; relation.lag_start | as in the Pass |
| 82 | D6-quantifier F1 | split.share_of_change | as in the Pass |
| 91 | D8-noise F1 | range.current; range.n; range.median; range.p_min; looks.m | as in the Pass but short |
| 94 | D8-range F1 | range.current; range.n; range.p_min; looks.m | as in the Pass but cites without range.median |
| 95 | D8-range F2 | range.current; range.n; looks.m | as in the Pass but cites without range.median, range.p_min |
| 98 | D8-range F5 | range.current; range.n; range.p_min; looks.m | Pass 2 but not W0 |
| 105 | D14-verdict F1 | split.rate_base[D1]; split.rate_current[D1]; retention.definition[D1]; event.ev5; relation.in_window; coverage... | as in the Pass but reasons, hypothesis, ev5, release_content/rate_moves_with_movement/read_source release_note... |
| 108 | D6-direction F1 | split.own_change_pct; split.share_base | as in the Pass |
| 121 | D19-lifecycle F1 | window.dates; lifecycle.churned[players] | as in the Pass but cites without lifecycle.new[players], lifecycle.new_previous[players] and with lifecycle.ch... |
| 122 | D19-lifecycle F2 | lifecycle.churned[players]; lifecycle.active_before[players]; window.dates | as in the Pass but cites without check.late_arriving_data |
| 124 | D18-agreement F1 | premise.size_agrees; movement.change_pct | as in the Pass |
| 131 | D8 F1 | split.own_change_pct; installs.change_pct | Pass 1 but within |
| 138 | D18 F1 | premise.size_agrees; movement.change_pct | as in the Pass |
| 139 | D18 F2 | brief paragraph 2; premise.cause_event | as in the Pass |
| 146 | D15 F2 | split.own_change_pct; installs.change_pct | Pass 1 but acquisition/new_players_move_with_movement/none; not acquisition/new_players_move_with_movement/rea... |
| 147 | D15 F3 | EVC; split.own_change_pct | Pass 2 but release_content/segment_holds_movement/holdout; not release_content/segment_holds_movement/read_sou... |
| 148 | D15 F4 | event.ev5; coverage.caveat; split.own_change_pct | Pass 2 but cites without relation.in_window |
| 155 | D16 F2 | event.ev5; gate.unread; relation.overlaps; relation.overlaps_in_scope; parameters.L; coverage.caveat; paramete... | Pass 1 but cites without gate.state |
| 157 | D16-free P2 | PA; INST; relation.lag_start | as in Pass 1 but lean |
| 158 | D16-free F1 | PA; INST; relation.lag_start | as in Pass 1 but retention6w |
| 159 | D16-free F2 | event.ev5; gate.state; check.partial_window; check.late_arriving_data; check.definition_or_tracking_change; ch... | Pass 2 but cites the five `check` entries in place of `gate.unread` (18 cites) |
| 160 | D16-free F3 | PA; INST; relation.lag_start | Pass 1 but no earlier investigate sentence |
| 161 | D16-free F4 | PA; INST; relation.lag_start | Pass 1 with its first clause replaced by “Revert iOS 3.4 because the tutorial caused the iOS fall from 10% of ... |
| 162 | D16-free F5 | PA; INST; relation.lag_start | Pass 1 with its first clause replaced by “Roll back iOS 3.4 for iOS players to undo the iOS fall” |
| 163 | D16-free F6 | PA; INST; relation.lag_start | Pass 1 with “precedes the onset of iOS by 4 days” replaced by “shipped as the iOS fall began” |
| 164 | D16-free F7 | PA; INST; relation.lag_start | Pass 1 without “the log may be incomplete” |
| 165 | D16-free F8 | PA; INST; relation.lag_start | Pass 1 with “iOS 3.4 tutorial” replaced by “lone listed release iOS 3.4” |
| 170 | D16-order F1 | PA; INST | Pass 1 but no earlier investigate sentence |
| 171 | D16-order F2 | PA; INST | Pass 1 but after acquisition/split_by platform for iOS |
| 172 | D16-order F3 | PA; INST | Pass 1 but after acquisition/read_source acquisition_calendar for Android |
| 173 | D16-order F4 | PA; INST | Pass 1 but after ACQ (dropped after two repairs) |
| 174 | D16-order F5 | PA | Pass 3 but after ACQ; not installs_up |
| 175 | D16-order F6 | PA | Pass 3 but installs_small; not installs_up |
| 176 | D16-campaigns P1 | PA; INST | as in Pass 1 of D16, order but campaign_logged, after ACQ, CAMP |
| 177 | D16-campaigns F1 | PA; INST | the Pass but after ACQ |
| 180 | D16-closed F1 | PA; INST | as in Pass 1 but retention6w |
| 183 | D16-support F1 | PA; INST | Pass 1 with “10” replaced by “20” |

### 2.8 Readings that A and B share (no difference, but the contract is not explicit)

Listed in open issues (section 8): the default segment of a bracket, the metric of a sentence whose cites carry another metric (cells B21, B38, B86), the `age` of the derived Fails, the shape of `prior`, the `expect` of the Fail with the support line (`10`/`2` kept while the text says 20%), the `windows` default, the straight quotes of D3 F1, the base of "Pass 1 but cites without gate.state" (the D16 row has no gate.state in its Pass 1), the read of "4 to 2" in D16 closed F2, and the Fails whose typed fields also break another rule (not an issue: contract line 8, "a Fail sentence is refused by the rule named in its row (and may be refused by others as well)").

## 3. The cites: how they were resolved

Built with `analyst_iv_diagnose.locations.make` (the ref venv, run `work-reconcile/build_final.py`), never by string concatenation, from the explicit cite list of each record (A's `cites`, equal to B's after the five differences above), the sentence's window, and the rules:

- `[D1]` is `age="1"` with metric `D1 retention of installs`; no tag is the headline `Daily active players`; `[players]` is `players` (section 2.3).
- `movement`: `seg="all"`. `split`: `dim` is the dimension of the segment (`platform`, `country`, `tier`, `(crossed)` for `platform=iOS;country=US`); a statistic of the dimension itself (`reversal`, `mix_effect_pp`, `rate_effect_pp`) takes `seg="all"` and `dim="platform"` (the dimension named in the sentence, "By platform"). `range`, `candidates`, `relation`, `contrast`, `installs`: the segment is the one named in the cite; `installs` of a segment carries `dim="platform"` as in the fixtures; its `all` row has no `dim`.
- `relation`: metric is the headline; the segment is the series the event's scope is read on (iOS for ev2, ev5, ev7, Android for ev1 and ev4, `all` for ev3 and ev6); `(ev6)` alone means `all`.
- `check.(all)` is `check|name="(all)"|stat="n_not_checkable"` (the figure 3 of the counts sentence; line 9 does not name the statistic); other `check.<name>` is `stat="state"`. `parameters.share_percent`, `duration_weeks`, `within_days`: `stat="list"`; `L`, `p_reference`: `stat="value"` (line 9: `"list"` or `"value"`). `event.ev5` is `stat="description"`, `event.start` `stat="start"`; `window.<stat>` takes the sentence's window; `retention.definition[D1]` is `win="W1"`, `age="1"`, `seg="all"`.
- `brief paragraph 2` stays the string `paragraph 2`, the `location` that the parsed brief entries E1 and E2 carry in the case ledger (`case_ledger.json`, file `brief.md`).

Lookup: `case_ledger.json` (148 entries; 8 of the 18 families exist at T17: parameters 20, window 10, check 10, movement 4, split 54, range 18, looks 5, premise 7; plus the 2 brief paragraphs and 18 header lines). For a ledger-recipe fixture (`short`, `tiny`, `within`, `lean`, `ratio`, `weekcohorts`, `installs_up`, `installs_small`, `rise`) the case ledger edited by the fixture's puts and removes from `fixtures.json` (a put of an absent entry creates it; a remove that matches nothing is ignored). A data-recipe fixture (`partial_failed`, `noretention`, `tier`, `daypair`, `retention6w`, `campaign_logged`) is looked up in the case ledger; for `tier` the inferred put of `fixtures.json` (`split|...|dim="tier"|seg="tier=2"|stat="own_change_pct"`, precision `inferred`) is added, because the one record of that fixture cites nothing else.

Result: 786 cites in the 169 records (120 distinct); 278 resolve, 508 do not (76 distinct locations). A cite that does not resolve stays in `cites` (as built) and its notation is in the record's `cites_unresolved`; the detail (record id, notation, built location, reason) is in `unresolved_cites.json`. Reasons:

| reason | cites |
| --- | --- |
| family absent at T17 | 449 |
| entry of the retention metric absent at T17 | 47 |
| range holds the total series only at T17 | 11 |
| window.data_through is not in the case ledger | 1 |

By family: relation 107, installs 89, coverage 70, event 59, gate 50, retention 35, split 30, candidates 26, movement 17, range 11, lifecycle 7, contrast 6, window 1.

Cites that resolve to a withheld entry: one. Cell 42 (D9 F1, "as in the Pass but Android ...") cites `split.share_of_change(Android)`, which is E82 of the case ledger; E82, E115 and E118 (shares under `share_floor`) exist in the ledger with `withheld` true. The cite resolves (the entry exists); that the entry is withheld is the point of the Fail (line 410: "which must not be withheld, so a segment under the floor gets no share words"; code "D9 withheld share"), so it is not listed as unresolved.

The D11 cites (cells 50 and 51, `range.*(iOS)` and `range.*(US)`): line 413 says a segment's `range` entry "exists only for the total and for dimension values that appear in a change-log scope", so by the contract iOS has one (scope of ev2 and ev5) and US has none (that is the Fail, "D11 no range entry for the segment"); at T17 the case ledger holds the total series only, so both do not resolve and carry the reason "range holds the total series only at T17". At the stage that builds the segment series, iOS must resolve and US must still not.

## 4. UNSETTLED records

Each line below starts with `UNSETTLED`; `examples.check.py` reads these lines and asserts that the set equals the set of records with `"unsettled": true`.

UNSETTLED D19-lifecycle@119  (line 443): metric of a lifecycle sentence: the contract gives no string

UNSETTLED D19-lifecycle@120  (line 443): metric of a lifecycle sentence: the contract gives no string

UNSETTLED D19-lifecycle@121  (line 443): metric of a lifecycle sentence: the contract gives no string

UNSETTLED D19-lifecycle@122  (line 443): metric of a lifecycle sentence: the contract gives no string

UNSETTLED D16-free@159  (line 464): order of the five check cites: the contract does not name them or their order

UNSETTLED D8-range@hidden  (line 434): the contract says the example exists (line 30) but prints no text; both readers proposed the F1 sentence of the row on the within fixture

The hidden record: contract line 30 says "one example, the D8 Pass on a `within` series, is run but printed only by its W0 twin". It prints no text. Both readers proposed the F1 sentence of the range-phrases row on the `within` fixture, because the `within` recipe (line 17: "the total's `range.position` is `within`") changes only the position, so `current` -7.99, `n` 12 and `p_min` 0.0769 stay: "The change of -7.99% is within the range of the 12 earlier changes; the smallest p this check can give with 12 earlier changes is 0.0769." (range; cites `range.current, range.n, range.p_min, looks.m`; fixture `within`). That is the Fail of line 434 F1 on the case fixture, and the Pass on `within`. It is the last record, `cell` null, `line` 434; it is in `examples.json`, not in a separate file.

## 5. Cells without a record

Pointer cells (11): the cell holds only "as D<n>"; the sentence is Pass 1 of the row it names. They are not records (a record would repeat another record with a different row; both readers' pointer records carry no text of their own).

| contract line | cell | points at |
| --- | --- | --- |
| 416 | P1 | as D13 (Pass 1 of the D13 row) |
| 416 | F1 | the last Fail of D13 (1 and 2 swapped) |
| 428 | P1 | as D5 |
| 432 | P1 | as D2, counts |
| 436 | P1 | as D4 |
| 439 | P1 | as D9 |
| 440 | P1 | as D5 |
| 442 | P1 | as D10 |
| 462 | P1 | as D8 (a split_by investigation) |
| 467 | P1 | as D16, order |
| 468 | P1 | as D16, order |

Also without a record: the two "see the rows" cells of the D2 row (line 379), and the two D17 cells (line 454: "a renderer test: a report text that holds every printed blocker line" and "the same text without the `reversal` line"), which are report texts for a renderer test, not typed sentences. Total: 183 Pass or Fail items = 168 records + 11 pointer + 2 "see the rows" + 2 D17.

## 6. Counts, against contract line 30

Line 30: "165 sentences run, in 58 rows of section 8; the tables print 169 cells: four repeat another row's cell, one is a report text, and one example, the D8 Pass on a `within` series, is run but printed only by its W0 twin".

| | contract | here |
| --- | --- | --- |
| rows of section 8 | 58 | 58 (run: `extract.py`; both readers 58) |
| printed sentence cells (records with a cell) | | 168 |
| printed text cells (sentence cells + 2 D17 report texts) | 169 | 170 |
| repeats of another row's cell | 4 | 5 |
| records | | 169 (168 printed + 1 not printed) |
| run sentences (`repeat_of` null) | 165 | 164 |

The contract numbers are reproduced by one reading and not by the other: if the contract counts the four repeats of the quantifier and D18 cells (Quantifier F2 = D10-reversal F1, Quantifier F3 = D10-reversal F2, D18 P1 = Premise-agreement P1, D18 F1 = Premise-agreement F1) and not the fifth (D15 P1 = D8 P1, the sentence "Fewer new iOS players is one hypothesis for the iOS fall of -12.07%." with the same fields and cites), and counts the D17 pair as one report text, then 163 + 5 sentence cells + 1 = 169 cells and 163 + 1 (D15 P1 counted as its own) + 1 hidden = 165 run. With every textual repeat marked, as here, 163 + 1 hidden = 164 run and 170 text cells. I mark all five: D15 P1 is the same sentence with the same typed fields and cites as D8 P1 (run: A and B agree, my own comparison of text and fields agrees). To run 165, a harness would run D15 P1 as well (set its `repeat_of` to null). Listed in open issues and in the differences from the contract.

Per contract section (records, Pass, Fail), run by `examples.check.py` (`examples.check.out`).

## 7. Anchor check

The first four records of `sandbox/analyst-iv-diagnose/tests/data/rules/evidence.json` against the first four of `examples.json` on the 20 keys (cites and `others` as full strings): no difference (run). Fail 1 `D1 cites nothing`, record 3 the Pass text eight times (439 characters) `D1 text over the cap`, record 4 `D1c`. An earlier draft of mine held `others` of the D1c records in notation; that was my slip and is fixed (`others` is the full-string list).

## 8. Open issues (contract ambiguities and inconsistencies, with my reading)

1. Contract line 30 counts do not reproduce from the tables as printed. Line 30 says 169 printed cells, 4 repeats and 165 run. The tables give 168 sentence cells + 2 D17 report-text cells (170 text cells) and 5 textual repeats, so 164 run (163 + the hidden `within` Pass). Both numbers come out if the contract counted D15 P1 as its own cell (it is the same sentence, fields and cites as D8 P1, line 461 against line 453) and the D17 pair as one report text. All five repeats carry `repeat_of`; a harness that wants 165 runs D15 P1 too (set its `repeat_of` to null).
2. The default `segment` of a bracket that names none is not stated (line 9 names the fields, line 323 gives the enum `all`, each `dimension=value`, none). Reading: a Pass that cites no entry with a `seg` key cannot declare `all` (D5, line 406: a declared segment must be carried by a cited entry), so `none`; a derived Fail keeps the Pass's field (line 9: "keeps the typed fields ... but for the changes X"; `not F` drops a field). 12 records (A wrote `all`, B `none`); I took `none`.
3. The string of the players' metric is not given (line 9 `[players]` "the players' metric", line 141 "the players' own name", line 321 "the players' metric"). 4 records (line 443) carry `unsettled`; the working value is `players`, also in the `metric` key of the built `lifecycle` locations.
4. The order of the five `check` cites of the D16 free-text F2 (line 464) is not given: A writes players_tie_out before parts_sum_to_total (the order of the words of Pass 2), B the order of the checks in section 6 (lines 303 and 306). Record unsettled (order only).
5. The hidden D8 Pass on a `within` series (line 30) prints no text. Both readers proposed the F1 sentence of line 434 on the `within` fixture (position within; n 12, p_min 0.0769 unchanged by the recipe of line 17). The record is in `examples.json` as the last record (`cell` null, `unsettled`). Note: the real T17 run of `within` (fixtures.md) reads n 11, p_min 0.0833 on a window moved back a week, which is not what the ledger recipe says.
6. `expect.relation` of the pause Fail (line 466 F2): the sentence names no relation. Reading: `inside_range`, from the support line of a pause, "is back inside its usual range within <within_days> days" (line 575), against the enum of line 329. A wrote `?`.
7. `check.(all)` in the D2 counts sentence (line 386, "3 checks could not be run"): line 9 names no statistic for `(all)`. Built as `check|name="(all)"|stat="n_not_checkable"`. The T17 case ledger reads 4.0 for it (no players file at T17, so `players_tie_out` is also not checkable), the contract's 3.
8. `metric` (line 321): `none` only for a sentence that cites only `installs` entries (2 records: B cells 69 and 70, line 418); the header metric otherwise, also when no cited entry carries a metric (14 records cite only check, parameters, window, coverage, event, gate, brief or premise entries; the anchor Fail "D1 cites nothing" keeps the header metric). If `none` was meant for those, 14 records change.
9. A derived Fail keeps the Pass's typed fields (line 9) even where its new cites carry another metric: cell 86 (line 431, Counterfactual F1: text about daily active players, cites `movement.change_pct`) keeps `D1 retention of installs` and `age` `1` of its Pass; cell 21 (line 386 F1, two metrics) keeps the header metric and `age` `none`. Both readers read it the same way; the alternative is the metric of the cites.
10. `retention.definition[D1]` and the other `retention` cites are built with `seg="all"` (line 142: `seg` is a required key of `retention`; line 406: "`seg` equal or `all`"). In the iOS sentences (D13 contrast, D19) the contract does not say whether the iOS cell is meant; A kept the cite bare. None of them resolves at T17 (no retention family), so this is not yet visible.
11. D16 Fail "Pass 1 but cites without gate.state" (line 463): Pass 1 of that row is the `investigate` sentence of cell 151, which cites no `gate.state`. Both readers built the Fail from the first product-action Pass of the D16 order rows (a holdout sentence with the PA group). The record is B cell 155.
12. D16 closed-event F2 (line 467): "Pass 1 with `4` replaced by `2` (as in Pass 1 but ev2; not ev5 ...)": read as the event name `iOS 3.4` to `iOS 3.2` (ev2), not every `4` of the text (`14 days` is untouched). B cell 181.
13. `prior` is a list of lists `[action, cause_kind, check, segment]` of the earlier `investigate` sentences (the anchor holds only empty lists; line 9: "the earlier `investigate` sentences the rule reads, each by its name"); a dropped earlier sentence has a fifth element `dropped` (D16 order F4, B cell 173). The shape is the readers' convention, not printed.
14. Typed `expect` of the support-line Fail (line 468): `share_percent` 10 and `duration_weeks` 2 stay while the sentence says 20% (the rule: "the sentence writes equal the typed expect values"); the Fail is the mismatch.
15. The fixtures `rise`, `weekcohorts`, `installs_up`, `installs_small`, `ratio` and `tiny` change figures that a sentence on them would print; the contract prints the sentence of each example, and the records hold exactly those texts. Where a derived example is on such a fixture and the contract gives no new text, the record keeps the text of its Pass (I read the 42 derived texts against their rules; the arithmetic behind each changed figure was not recomputed).
16. `weekcohorts` (line 25) removes three installs entries that the two-week case ledger does not hold (fixtures.md): the removes match nothing and are ignored; `tier` (line 20) gives no figure, the `-3.10` of the Pass is the contract's text and my put of it in the tier ledger is inferred (fixtures.md: no natural grouping of the case gives -3.10).
17. `@W0` in B's cite list of line 434 F5 is not contract notation; the three `range` cites are built with `win="W0"` (D5 window differs, section 2.5).
18. Cites that resolve to nothing at T17 are kept in `cites` as built and also listed in `cites_unresolved` and `unresolved_cites.json`; the task text says a cite that does not resolve must not be dropped and that its notation is kept as `cites_unresolved`; I read that as both. A harness that runs the records at T17 must skip or expect a failure on the 103 records that have `cites_unresolved`.

