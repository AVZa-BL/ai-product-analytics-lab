# Analyst's IV diagnosis: Daily active players

- status: ok
- run: no model: the premise and the draft were not requested

## Inputs

- header.md: text, 656 bytes, sha256 47c6f315eb9be02f48f7b9d360bf47105204e80207c564ccb4e98783aeb16856
- brief.md: text, 382 bytes, sha256 46f029de921a8c62fc8c150bf71043b5738381987b972f6b0cdc9ae1d53fca10
- breakdown.csv: csv, 13,532 bytes, sha256 d6d37e3ee29b06d9a1b0f61830c02b897902e9ec34be19848323616d8e44d8ae
- changelog.csv: csv, 145 bytes, sha256 c7828c5e8f0e776321d955244d3bb4a7e15ffa746d76c676e2f7dc30749e61f5

## Mapping

- header (source: `header.md`)
  - metric: Daily active players
  - headline: breakdown
  - definition: distinct players with at least one session on a UTC calendar day, per day; weekly figure is the mean of the seven daily values
  - current: 2026-11-23..2026-11-29
  - base: 2026-11-16..2026-11-22
  - basis: week_over_week
  - aggregation: mean
  - as_of: 2026-12-01
  - time_zone: UTC (a label: nothing is converted)
  - retention.metric: D1 retention of installs
  - retention.kind: on
  - retention.return_event: any session
  - retention.anchor_event: install
  - retention.denominator: all_installs
  - retention.window_model: calendar
  - retention.lag_days: 0
  - retention.ages: 1
  - players.active: at least one session on the UTC calendar day
  - players.first_seen: the UTC date of the first session
- windows: current 2026-11-23..2026-11-29 (2026-W48); base 2026-11-16..2026-11-22 (2026-W47); the window before it 2026-11-09..2026-11-15 (2026-W46)
- basis: week_over_week
- not used: `retention.*` (no retention table was read)
- not used: `players.*` (no players file was read)
- premise: no model: the premise and the draft were not requested

## Data checks

| check | state | reason | checkable with |
| --- | --- | --- | --- |
| window shape | passed |  |  |
| partial window | not_checkable | data_through is not given: date arithmetic alone cannot show that the last day is complete | data_through in the header |
| missing or duplicate rows | passed |  |  |
| parts sum to total | passed |  |  |
| late-arriving data | not_checkable | no input of version 1 carries ingestion times | ingestion times or an earlier export |
| definition or tracking change | not_checkable | the change log holds no such row that meets the windows; the log may be incomplete | a definition_change or tracking_change row in the change log |
| players tie-out | not_checkable | no players file was given | a players file and a matching breakdown |

3 passed, 0 failed, 4 not checkable

## Parameters

| name | value | used by | note |
| --- | --- | --- | --- |
| `n_min` | 4 | the usual range | the rank is refused below it |
| `p_min_act` | 0.1 | the word `unusual`; condition 2 of the product-action gate | what acts must have at least the history that a word needs (so n is at least 9) |
| `p_reference` | 5.0% | the 5% line (`five_percent_unreachable`, `provide_data`) | `five_percent_n` (19) is derived from it, not a parameter |
| `k_weeks` | 4 | the onset | onset baseline: the weeks before the candidate day; needs 42 days |
| `L` | 14 | relations, candidates, the chance count | the candidate window and the overlap window, in days |
| `share_floor` | 10.0% | shares, relations, the share words | a share under it, of the absolute net change, is withheld |
| `gross_floor` | 10.0% | shares | 10% of the sum of the absolute segment changes: the shares of a whole dimension are withheld when the net change is small against the gross movements |
| `move_floor` | 10.0% | the fit of `new_players_move_with_movement` | installs must have moved by at least this much, in the movement's direction |
| `top_segments` | 10 | the entries of a split | entries per dimension; the printed table holds every row |
| `contrast_min_days` | 7 | the event contrast | cohort days a side, in whole weeks; below it there is no contrast |
| `max_cites` | 16 | the evidence check | the most ledger ids one sentence may cite |
| `max_sentences` | premise 5, what_moved 4, range 4, where 16, coincides 6, reasons 6, conclusions 4, recommendations 6 (51 in all) | the draft | one cap per section so that the last sections are not the ones cut |
| `funnel_steps_max` | 6 | the funnel | at most 5 step rates, 32 evaluations |
| `change_log_max` | 30 | the change log | derived from the ledger limit |
| `read_source` | acquisition_calendar, marketing_calendar, holiday_calendar, release_notes, sdk_changelog, store_listing_history, incident_log, tracking_plan, experiment_readout | `investigate` sentences | the sources a reading may name |
| `instrumentation_audit` | sdk_changelog, server_logs, tracking_plan | `investigate` sentences of the cause kind instrumentation | the sources an audit may name |
| `share_percent` | 5%, 10%, 20% | the `expect` of a run_check | the shares of the scope a holdout, ramp or experiment may hold out |
| `duration_weeks` | 1, 2, 4 | the `expect` of a run_check | the weeks a holdout, ramp or experiment may run |
| `within_days` | 7, 14, 28 | the `expect` of a run_check | the days a rollback or pause may be read within |
| `event_kinds` | release, campaign, incident, holiday, experiment_ramp, definition_change, tracking_change | the change log | the closed list of event kinds |

## What moved

| metric | window | base | current | change | change % |
| --- | --- | --- | --- | --- | --- |
| Daily active players | current against base | 3867.4 | 2681.7 | -1185.7 | -30.66 |

