# Analyst's IV diagnosis: Daily active players

- status: ok
- run: no model: the premise and the draft were not requested

## Inputs

- header_asof1130.md: text, 656 bytes, sha256 f3cccc891698e3a66bd0e3b12a01522bad6a00086c54933d6adfb4db130d2698
- breakdown.csv: csv, 13,064 bytes, sha256 1e01e41eff3da894f211dda10f93ea5581caf04b986e79f2dd64cdf4c1e1de51
- retention_no1129.csv: csv, 3,215 bytes, sha256 a524226dedba88be0b4adc9f109f7b08309eaab680216e2ab47f3cb4c07e40f4
- changelog.csv: csv, 428 bytes, sha256 336dca29b7580cd158e0a32f65eeb344fe97d69b2deed7cfe79cdc07929f5b1c

## Mapping

- header (source: `header_asof1130.md`)
  - metric: Daily active players
  - headline: breakdown
  - definition: distinct players with at least one session on a UTC calendar day, per day; weekly figure is the mean of the seven daily values
  - current: 2026-11-23..2026-11-29
  - base: 2026-11-16..2026-11-22
  - basis: week_over_week
  - aggregation: mean
  - as_of: 2026-11-30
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
- not used: `players.*` (no players file was read)
- premise: no brief

## Data checks

| check | state | reason | checkable with |
| --- | --- | --- | --- |
| window shape | passed |  |  |
| partial window | not_checkable | data_through is not given: date arithmetic alone cannot show that the last day is complete | data_through in the header |
| missing or duplicate rows | passed |  |  |
| parts sum to total | failed | the rows of platform do not add to the all row at D1 | a retention table whose segment rows add to its all row |
| late-arriving data | not_checkable | no input of version 1 carries ingestion times | ingestion times or an earlier export |
| definition or tracking change | not_checkable | the change log holds no such row that meets the windows; the log may be incomplete | a definition_change or tracking_change row in the change log |
| players tie-out | not_checkable | no players file was given | a players file and a matching breakdown |

2 passed, 1 failed, 4 not checkable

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
| Daily active players | current against base | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |

## Outside the usual range?

| metric | series | window | change % | earlier changes | smallest p | median % | min % | max % | position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Daily active players | all | current against base | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| Daily active players | all | base against the window before it | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| Daily active players | platform=Android | current against base | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| Daily active players | platform=iOS | current against base | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |

The median is that of all the changes, the current one included; min and max are those of the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check can give for exchangeable changes: it is not a false-alarm rate.

2 of 4 looks exceeded

## Where

marginal: the other dimensions are free to shift

| platform | base | current | change | own change % | contribution (x100 = pp) | share of change % | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iOS | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| Android | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |

residual: withheld (check failed: parts sum to total); values beyond the top: withheld (check failed: parts sum to total); shares withheld: withheld (check failed: parts sum to total)

marginal: the other dimensions are free to shift

| country | base | current | change | own change % | contribution (x100 = pp) | share of change % | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| ROW | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |

residual: withheld (check failed: parts sum to total); values beyond the top: withheld (check failed: parts sum to total); shares withheld: withheld (check failed: parts sum to total)

marginal: the other dimensions are free to shift

| cell | change | own change % | share of change % |
| --- | --- | --- | --- |
| platform=iOS;country=US | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| platform=iOS;country=ROW | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| platform=Android;country=ROW | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| platform=Android;country=US | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |

## Retention

D1 retention of installs, D1, current against base

| segment | cells | installs base | installs current | retained base | retained current | base % (Wilson) | current % (Wilson) | change (x100 = pp) | level % | segments add to all |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| platform=Android | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | n/a | n/a | n/a | n/a | n/a | n/a | no |
| platform=iOS | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | n/a | n/a | n/a | n/a | n/a | n/a | no |

definition: withheld (check failed: parts sum to total)
D7 is in the file and not declared in the header: listed, not compared

## Installs

| segment | installs base | installs current | change % | first day below base | days below base | installs onset |
| --- | --- | --- | --- | --- | --- | --- |
| all | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | n/a |
| platform=Android | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | n/a |
| platform=iOS | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | n/a |

