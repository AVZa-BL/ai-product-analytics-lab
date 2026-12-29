# Analyst's IV diagnosis: Daily active players

- status: ok
- run: no model: the premise and the draft were not requested

## Inputs

- header.md: text, 656 bytes, sha256 47c6f315eb9be02f48f7b9d360bf47105204e80207c564ccb4e98783aeb16856
- brief.md: text, 382 bytes, sha256 46f029de921a8c62fc8c150bf71043b5738381987b972f6b0cdc9ae1d53fca10
- breakdown.csv: csv, 13,064 bytes, sha256 1e01e41eff3da894f211dda10f93ea5581caf04b986e79f2dd64cdf4c1e1de51
- hole.csv: csv, 5,117 bytes, sha256 0298c9f211d882906ea67377db9d4a52926f81d170f870fd86070899d1203923
- changelog.csv: csv, 480 bytes, sha256 f10b5659721b7bec20075e6e0371483b356fabd5234a8f7194116895b2699402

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
| Daily active players | current against base | 5688.7 | 5234.4 | -454.3 | -7.99 |

| metric | window | base % | current % | change (x100 = pp) |
| --- | --- | --- | --- | --- |
| D1 retention of installs, D1 | current against base | 37.50 | 35.41 | -0.020846 |

## Outside the usual range?

| metric | series | window | change % | earlier changes | smallest p | median % | min % | max % | position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Daily active players | all | current against base | -7.99 | 12 | 0.0769 | 0.49 | -1.95 | 2.36 | beyond_all |
| Daily active players | all | base against the window before it | 0.14 | 11 | 0.0833 | 0.86 | -1.95 | 2.36 | within |
| Daily active players | platform=Android | current against base | 2.08 | 12 | 0.0769 | 0.30 | -3.47 | 4.31 | within |
| Daily active players | platform=iOS | current against base | -12.07 | 12 | 0.0769 | 0.58 | -1.67 | 3.19 | beyond_all |

| metric | series | window | change (x100 = pp) | earlier changes | smallest p | median (x100 = pp) | min (x100 = pp) | max (x100 = pp) | position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D1 retention of installs, D1 | all | current against base | -0.020846 | 3 | 0.2500 | -0.000533 | -0.005793 | 0.005621 | cannot_be_judged |

The median is that of all the changes, the current one included; min and max are those of the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check can give for exchangeable changes: it is not a false-alarm rate.

- onset of the total: 2026-11-25; onset days: 5
- onset of Android: none
- onset of iOS: 2026-11-23; onset days: 7

In series with no change at all (98 days of independent daily values with 3% noise, or of a level that walks 1% a day under the same noise; 1,000,000 series each) an onset exists in the shares below, the first of each pair for independent values and the second for the walking level:
- a fall fixed in advance: 20.0% and 23.8%
- a series of a change-log scope, in the direction of its change: 26.3% and 37.7%
- a change beyond all 12 earlier changes: 38.7% and 62.1%, more with more earlier changes (34% and 45% with 4, 41% and 72% with 25, 44% and 78% with 51); this run has 12

An onset is a timing aid, never a test.

4 of 9 looks exceeded

## Where

marginal: the other dimensions are free to shift

| platform | base | current | change | own change % | contribution (x100 = pp) | share of change % | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iOS | 4048.1 | 3559.7 | -488.4 | -12.07 | -0.085859 | 107.5 | 71.2 | 68.0 | 1 |
| Android | 1640.6 | 1674.7 | 34.1 | 2.08 | 0.006002 | withheld (share floor) | 28.8 | 32.0 | 2 |

residual: 0.0; values beyond the top: 0; shares withheld: no

marginal: the other dimensions are free to shift

| country | base | current | change | own change % | contribution (x100 = pp) | share of change % | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US | 2899.0 | 2615.1 | -283.9 | -9.79 | -0.049898 | 62.5 | 51.0 | 50.0 | 1 |
| ROW | 2789.7 | 2619.3 | -170.4 | -6.11 | -0.029959 | 37.5 | 49.0 | 50.0 | 2 |

residual: 0.0; values beyond the top: 0; shares withheld: no

marginal: the other dimensions are free to shift

| cell | change | own change % | share of change % |
| --- | --- | --- | --- |
| platform=iOS;country=US | -289.0 | -11.54 | 63.6 |
| platform=iOS;country=ROW | -199.4 | -12.91 | 43.9 |
| platform=Android;country=ROW | 29.0 | 2.33 | withheld (share floor) |
| platform=Android;country=US | 5.1 | 1.30 | withheld (share floor) |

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

D1 retention of installs, D1, base against the window before it

