# Analyst's IV diagnosis: Daily active players

- status: ok
- run: no model: the premise and the draft were not requested

## Inputs

- header.md: text, 632 bytes, sha256 6e543b3ce13c79429bfba18874fada203c5a8a4aa9472d220f9cd212c75dd81b
- brief.md: text, 382 bytes, sha256 46f029de921a8c62fc8c150bf71043b5738381987b972f6b0cdc9ae1d53fca10
- breakdown.csv: csv, 58 bytes, sha256 d97bbf07daef04f58d719555150971369999993b18c7818cd29f1735b6f68a68
- changelog.csv: csv, 428 bytes, sha256 336dca29b7580cd158e0a32f65eeb344fe97d69b2deed7cfe79cdc07929f5b1c
- players.csv: csv, 3,486,896 bytes, sha256 6903a48596976905f804d72925fcf64f38efdb89ae8d04becc31e7efeec7ca07

## Mapping

- header (source: `header.md`)
  - metric: Daily active players
  - headline: breakdown
  - definition: distinct players with at least one session on a UTC calendar day, per day; weekly distinct players
  - current: 2026-11-23..2026-11-29
  - base: 2026-11-16..2026-11-22
  - basis: week_over_week
  - aggregation: as_given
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
| parts sum to total | not_checkable | the breakdown has no (total) row | a (total) row in the breakdown |
| late-arriving data | not_checkable | no input of version 1 carries ingestion times | ingestion times or an earlier export |
| definition or tracking change | not_checkable | the change log holds no such row that meets the windows; the log may be incomplete | a definition_change or tracking_change row in the change log |
| players tie-out | not_checkable | the breakdown has no (total) row | a players file and a matching breakdown |

2 passed, 0 failed, 5 not checkable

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
| Daily active players | current against base | 30068.0 | 28435.0 | -1633.0 | -5.43 |

## Lifecycle

| statistic | current against base | base against the window before it |
| --- | --- | --- |
| active before | 30068 | 29831 |
| active after | 28435 | 30068 |
| change | -1633 | 237 |
| new | 4411 | 6438 |
| new previous | 6438 | n/a |
| new vs previous | -2027 | n/a |
| retained | 9586 | 9500 |
| retained previous | 9500 | n/a |
| retained vs previous | 86 | n/a |
| resurrected | 14438 | 14130 |
| resurrected previous | 14130 | n/a |
| resurrected vs previous | 308 | n/a |
| churned | 20482 | 20331 |
| churned previous | 20331 | n/a |
| churned vs previous | 151 | n/a |
| new change pct | -31.48 | n/a |
| quick ratio | 0.92 | 1.01 |
| quick ratio previous | 1.01 | n/a |
| identities | yes | yes |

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

ev1 Android 3.1 (release, scope platform=Android): gate.state closed at condition 2: the move is not outside the usual range with the history an action needs
  1 pass; not checkable, to be named: partial window, parts sum to total, late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  4 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for platform=Android with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev2 iOS 3.2 (release, scope platform=iOS): gate.state closed at condition 2: the move is not outside the usual range with the history an action needs
  1 pass; not checkable, to be named: partial window, parts sum to total, late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  4 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for platform=iOS with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev3 Halloween event (campaign, scope all): gate.state closed at condition 2: the move is not outside the usual range with the history an action needs
  1 pass; not checkable, to be named: partial window, parts sum to total, late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  4 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  5 sentence; the log may be incomplete, the installs statement; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          new_players_move_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: new_players_move_with_movement fits (new players changed by -31.48% against the previous transition);
          needs an investigate sentence for all with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev4 Android 3.5 (release, scope platform=Android): gate.state closed at condition 2: the move is not outside the usual range with the history an action needs
  1 pass; not checkable, to be named: partial window, parts sum to total, late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  4 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for platform=Android with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev5 iOS 3.4 (release, scope platform=iOS): gate.state closed at condition 2: the move is not outside the usual range with the history an action needs
  1 pass; not checkable, to be named: partial window, parts sum to total, late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  4 FAIL; not read (closed at condition 2: the move is not outside the usual range with the history an action needs)
  5 sentence; the log may be incomplete; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read);
          rate_moves_with_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it;
          needs an investigate sentence for platform=iOS with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

ev6 US Thanksgiving (holiday, scope all): gate.state closed: the cause kind holiday has no product test (9.1)
  1 pass; not checkable, to be named: partial window, parts sum to total, late-arriving data, definition or tracking change, players tie-out
  2 FAIL; cannot_be_judged, n 0, p_min not read (needs beyond_all, n of at least 4, p_min of at most 0.1)
  3 FAIL; not read (closed: the cause kind holiday has no product test (9.1))
  4 FAIL; not read (closed: the cause kind holiday has no product test (9.1))
  5 sentence; the log may be incomplete, the installs statement; coverage caveat printed
  6 pass; segment_holds_movement cannot_say (the scope's share was not read)
  7 order; rival acquisition: new_players_move_with_movement fits (new players changed by -31.48% against the previous transition);
          needs an investigate sentence for all with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report

## Not shown

- check_not_checkable: the check partial window could not be run: data_through is not given: date arithmetic alone cannot show that the last day is complete. Clears with: data_through in the header.
- check_not_checkable: the check parts sum to total could not be run: the breakdown has no (total) row. Clears with: a (total) row in the breakdown.
- check_not_checkable: the check late-arriving data could not be run: no input of version 1 carries ingestion times. Clears with: ingestion times or an earlier export.
- check_not_checkable: the check definition or tracking change could not be run: the change log holds no such row that meets the windows; the log may be incomplete. Clears with: a definition_change or tracking_change row in the change log.
- check_not_checkable: the check players tie-out could not be run: the breakdown has no (total) row. Clears with: a players file and a matching breakdown.
- log_coverage: The change log lists 6 events from 2026-09-17 to 2026-11-26; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding. Clears with: none: a standing caveat.
- new_players_not_read: new players were not read: the prediction new_players_move_with_movement is cannot_say. Clears with: a retention table (any cohort grain), or a players file on single-day windows.
- time_of_year: time of year was not assessed. Clears with: not assessed: no annual seasonality or holiday model.

## Provenance

- Analyst's IV Diagnose 0.1.0
- Analyst's IV 0.1.0
- Answers: none were asked (--no-model).
