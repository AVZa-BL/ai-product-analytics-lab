# Analyst's IV diagnosis: Daily active players

- status: ok
- run: replayed from hand-written answers

## Inputs

- header.md: text, 656 bytes, sha256 47c6f315eb9be02f48f7b9d360bf47105204e80207c564ccb4e98783aeb16856
- brief.md: text, 382 bytes, sha256 46f029de921a8c62fc8c150bf71043b5738381987b972f6b0cdc9ae1d53fca10
- breakdown.csv: csv, 13,064 bytes, sha256 1e01e41eff3da894f211dda10f93ea5581caf04b986e79f2dd64cdf4c1e1de51
- changelog.csv: csv, 428 bytes, sha256 336dca29b7580cd158e0a32f65eeb344fe97d69b2deed7cfe79cdc07929f5b1c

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
- closed sets
  - sections: premise, what_moved, range, where, coincides, reasons, conclusions, recommendations
  - metrics: Daily active players
  - segments: all, platform=iOS, platform=Android, country=US, country=ROW, platform=iOS;country=US, platform=iOS;country=ROW, platform=Android;country=ROW, platform=Android;country=US
  - events: ev1, ev2, ev3, ev4, ev5 (offered), ev6
  - ages: none
  - split_by: platform, country
  - read_source: acquisition_calendar, marketing_calendar, holiday_calendar, release_notes, sdk_changelog, store_listing_history, incident_log, tracking_plan, experiment_readout
  - instrumentation_audit: sdk_changelog, server_logs, tracking_plan
  - actions: provide_data, investigate, run_check, product_action
  - expect: relation inside_range, outside_range; within_days 7, 14, 28; share_percent 5, 10, 20; duration_weeks 1, 2, 4
- not used: `retention.*` (no retention table was read)
- not used: `players.*` (no players file was read)
- premise: read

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

## Premise

- named cause: "the new tutorial that shipped in iOS 3.4 caused it"; resolved event: ev5 (iOS 3.4); fits: segment_holds_movement same sign, size not read (predicted by any cause confined to platform=iOS); rate_moves_with_movement cannot_say (retention was not read)

- S1 (describes, all): The brief says "fell 8% week over week"; the computed change is -7.99%, which agrees with the brief's 8% at its rounding.
  - E2 [parsed] Daily active players (DAU) fell 8% week over week: the dashboard shows the week of 2026-11-23 to 2026-11-29 against the week of 2026-11-16 to 2026-11-22. iOS looks worst. We think the new tutorial that shipped in iOS 3.4 caused it: players hit it on first launch and leave. D1 retention also looks do...
  - E162 [computed] size agrees: yes: the brief's 8% and the computed -7.99% agree at the brief's rounding
  - E64 [computed] Daily active players, current against base, change pct (percent): -7.99
- S2 (describes, platform=iOS): The brief says "iOS looks worst"; iOS ranks 1 among the platforms by the size of its change.
  - E2 [parsed] Daily active players (DAU) fell 8% week over week: the dashboard shows the week of 2026-11-23 to 2026-11-29 against the week of 2026-11-16 to 2026-11-22. iOS looks worst. We think the new tutorial that shipped in iOS 3.4 caused it: players hit it on first launch and leave. D1 retention also looks do...
  - E76 [computed] Daily active players, platform=iOS, current against base, rank (number): 1
- S3 (describes, all): The brief says "the new tutorial that shipped in iOS 3.4 caused it"; this report treats that as a hypothesis, not a finding.
  - E2 [parsed] Daily active players (DAU) fell 8% week over week: the dashboard shows the week of 2026-11-23 to 2026-11-29 against the week of 2026-11-16 to 2026-11-22. iOS looks worst. We think the new tutorial that shipped in iOS 3.4 caused it: players hit it on first launch and leave. D1 retention also looks do...
  - E165 [computed] cause event: ev5

## What moved

| metric | window | base | current | change | change % |
| --- | --- | --- | --- | --- | --- |
| Daily active players | current against base | 5688.7 | 5234.4 | -454.3 | -7.99 |

- S4 (describes, all): Daily active players fell 7.99% from 5,688.7 to 5,234.4.
  - E64 [computed] Daily active players, current against base, change pct (percent): -7.99
  - E61 [computed] Daily active players, current against base, base (number): 5688.7
  - E62 [computed] Daily active players, current against base, current (number): 5234.4

## Outside the usual range?

| metric | series | window | change % | earlier changes | smallest p | median % | min % | max % | position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Daily active players | all | current against base | -7.99 | 12 | 0.0769 | 0.49 | -1.95 | 2.36 | beyond_all |
| Daily active players | all | base against the window before it | 0.14 | 11 | 0.0833 | 0.86 | -1.95 | 2.36 | within |
| Daily active players | platform=Android | current against base | 2.08 | 12 | 0.0769 | 0.30 | -3.47 | 4.31 | within |
| Daily active players | platform=iOS | current against base | -12.07 | 12 | 0.0769 | 0.58 | -1.67 | 3.19 | beyond_all |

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