| segment | cells | installs base | installs current | retained base | retained current | base % (Wilson) | current % (Wilson) | change (x100 = pp) | level % | segments add to all |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | observable | 6582 | 6438 | 2431 | 2414 | 35.78 to 38.11 | 36.32 to 38.69 | -0.010982 to 0.022223 | 95.0 | n/a |
| platform=Android | observable | 2311 | 2464 | 633 | 652 | 25.36 to 29.52 | 24.52 to 28.50 | -0.038100 to 0.019460 | 97.5 | yes |
| platform=iOS | observable | 4271 | 3974 | 1798 | 1762 | 40.41 to 43.80 | 42.58 to 46.11 | -0.002064 to 0.046845 | 97.5 | yes |

definition: kind on; return_event any session; anchor_event install; denominator all_installs; window_model calendar; lag_days 0

| event | scope | age | before % | from % | change (x100 = pp) | interval (x100 = pp) | level % | days each side |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ev4 | platform=Android | D1 | 28.10 | 26.38 | -0.017171 | -0.042337 to 0.007980 | 95.0 | 7 |
| ev5 | platform=iOS | D1 | 42.65 | 45.57 | 0.029156 | 0.005974 to 0.052331 | 95.0 | 7 |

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
| ev1 | 2026-09-17 | release | platform=Android | Android 3.1: new character skins | none | n/a | n/a | no | no | withheld | n/a | 0 | no onset date |
| ev2 | 2026-10-08 | release | platform=iOS | iOS 3.2: performance fixes | 2026-11-23 | 46 | 46 | no | yes | 107.5 | 3 | 0 | 12 of 14 days had 2 or more listed events in the 14 days up to them |
| ev3 | 2026-10-22..2026-11-02 | campaign | all | Halloween event | 2026-11-25 | 34 | 23 | no | yes | 100.0 | 3 | 0 | 12 of 14 days had 2 or more listed events in the 14 days up to them |
| ev4 | 2026-11-17 | release | platform=Android | Android 3.5: seasonal event and store listing refresh | none | n/a | n/a | no | no | withheld | n/a | 0 | no onset date |
| ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update | 2026-11-23 | 4 | 4 | yes | yes | 107.5 | 2 | 1 | 12 of 14 days had 2 or more listed events in the 14 days up to them |
| ev6 | 2026-11-26 | holiday | all | US Thanksgiving | 2026-11-25 | -1 | -1 | no | yes | 100.0 | 2 | 0 | 12 of 14 days had 2 or more listed events in the 14 days up to them |
| ev7 | 2026-11-02 | release | all | Global 3.6: new store page | 2026-11-25 | 23 | 23 | no | yes | 100.0 | 3 | 0 | 12 of 14 days had 2 or more listed events in the 14 days up to them |

The change log lists 7 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding.

ev1 Android 3.1 (release, scope platform=Android): gate.state closed at condition 3: the scope did not move with the net change
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 FAIL; scope_moved no
  4 FAIL; the onset is not located
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the retention contrast has too few comparable cohort days)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (installs changed by less than the move floor), which does not discharge it;
          needs an investigate sentence for platform=Android with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev2 iOS 3.2 (release, scope platform=iOS): gate.state closed at condition 4: the event does not precede the onset within 14 days
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 pass; scope_moved yes: 107.5% of the net change against 71.2% of the base
  4 FAIL; the event does not precede the onset within 14 days
  5 sentence; 3 other events within 14 days of the onset, 2 in its scope, the log may be incomplete, the installs statement; coverage caveat printed
  6 pass; segment_holds_movement same sign, size not read (predicted by any cause confined to platform=iOS);
          rate_moves_with_movement cannot_say (the retention contrast has too few comparable cohort days)
  7 order; rival acquisition: new_players_move_with_movement fits (iOS installs -49.40%, below the base week on 7 of 7 days, first on 2026-11-23);
          needs an investigate sentence for platform=iOS with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev3 Halloween event (campaign, scope all): gate.state closed: the campaign has no product test (9.1)
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 pass; scope_moved yes: 100.0% of the net change against 100.0% of the base
  4 FAIL; the event does not precede the onset within 14 days
  5 sentence; 3 other events within 14 days of the onset, 3 in its scope, the log may be incomplete, the installs statement; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          new_players_move_with_movement fits (all installs -31.48%, below the base week on 7 of 7 days, first on 2026-11-23)
  7 order; rival acquisition: new_players_move_with_movement fits (all installs -31.48%, below the base week on 7 of 7 days, first on 2026-11-23);
          needs an investigate sentence for all with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report;
          rival ev4 (release_content): rate_moves_with_movement cannot_say (the retention contrast does not exclude zero), which does not discharge it;
          needs an investigate sentence for all with read_source release_notes or sdk_changelog earlier in the report;
          rival ev5 (release_content): rate_moves_with_movement does_not_fit (iOS cohorts 2026-11-19..2026-11-25: 45.57% against 42.65% in the 7 days before, +2.92 pp, 95% interval +0.60 to +5.23 pp)