In series of daily installs with no change at all (about 520 a day; 20,000 draws of an install process, seed 7):
- a first day below the base week (above for a rise) exists in 94% and is the first day of the window in 48%
- all 7 days are below in 4.4% and 6 or more in 14%
- an installs onset exists in 19%
A date alone is no finding: a sentence about it states the change and the days with it.

## What coincides

| event | date | kind | scope | name | onset | lag from start (days) | lag from end (days) | in window | scope moved | scope share % | overlaps | evidence level | chance count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ev1 | 2026-09-17 | release | platform=Android | Android 3.1: new character skins | withheld (check failed: parts sum to total) | n/a | n/a | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | n/a | withheld (check failed: parts sum to total) | no onset date |
| ev2 | 2026-10-08 | release | platform=iOS | iOS 3.2: performance fixes | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| ev3 | 2026-10-22..2026-11-02 | campaign | all | Halloween event | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| ev4 | 2026-11-17 | release | platform=Android | Android 3.5: seasonal event and store listing refresh | withheld (check failed: parts sum to total) | n/a | n/a | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | n/a | withheld (check failed: parts sum to total) | no onset date |
| ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |
| ev6 | 2026-11-26 | holiday | all | US Thanksgiving | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) | withheld (check failed: parts sum to total) |

The change log lists 6 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding.

ev1 Android 3.1 (release, scope platform=Android): gate.state closed at condition 1: a data check failed
  1 FAIL; parts sum to total failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 1: a data check failed)
  4 FAIL; the onset is not located
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not read

ev2 iOS 3.2 (release, scope platform=iOS): gate.state closed at condition 1: a data check failed
  1 FAIL; parts sum to total failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 1: a data check failed)
  4 FAIL; the onset is not located
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not read

ev3 Halloween event (campaign, scope all): gate.state closed at condition 1: a data check failed
  1 FAIL; parts sum to total failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 1: a data check failed)
  4 FAIL; the onset is not located
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          new_players_move_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not read

ev4 Android 3.5 (release, scope platform=Android): gate.state closed at condition 1: a data check failed
  1 FAIL; parts sum to total failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 1: a data check failed)
  4 FAIL; the onset is not located
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not read

ev5 iOS 3.4 (release, scope platform=iOS): gate.state closed at condition 1: a data check failed
  1 FAIL; parts sum to total failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 1: a data check failed)
  4 FAIL; the onset is not located
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not read

ev6 US Thanksgiving (holiday, scope all): gate.state closed: the cause kind holiday has no product test (9.1)
  1 FAIL; parts sum to total failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: the cause kind holiday has no product test (9.1))
  4 FAIL; the onset is not located
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not read

## Not shown

- check_failed: the check parts sum to total failed: the rows of platform do not add to the all row at D1. Clears with: the corrected input.
- check_not_checkable: the check partial window could not be run: data_through is not given: date arithmetic alone cannot show that the last day is complete. Clears with: data_through in the header.
- check_not_checkable: the check late-arriving data could not be run: no input of version 1 carries ingestion times. Clears with: ingestion times or an earlier export.
- check_not_checkable: the check definition or tracking change could not be run: the change log holds no such row that meets the windows; the log may be incomplete. Clears with: a definition_change or tracking_change row in the change log.
- check_not_checkable: the check players tie-out could not be run: no players file was given. Clears with: a players file and a matching breakdown.
- log_coverage: The change log lists 6 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding. Clears with: none: a standing caveat.
- contrast_not_comparable: ev1 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- contrast_not_comparable: ev2 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- contrast_not_comparable: ev3 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- contrast_not_comparable: ev4 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- contrast_not_comparable: ev5 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- contrast_not_comparable: ev6 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- segment_sum_failed: the rows of platform do not add to the all row. Clears with: a corrected export.
- time_of_year: time of year was not assessed. Clears with: not assessed: no annual seasonality or holiday model.

## Provenance

- Analyst's IV Diagnose 0.1.0
- Analyst's IV 0.1.0
- Answers: none were asked (--no-model).