## Outside the usual range?

| metric | series | window | change % | earlier changes | smallest p | median % | min % | max % | position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Daily active players | all | current against base | -30.66 | 12 | 0.0769 | 0.49 | -31.92 | 2.36 | within |
| Daily active players | all | base against the window before it | -31.92 | 11 | 0.0833 | 0.86 | -1.95 | 2.36 | beyond_all |
| Daily active players | platform=iOS | current against base | -33.66 | 12 | 0.0769 | 0.58 | -32.56 | 3.19 | beyond_all |

The median is that of all the changes, the current one included; min and max are those of the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check can give for exchangeable changes: it is not a false-alarm rate.

- onset of iOS: not_located

In series with no change at all (98 days of independent daily values with 3% noise, or of a level that walks 1% a day under the same noise; 1,000,000 series each) an onset exists in the shares below, the first of each pair for independent values and the second for the walking level:
- a fall fixed in advance: 20.0% and 23.8%
- a series of a change-log scope, in the direction of its change: 26.3% and 37.7%
- a change beyond all 12 earlier changes: 38.7% and 62.1%, more with more earlier changes (34% and 45% with 4, 41% and 72% with 25, 44% and 78% with 51); this run has 12

An onset is a timing aid, never a test.

2 of 3 looks exceeded

## Where

marginal: the other dimensions are free to shift

| platform | base | current | change | own change % | contribution (x100 = pp) | share of change % | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iOS | 2752.4 | 1826.0 | -926.4 | -33.66 | -0.239546 | 78.1 | 71.2 | 68.1 | 1 |
| Android | 1115.0 | 855.7 | -259.3 | -23.25 | -0.067043 | 21.9 | 28.8 | 31.9 | 2 |

residual: 0.0; values beyond the top: 0; shares withheld: no

marginal: the other dimensions are free to shift

| country | base | current | change | own change % | contribution (x100 = pp) | share of change % | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US | 1971.3 | 1340.3 | -631.0 | -32.01 | -0.163158 | 53.2 | 51.0 | 50.0 | 1 |
| ROW | 1896.1 | 1341.4 | -554.7 | -29.25 | -0.143432 | 46.8 | 49.0 | 50.0 | 2 |

residual: 0.0; values beyond the top: 0; shares withheld: no

marginal: the other dimensions are free to shift

| cell | change | own change % | share of change % |
| --- | --- | --- | --- |
| platform=iOS;country=US | -566.3 | -33.27 | 47.8 |
| platform=iOS;country=ROW | -360.1 | -34.29 | 30.4 |
| platform=Android;country=ROW | -194.6 | -23.00 | 16.4 |
| platform=Android;country=US | -64.7 | -24.06 | withheld (share floor) |

## What coincides

| event | date | kind | scope | name | onset | lag from start (days) | lag from end (days) | in window | scope moved | scope share % | overlaps | evidence level | chance count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ev1 | 2026-11-12 | release | platform=iOS | iOS 3.3: x | n/a | n/a | n/a | n/a | n/a | n/a | n/a | scope not checkable | n/a |
| ev2 | 2026-11-14..2026-11-25 | experiment_ramp | all | Tutorial ramp | n/a | n/a | n/a | n/a | n/a | n/a | n/a | scope not checkable | n/a |

The change log lists 2 events from 2026-11-12 to 2026-11-25; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding.

ev1 iOS 3.3 (release, scope platform=iOS): gate.state closed at condition 2: the move is not outside the usual range with the history an action needs
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 FAIL; within, n 12, p_min 0.0769 (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  4 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for platform=iOS with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev2 Tutorial ramp (experiment_ramp, scope all): gate.state closed at condition 2: the move is not outside the usual range with the history an action needs
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 FAIL; within, n 12, p_min 0.0769 (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  4 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for all with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

## Not shown

- check_not_checkable: the check partial window could not be run: data_through is not given: date arithmetic alone cannot show that the last day is complete. Clears with: data_through in the header.
- check_not_checkable: the check late-arriving data could not be run: no input of version 1 carries ingestion times. Clears with: ingestion times or an earlier export.
- check_not_checkable: the check definition or tracking change could not be run: the change log holds no such row that meets the windows; the log may be incomplete. Clears with: a definition_change or tracking_change row in the change log.
- check_not_checkable: the check players tie-out could not be run: no players file was given. Clears with: a players file and a matching breakdown.
- five_percent_unreachable: a 5% level needs 19 earlier changes and there are 12. Clears with: 19 earlier changes.
- base_window_unusual: the base window is beyond all 11 earlier changes of its own. Clears with: a current window after the break: `--current` and `--base` moved by whole weeks (another base is out of version 1).
- onset_not_located: the onset of platform=iOS is not located: the move began on or just before the base window's first day. Clears with: `--current` and `--base` moved so that the base window starts before the fall.
- log_coverage: The change log lists 2 events from 2026-11-12 to 2026-11-25; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding. Clears with: none: a standing caveat.
- new_players_not_read: new players were not read: the prediction new_players_move_with_movement is cannot_say. Clears with: a retention table (any cohort grain), or a players file on single-day windows.
- time_of_year: time of year was not assessed. Clears with: not assessed: no annual seasonality or holiday model.

## Provenance

- Analyst's IV Diagnose 0.1.0
- Analyst's IV 0.1.0
- Answers: none were asked (--no-model).