ev4 Android 3.5 (release, scope platform=Android): gate.state closed at condition 3: the scope did not move with the net change
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 FAIL; scope_moved no
  4 FAIL; the onset is not located
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the retention contrast does not exclude zero)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (installs changed by less than the move floor), which does not discharge it;
          needs an investigate sentence for platform=Android with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev5 iOS 3.4 (release, scope platform=iOS): gate.state closed at condition 6: rate_moves_with_movement does_not_fit
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 pass; scope_moved yes: 107.5% of the net change against 71.2% of the base
  4 pass; onset 2026-11-23, lag 4 days, in the window
  5 sentence; 2 other events within 14 days of the onset, 1 in its scope, the log may be incomplete, the installs statement; coverage caveat printed
  6 FAIL; rate_moves_with_movement does_not_fit (iOS cohorts 2026-11-19..2026-11-25: 45.57% against 42.65% in the 7 days before, +2.92 pp, 95% interval +0.60 to +5.23 pp)
  7 order; rival acquisition: new_players_move_with_movement fits (iOS installs -49.40%, below the base week on 7 of 7 days, first on 2026-11-23);
          needs an investigate sentence for platform=iOS with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev6 US Thanksgiving (holiday, scope all): gate.state closed: the cause kind holiday has no product test (9.1)
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 pass; scope_moved yes: 100.0% of the net change against 100.0% of the base
  4 FAIL; the event does not precede the onset within 14 days
  5 sentence; 2 other events within 14 days of the onset, 2 in its scope, the log may be incomplete, the installs statement; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: new_players_move_with_movement fits (all installs -31.48%, below the base week on 7 of 7 days, first on 2026-11-23);
          needs an investigate sentence for all with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report;
          rival ev4 (release_content): rate_moves_with_movement cannot_say (the retention contrast does not exclude zero), which does not discharge it;
          needs an investigate sentence for all with read_source release_notes or sdk_changelog earlier in the report;
          rival ev5 (release_content): rate_moves_with_movement does_not_fit (iOS cohorts 2026-11-19..2026-11-25: 45.57% against 42.65% in the 7 days before, +2.92 pp, 95% interval +0.60 to +5.23 pp)

ev7 Global 3.6 (release, scope all): gate.state closed at condition 4: the event does not precede the onset within 14 days
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 pass; scope_moved yes: 100.0% of the net change against 100.0% of the base
  4 FAIL; the event does not precede the onset within 14 days
  5 sentence; 3 other events within 14 days of the onset, 3 in its scope, the log may be incomplete, the installs statement; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the retention contrast has too few comparable cohort days)
  7 order; rival acquisition: new_players_move_with_movement fits (all installs -31.48%, below the base week on 7 of 7 days, first on 2026-11-23);
          needs an investigate sentence for all with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

## Not shown

- check_not_checkable: the check partial window could not be run: data_through is not given: date arithmetic alone cannot show that the last day is complete. Clears with: data_through in the header.
- check_not_checkable: the check late-arriving data could not be run: no input of version 1 carries ingestion times. Clears with: ingestion times or an earlier export.
- check_not_checkable: the check definition or tracking change could not be run: the change log holds no such row that meets the windows; the log may be incomplete. Clears with: a definition_change or tracking_change row in the change log.
- check_not_checkable: the check players tie-out could not be run: no players file was given. Clears with: a players file and a matching breakdown.
- five_percent_unreachable: a 5% level needs 19 earlier changes and there are 12. Clears with: 19 earlier changes.
- reversal: platform at D1: the overall rate moves against the rate of every segment: read the splits as marginal. Clears with: none: a reading rule, the splits are marginal.
- log_coverage: The change log lists 7 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding. Clears with: none: a standing caveat.
- overlaps: ev2 has 3 other events within 14 days of the onset, 2 in its scope. Clears with: none: the log's own completeness.
- overlaps: ev3 has 3 other events within 14 days of the onset, 3 in its scope. Clears with: none: the log's own completeness.
- overlaps: ev5 has 2 other events within 14 days of the onset, 1 in its scope. Clears with: none: the log's own completeness.
- overlaps: ev6 has 2 other events within 14 days of the onset, 2 in its scope. Clears with: none: the log's own completeness.
- overlaps: ev7 has 3 other events within 14 days of the onset, 3 in its scope. Clears with: none: the log's own completeness.
- contrast_not_comparable: ev1 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- contrast_not_comparable: ev2 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- contrast_not_comparable: ev3 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- contrast_not_comparable: ev6 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- contrast_not_comparable: ev7 has no retention contrast: fewer than 7 comparable cohort days a side. Clears with: retention cohorts for 7 days before and 7 days from the event's start, whole weeks.
- time_of_year: time of year was not assessed. Clears with: not assessed: no annual seasonality or holiday model.
- retention_no_history: the retention range cannot be judged: fewer than 6 observable windows. Clears with: earlier cohorts at the declared age.

## Provenance

- Analyst's IV Diagnose 0.1.0
- Analyst's IV 0.1.0
- Answers: none were asked (--no-model).
