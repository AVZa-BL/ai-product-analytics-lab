# Analyst's IV diagnosis: Daily active players

- status: ok
- run: no model: the premise and the draft were not requested

## Inputs

- header.md: text, 656 bytes, sha256 47c6f315eb9be02f48f7b9d360bf47105204e80207c564ccb4e98783aeb16856
- brief.md: text, 382 bytes, sha256 46f029de921a8c62fc8c150bf71043b5738381987b972f6b0cdc9ae1d53fca10
- breakdown.csv: csv, 16,511 bytes, sha256 cade8074010b9f290ebd039f3d9fd58f42b423c53b79dc11ef927dc0fafd42ed
- changelog.csv: csv, 428 bytes, sha256 336dca29b7580cd158e0a32f65eeb344fe97d69b2deed7cfe79cdc07929f5b1c
- players.csv: csv, 3,486,896 bytes, sha256 6903a48596976905f804d72925fcf64f38efdb89ae8d04becc31e7efeec7ca07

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
| players tie-out | not_checkable | the breakdown is not a count of players | a players file and a matching breakdown |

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

| metric | window | base % | current % | change (x100 = pp) |
| --- | --- | --- | --- | --- |
| Daily active players | current against base | 14.22 | 13.09 | -0.011357 |

## Outside the usual range?

| metric | series | window | change (x100 = pp) | earlier changes | smallest p | median (x100 = pp) | min (x100 = pp) | max (x100 = pp) | position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Daily active players | all | current against base | -0.011357 | 12 | 0.0769 | 0.000696 | -0.002657 | 0.003214 | beyond_all |
| Daily active players | all | base against the window before it | 0.000193 | 11 | 0.0833 | 0.001200 | -0.002657 | 0.003214 | within |
| Daily active players | platform=Android | current against base | 0.001707 | 12 | 0.0769 | 0.000236 | -0.002850 | 0.003371 | within |
| Daily active players | platform=iOS | current against base | -0.024421 | 12 | 0.0769 | 0.001121 | -0.003221 | 0.005971 | beyond_all |

The median is that of all the changes, the current one included; min and max are those of the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check can give for exchangeable changes: it is not a false-alarm rate.

- onset of the total: 2026-11-25; onset days: 5
- onset of Android: none
- onset of iOS: 2026-11-23; onset days: 7

In series with no change at all (98 days of independent daily values with 3% noise, or of a level that walks 1% a day under the same noise; 1,000,000 series each) an onset exists in the shares below, the first of each pair for independent values and the second for the walking level:
- a fall fixed in advance: 20.0% and 23.8%
- a series of a change-log scope, in the direction of its change: 26.3% and 37.7%
- a change beyond all 12 earlier changes: 38.7% and 62.1%, more with more earlier changes (34% and 45% with 4, 41% and 72% with 25, 44% and 78% with 51); this run has 12

An onset is a timing aid, never a test.

2 of 4 looks exceeded

## Where

marginal: the other dimensions are free to shift

| platform | numerator base | numerator current | denominator base | denominator current | denominator change | denominator change % | rate base % | rate current % | rate change (x100 = pp) | rate term (x100 = pp) | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iOS | 28337 | 24918 | 140000 | 140000 | 0 | 0.00 | 20.24 | 17.80 | -0.024421 | -0.012211 | 50.0 | 50.0 | 1 |
| Android | 11484 | 11723 | 140000 | 140000 | 0 | 0.00 | 8.20 | 8.37 | 0.001707 | 0.000854 | 50.0 | 50.0 | 2 |

rate effect (x100 = pp): -0.011357; mix effect (x100 = pp): 0.000000; reversal: no; entry and exit: none; values beyond the top: 0

marginal: the other dimensions are free to shift

| country | numerator base | numerator current | denominator base | denominator current | denominator change | denominator change % | rate base % | rate current % | rate change (x100 = pp) | rate term (x100 = pp) | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US | 20293 | 18306 | 140000 | 140000 | 0 | 0.00 | 14.50 | 13.08 | -0.014193 | -0.007096 | 50.0 | 50.0 | 1 |
| ROW | 19528 | 18335 | 140000 | 140000 | 0 | 0.00 | 13.95 | 13.10 | -0.008521 | -0.004261 | 50.0 | 50.0 | 2 |

rate effect (x100 = pp): -0.011357; mix effect (x100 = pp): 0.000000; reversal: no; entry and exit: none; values beyond the top: 0

marginal: the other dimensions are free to shift

crossed cells (effects only): rate effect (x100 = pp): -0.011357; mix effect (x100 = pp): 0.000000; reversal: no; entry and exit: none

no segments: numerator effect (x100 = pp): -0.011357; denominator effect (x100 = pp): 0.000000

## What coincides

| event | date | kind | scope | name | onset | lag from start (days) | lag from end (days) | in window | scope moved | scope share % | overlaps | evidence level | chance count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ev1 | 2026-09-17 | release | platform=Android | Android 3.1: new character skins | n/a | n/a | n/a | n/a | n/a | n/a | n/a | scope not checkable | n/a |
| ev2 | 2026-10-08 | release | platform=iOS | iOS 3.2: performance fixes | n/a | n/a | n/a | n/a | n/a | n/a | n/a | scope not checkable | n/a |
| ev3 | 2026-10-22..2026-11-02 | campaign | all | Halloween event | n/a | n/a | n/a | n/a | n/a | n/a | n/a | scope not checkable | n/a |
| ev4 | 2026-11-17 | release | platform=Android | Android 3.5: seasonal event and store listing refresh | n/a | n/a | n/a | n/a | n/a | n/a | n/a | scope not checkable | n/a |
| ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update | n/a | n/a | n/a | n/a | n/a | n/a | n/a | scope not checkable | n/a |
| ev6 | 2026-11-26 | holiday | all | US Thanksgiving | n/a | n/a | n/a | n/a | n/a | n/a | n/a | scope not checkable | n/a |

The change log lists 6 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding.

ev1 Android 3.1 (release, scope platform=Android): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev2 iOS 3.2 (release, scope platform=iOS): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev3 Halloween event (campaign, scope all): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          new_players_move_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev4 Android 3.5 (release, scope platform=Android): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev5 iOS 3.4 (release, scope platform=iOS): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev6 US Thanksgiving (holiday, scope all): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

## Not shown

- check_not_checkable: the check partial window could not be run: data_through is not given: date arithmetic alone cannot show that the last day is complete. Clears with: data_through in the header.
- check_not_checkable: the check late-arriving data could not be run: no input of version 1 carries ingestion times. Clears with: ingestion times or an earlier export.
- check_not_checkable: the check definition or tracking change could not be run: the change log holds no such row that meets the windows; the log may be incomplete. Clears with: a definition_change or tracking_change row in the change log.
- check_not_checkable: the check players tie-out could not be run: the breakdown is not a count of players. Clears with: a players file and a matching breakdown.
- five_percent_unreachable: a 5% level needs 19 earlier changes and there are 12. Clears with: 19 earlier changes.
- relations_not_computed: a change log is given, but relations, the gate and product actions need an additive headline on 7-day windows. Clears with: none: relations, the gate and product actions need an additive headline on 7-day windows.
- log_coverage: The change log lists 6 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding. Clears with: none: a standing caveat.
- lifecycle_basis: lifecycle is not offered on this basis. Clears with: single-day windows or a weekly distinct headline.
- time_of_year: time of year was not assessed. Clears with: not assessed: no annual seasonality or holiday model.

## Provenance

- Analyst's IV Diagnose 0.1.0
- Analyst's IV 0.1.0
- Answers: none were asked (--no-model).