- S5 (describes, all): The change of -7.99% is larger than all 12 earlier changes, measured from the median of the 12 and this change, 0.49%; the smallest p this check can give with 12 earlier changes is 0.0769.
  - E119 [computed] Daily active players, current against base, current (percent): -7.99
  - E120 [computed] Daily active players, current against base, n (number): 12
  - E123 [computed] Daily active players, current against base, median (percent): 0.49
  - E121 [computed] Daily active players, current against base, p min (number): 0.0769
  - E156 [computed] m (number): 4
- S6 (describes, all): The change of the base window, 0.14%, is within the range of the 11 earlier changes; the smallest p this check can give with 11 earlier changes is 0.0833.
  - E129 [computed] Daily active players, base against the window before it, current (percent): 0.14
  - E130 [computed] Daily active players, base against the window before it, n (number): 11
  - E131 [computed] Daily active players, base against the window before it, p min (number): 0.0833
  - E156 [computed] m (number): 4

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

- S7 (describes, platform=iOS): iOS fell 12.07%.
  - E71 [computed] Daily active players, platform=iOS, current against base, own change pct (percent): -12.07
- S8 (accounts, platform=iOS): iOS accounts for -8.59 pp of the -7.99% change.
  - E72 [computed] Daily active players, platform=iOS, current against base, contribution pp (percentage points): -0.085859
  - E73 [computed] Daily active players, platform=iOS, current against base, share of change (percent): 107.5
  - E64 [computed] Daily active players, current against base, change pct (percent): -7.99
- S9 (describes, platform=iOS;country=US): iOS fell 11.54% in the US.
  - E108 [computed] Daily active players, platform=iOS;country=US, current against base, (crossed), own change pct (percent): -11.54
- S10 (accounts, platform=iOS): The fall is concentrated in iOS, which holds 107.5% of the net change.
  - E73 [computed] Daily active players, platform=iOS, current against base, share of change (percent): 107.5
  - E74 [computed] Daily active players, platform=iOS, current against base, share base (percent): 71.2
- S11 (describes, platform=iOS): iOS is the only platform that fell.
  - E71 [computed] Daily active players, platform=iOS, current against base, own change pct (percent): -12.07
  - E80 [computed] Daily active players, platform=Android, current against base, own change pct (percent): 2.08

## What coincides

| event | date | kind | scope | name | onset | lag from start (days) | lag from end (days) | in window | scope moved | scope share % | overlaps | evidence level | chance count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ev1 | 2026-09-17 | release | platform=Android | Android 3.1: new character skins | none | n/a | n/a | no | no | withheld | n/a | 0 | no onset date |
| ev2 | 2026-10-08 | release | platform=iOS | iOS 3.2: performance fixes | 2026-11-23 | 46 | 46 | no | yes | 107.5 | 3 | 0 | 11 of 14 days had 2 or more listed events in the 14 days up to them |
| ev3 | 2026-10-22..2026-11-02 | campaign | all | Halloween event | 2026-11-25 | 34 | 23 | no | yes | 100.0 | 3 | 0 | 11 of 14 days had 2 or more listed events in the 14 days up to them |
| ev4 | 2026-11-17 | release | platform=Android | Android 3.5: seasonal event and store listing refresh | none | n/a | n/a | no | no | withheld | n/a | 0 | no onset date |
| ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update | 2026-11-23 | 4 | 4 | yes | yes | 107.5 | 2 | 1 | 11 of 14 days had 2 or more listed events in the 14 days up to them |
| ev6 | 2026-11-26 | holiday | all | US Thanksgiving | 2026-11-25 | -1 | -1 | no | yes | 100.0 | 2 | 0 | 11 of 14 days had 2 or more listed events in the 14 days up to them |

The change log lists 6 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding.

