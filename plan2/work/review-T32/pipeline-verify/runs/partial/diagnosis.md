# Analyst's IV diagnosis: Daily active players

- status: ok
- run: no model: the premise and the draft were not requested

## Inputs

- header.md: text, 630 bytes, sha256 b41f9f9436f84b90e5ffcd2fa28598b425c1b37856e0e723d5ba28abc3b90d40
- breakdown.csv: csv, 13,064 bytes, sha256 1e01e41eff3da894f211dda10f93ea5581caf04b986e79f2dd64cdf4c1e1de51
- changelog.csv: csv, 428 bytes, sha256 336dca29b7580cd158e0a32f65eeb344fe97d69b2deed7cfe79cdc07929f5b1c
- players.csv: csv, 3,486,896 bytes, sha256 6903a48596976905f804d72925fcf64f38efdb89ae8d04becc31e7efeec7ca07

## Mapping

- header (source: `header.md`)
  - metric: Daily active players
  - headline: breakdown
  - definition: distinct players with at least one session on a UTC calendar day, per day; weekly figure is the mean of the seven daily values
  - current: 2026-11-29
  - base: 2026-11-22
  - basis: day_vs_week_earlier
  - aggregation: sum
  - as_of: 2026-12-01
  - data_through: 2026-11-29 14:00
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
- windows: current 2026-11-29; base 2026-11-22; the window before it 2026-11-15
- basis: day_vs_week_earlier (a day against the same weekday a week earlier)
- not used: `retention.*` (no retention table was read)
- premise: no brief

## Data checks

| check | state | reason | checkable with |
| --- | --- | --- | --- |
| window shape | passed |  |  |
| partial window | failed | data_through 2026-11-29 14:00 is before the end of the last day 2026-11-29 | data_through in the header |
| missing or duplicate rows | passed |  |  |
| parts sum to total | passed |  |  |
| late-arriving data | not_checkable | no input of version 1 carries ingestion times | ingestion times or an earlier export |
| definition or tracking change | not_checkable | the change log holds no such row that meets the windows; the log may be incomplete | a definition_change or tracking_change row in the change log |
| players tie-out | passed |  |  |

4 passed, 1 failed, 2 not checkable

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
| Daily active players | current against base | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |

## Outside the usual range?

| metric | series | window | change % | earlier changes | smallest p | median % | min % | max % | position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Daily active players | all | current against base | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |
| Daily active players | all | base against the window before it | -0.33 | 11 | 0.0833 | 1.39 | -4.27 | 3.89 | within |
| Daily active players | platform=Android | current against base | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |
| Daily active players | platform=iOS | current against base | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |

The median is that of all the changes, the current one included; min and max are those of the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check can give for exchangeable changes: it is not a false-alarm rate.

2 of 4 looks exceeded

## Where

marginal: the other dimensions are free to shift

| platform | base | current | change | own change % | contribution (x100 = pp) | share of change % | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iOS | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |
| Android | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |

residual: withheld (check failed: partial window); values beyond the top: withheld (check failed: partial window); shares withheld: withheld (check failed: partial window)

marginal: the other dimensions are free to shift

| country | base | current | change | own change % | contribution (x100 = pp) | share of change % | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |
| ROW | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |

residual: withheld (check failed: partial window); values beyond the top: withheld (check failed: partial window); shares withheld: withheld (check failed: partial window)

marginal: the other dimensions are free to shift

| cell | change | own change % | share of change % |
| --- | --- | --- | --- |
| platform=iOS;country=US | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |
| platform=iOS;country=ROW | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |
| platform=Android;country=US | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |
| platform=Android;country=ROW | withheld (check failed: partial window) | withheld (check failed: partial window) | withheld (check failed: partial window) |

## Lifecycle

| statistic | current against base | base against the window before it |
| --- | --- | --- |
| active before | withheld (check failed: partial window) | 6017 |
| active after | withheld (check failed: partial window) | 5997 |
| change | withheld (check failed: partial window) | -20 |
| new | withheld (check failed: partial window) | 965 |
| new previous | withheld (check failed: partial window) | n/a |
| new vs previous | withheld (check failed: partial window) | n/a |
| retained | withheld (check failed: partial window) | 481 |
| retained previous | withheld (check failed: partial window) | n/a |
| retained vs previous | withheld (check failed: partial window) | n/a |
| resurrected | withheld (check failed: partial window) | 4551 |
| resurrected previous | withheld (check failed: partial window) | n/a |
| resurrected vs previous | withheld (check failed: partial window) | n/a |
| churned | withheld (check failed: partial window) | 5536 |
| churned previous | withheld (check failed: partial window) | n/a |
| churned vs previous | withheld (check failed: partial window) | n/a |
| new change pct | withheld (check failed: partial window) | n/a |
| quick ratio | withheld (check failed: partial window) | 1.00 |
| quick ratio previous | withheld (check failed: partial window) | n/a |
| identities | withheld (check failed: partial window) | yes |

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

ev1 Android 3.1 (release, scope platform=Android): gate.state closed: no onset on a day pair
  1 FAIL; partial window failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: no onset on a day pair)
  4 FAIL; not read (closed: no onset on a day pair)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev2 iOS 3.2 (release, scope platform=iOS): gate.state closed: no onset on a day pair
  1 FAIL; partial window failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: no onset on a day pair)
  4 FAIL; not read (closed: no onset on a day pair)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev3 Halloween event (campaign, scope all): gate.state closed: no onset on a day pair
  1 FAIL; partial window failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: no onset on a day pair)
  4 FAIL; not read (closed: no onset on a day pair)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          new_players_move_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev4 Android 3.5 (release, scope platform=Android): gate.state closed: no onset on a day pair
  1 FAIL; partial window failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: no onset on a day pair)
  4 FAIL; not read (closed: no onset on a day pair)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev5 iOS 3.4 (release, scope platform=iOS): gate.state closed: no onset on a day pair
  1 FAIL; partial window failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: no onset on a day pair)
  4 FAIL; not read (closed: no onset on a day pair)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

ev6 US Thanksgiving (holiday, scope all): gate.state closed: the cause kind holiday has no product test (9.1)
  1 FAIL; partial window failed
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: the cause kind holiday has no product test (9.1))
  4 FAIL; not read (closed: the cause kind holiday has no product test (9.1))
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: not computed

## Not shown

- check_failed: the check partial window failed: data_through 2026-11-29 14:00 is before the end of the last day 2026-11-29. Clears with: the corrected input.
- check_not_checkable: the check late-arriving data could not be run: no input of version 1 carries ingestion times. Clears with: ingestion times or an earlier export.
- check_not_checkable: the check definition or tracking change could not be run: the change log holds no such row that meets the windows; the log may be incomplete. Clears with: a definition_change or tracking_change row in the change log.
- relations_not_computed: a change log is given, but relations, the gate and product actions need an additive headline on 7-day windows. Clears with: none: relations, the gate and product actions need an additive headline on 7-day windows.
- log_coverage: The change log lists 6 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding. Clears with: none: a standing caveat.
- time_of_year: time of year was not assessed. Clears with: not assessed: no annual seasonality or holiday model.

## Provenance

- Analyst's IV Diagnose 0.1.0
- Analyst's IV 0.1.0
- Answers: none were asked (--no-model).
