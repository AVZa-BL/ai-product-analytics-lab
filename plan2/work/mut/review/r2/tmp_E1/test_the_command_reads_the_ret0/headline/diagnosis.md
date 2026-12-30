# Analyst's IV diagnosis: D1 retention of installs

- status: ok
- run: no model: the premise and the draft were not requested

## Inputs

- header.md: text, 680 bytes, sha256 d0f062e26671b26e3130facba97255a50343dcbeb0f7f91bf182ea86335f0d0b
- retention.csv: csv, 3,453 bytes, sha256 01eb91d3c59953ec7bf87a0ed21e10502205047a819ef5df57f3e451981527bc
- changelog.csv: csv, 428 bytes, sha256 336dca29b7580cd158e0a32f65eeb344fe97d69b2deed7cfe79cdc07929f5b1c

## Mapping

- header (source: `header.md`)
  - metric: D1 retention of installs
  - headline: retention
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
- not used: `players.*` (no players file was read)
- premise: no brief

## Data checks

| check | state | reason | checkable with |
| --- | --- | --- | --- |
| window shape | passed |  |  |
| partial window | passed |  |  |
| missing or duplicate rows | passed |  |  |
| parts sum to total | passed |  |  |
| late-arriving data | not_checkable | no input of version 1 carries ingestion times | ingestion times or an earlier export |
| definition or tracking change | not_checkable | the change log holds no such row that meets the windows; the log may be incomplete | a definition_change or tracking_change row in the change log |
| players tie-out | not_checkable | no players file was given | a players file and a matching breakdown |

4 passed, 0 failed, 3 not checkable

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
| D1 retention of installs, D1 | current against base | 37.50 | 35.41 | -0.020846 |

## Outside the usual range?

| metric | series | window | change (x100 = pp) | earlier changes | smallest p | median (x100 = pp) | min (x100 = pp) | max (x100 = pp) | position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D1 retention of installs, D1 | all | current against base | -0.020846 | 0 | 1.0000 | -0.020846 | n/a | n/a | cannot_be_judged |

The median is that of all the changes, the current one included; min and max are those of the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check can give for exchangeable changes: it is not a false-alarm rate.

1 of 3 looks exceeded

## Where

D1 retention of installs, D1
marginal: the other dimensions are free to shift

| platform | numerator base | numerator current | denominator base | denominator current | denominator change | denominator change % | rate base % | rate current % | rate change (x100 = pp) | rate term (x100 = pp) | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iOS | 1762 | 922 | 3974 | 2011 | -1963 | -49.40 | 44.34 | 45.85 | 0.015096 | 0.008101 | 61.7 | 45.6 | 1 |
| Android | 652 | 640 | 2464 | 2400 | -64 | -2.60 | 26.46 | 26.67 | 0.002056 | 0.000953 | 38.3 | 54.4 | 2 |

rate effect (x100 = pp): 0.009053; mix effect (x100 = pp): -0.029900; reversal: yes; entry and exit: none; values beyond the top: 0

the overall rate moves against the rate of every segment: read the splits as marginal

## Retention

D1 retention of installs, D1, current against base

| segment | cells | installs base | installs current | retained base | retained current | base % (Wilson) | current % (Wilson) | change (x100 = pp) | level % | segments add to all |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | observable | 6438 | 4411 | 2414 | 1562 | 36.32 to 38.69 | 34.01 to 36.83 | -0.039204 to -0.002390 | 95.0 | n/a |
| platform=Android | observable | 2464 | 2400 | 652 | 640 | 24.52 to 28.50 | 24.69 to 28.74 | -0.026312 to 0.030447 | 97.5 | yes |
| platform=iOS | observable | 3974 | 2011 | 1762 | 922 | 42.58 to 46.11 | 43.37 to 48.35 | -0.015362 to 0.045641 | 97.5 | yes |

definition: kind on; return_event any session; anchor_event install; denominator all_installs; window_model calendar; lag_days 0
D7 is in the file and not declared in the header: listed, not compared

## Installs

| segment | installs base | installs current | change % | first day below base | days below base | installs onset |
| --- | --- | --- | --- | --- | --- | --- |
| all | 6438 | 4411 | -31.48 | 2026-11-23 | 7 | n/a |
| platform=Android | 2464 | 2400 | -2.60 | 2026-11-24 | 3 | n/a |
| platform=iOS | 3974 | 2011 | -49.40 | 2026-11-23 | 7 | n/a |

In series of daily installs with no change at all (about 520 a day; 20,000 draws of an install process, seed 7):
- a first day below the base week (above for a rise) exists in 94% and is the first day of the window in 48%
- all 7 days are below in 4.4% and 6 or more in 14%
- an installs onset exists in 19%
A date alone is no finding: a sentence about it states the change and the days with it.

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
  1 pass; not checkable, to be named: late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min 1.0000 (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev2 iOS 3.2 (release, scope platform=iOS): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min 1.0000 (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev3 Halloween event (campaign, scope all): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min 1.0000 (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          new_players_move_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev4 Android 3.5 (release, scope platform=Android): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min 1.0000 (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev5 iOS 3.4 (release, scope platform=iOS): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min 1.0000 (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev6 US Thanksgiving (holiday, scope all): gate.state closed: relations are computed for additive headlines
  1 pass; not checkable, to be named: late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min 1.0000 (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: relations are computed for additive headlines)
  4 FAIL; not read (closed: relations are computed for additive headlines)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

## Not shown

- check_not_checkable: the check late-arriving data could not be run: no input of version 1 carries ingestion times. Clears with: ingestion times or an earlier export.
- check_not_checkable: the check definition or tracking change could not be run: the change log holds no such row that meets the windows; the log may be incomplete. Clears with: a definition_change or tracking_change row in the change log.
- check_not_checkable: the check players tie-out could not be run: no players file was given. Clears with: a players file and a matching breakdown.
- history_short: the headline has 0 earlier changes; fewer than 4 cannot be judged: history too short. Clears with: more earlier periods.
- five_percent_unreachable: a 5% level needs 19 earlier changes and there are 0. Clears with: 19 earlier changes.
- reversal: platform at D1: the overall rate moves against the rate of every segment: read the splits as marginal. Clears with: none: a reading rule, the splits are marginal.
- relations_not_computed: a change log is given, but relations, the gate and product actions need an additive headline on 7-day windows. Clears with: none: relations, the gate and product actions need an additive headline on 7-day windows.
- log_coverage: The change log lists 6 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding. Clears with: none: a standing caveat.
- time_of_year: time of year was not assessed. Clears with: not assessed: no annual seasonality or holiday model.
- retention_no_history: the retention range cannot be judged: fewer than 6 observable windows. Clears with: earlier cohorts at the declared age.

## Provenance

- Analyst's IV Diagnose 0.1.0
- Analyst's IV 0.1.0
- Answers: none were asked (--no-model).