ev1 Android 3.1 (release, scope platform=Android): gate.state closed at condition 3: the scope did not move with the net change
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 FAIL; scope_moved no
  4 FAIL; the onset is not located
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (retention was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for platform=Android with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev2 iOS 3.2 (release, scope platform=iOS): gate.state closed at condition 4: the event does not precede the onset within 14 days
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 pass; scope_moved yes: 107.5% of the net change against 71.2% of the base
  4 FAIL; the event does not precede the onset within 14 days
  5 sentence; 3 other events within 14 days of the onset, 2 in its scope, the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement same sign, size not read (predicted by any cause confined to platform=iOS);
          rate_moves_with_movement cannot_say (retention was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for platform=iOS with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev3 Halloween event (campaign, scope all): gate.state closed at condition 4: the event does not precede the onset within 14 days
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 pass; scope_moved yes: 100.0% of the net change against 100.0% of the base
  4 FAIL; the event does not precede the onset within 14 days
  5 sentence; 3 other events within 14 days of the onset, 3 in its scope, the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          new_players_move_with_movement cannot_say (new players were not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for all with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report;
          rival ev4 (release_content): rate_moves_with_movement cannot_say (retention was not read), which does not discharge it;
          needs an investigate sentence for all with read_source release_notes or sdk_changelog earlier in the report;
          rival ev5 (release_content): rate_moves_with_movement cannot_say (retention was not read), which does not discharge it;
          needs an investigate sentence for all with read_source release_notes or sdk_changelog earlier in the report

ev4 Android 3.5 (release, scope platform=Android): gate.state closed at condition 3: the scope did not move with the net change
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 FAIL; scope_moved no
  4 FAIL; the onset is not located
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (retention was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for platform=Android with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev5 iOS 3.4 (release, scope platform=iOS): gate.state open; a product action only after condition 7 is met
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 pass; scope_moved yes: 107.5% of the net change against 71.2% of the base
  4 pass; onset 2026-11-23, lag 4 days, in the window
  5 sentence; 2 other events within 14 days of the onset, 1 in its scope, the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement same sign, size not read (predicted by any cause confined to platform=iOS);
          rate_moves_with_movement cannot_say (retention was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for platform=iOS with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev6 US Thanksgiving (holiday, scope all): gate.state closed: the cause kind holiday has no product test (9.1)
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change, players tie-out
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 pass; scope_moved yes: 100.0% of the net change against 100.0% of the base
  4 FAIL; the event does not precede the onset within 14 days
  5 sentence; 2 other events within 14 days of the onset, 2 in its scope, the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for all with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report;
          rival ev4 (release_content): rate_moves_with_movement cannot_say (retention was not read), which does not discharge it;
          needs an investigate sentence for all with read_source release_notes or sdk_changelog earlier in the report;
          rival ev5 (release_content): rate_moves_with_movement cannot_say (retention was not read), which does not discharge it;
          needs an investigate sentence for all with read_source release_notes or sdk_changelog earlier in the report

## Conclusions

- S12 (describes, all): Daily active players changed by -7.99% week over week.
  - E64 [computed] Daily active players, current against base, change pct (percent): -7.99

## Recommendations

- S13 (describes, all): A 5% level needs 19 earlier changes and there are 12.
  - E23 [computed] p_reference, value (percent): 5.0
  - E122 [computed] Daily active players, current against base, five percent n (number): 19
  - E120 [computed] Daily active players, current against base, n (number): 12
- S14 (describes, country=US): Split the change by country: the US fell 9.79%.
  - E92 [computed] Daily active players, country=US, current against base, own change pct (percent): -9.79

## Not shown

- check_not_checkable: the check partial window could not be run: data_through is not given: date arithmetic alone cannot show that the last day is complete. Clears with: data_through in the header.
- check_not_checkable: the check late-arriving data could not be run: no input of version 1 carries ingestion times. Clears with: ingestion times or an earlier export.
- check_not_checkable: the check definition or tracking change could not be run: the change log holds no such row that meets the windows; the log may be incomplete. Clears with: a definition_change or tracking_change row in the change log.
- check_not_checkable: the check players tie-out could not be run: no players file was given. Clears with: a players file and a matching breakdown.
- five_percent_unreachable: a 5% level needs 19 earlier changes and there are 12. Clears with: 19 earlier changes.
- log_coverage: The change log lists 6 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding. Clears with: none: a standing caveat.
- overlaps: ev2 has 3 other events within 14 days of the onset, 2 in its scope. Clears with: none: the log's own completeness.
- overlaps: ev3 has 3 other events within 14 days of the onset, 3 in its scope. Clears with: none: the log's own completeness.
- overlaps: ev5 has 2 other events within 14 days of the onset, 1 in its scope. Clears with: none: the log's own completeness.
- overlaps: ev6 has 2 other events within 14 days of the onset, 2 in its scope. Clears with: none: the log's own completeness.
- new_players_not_read: new players were not read: the prediction new_players_move_with_movement is cannot_say. Clears with: a retention table (any cohort grain), or a players file on single-day windows.
- time_of_year: time of year was not assessed. Clears with: not assessed: no annual seasonality or holiday model.

## Provenance

- Analyst's IV Diagnose 0.1.0
- Analyst's IV 0.1.0
- Answers: replayed from hand-written replay files; no model was called.

Model calls:

- mapping attempt 1: no problems
- draft attempt 1: no problems
