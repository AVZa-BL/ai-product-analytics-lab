# Analyst's IV diagnosis: Daily active players

- status: ok
- run: no model: the premise and the draft were not requested

## Inputs

- header.md: text, 656 bytes, sha256 47c6f315eb9be02f48f7b9d360bf47105204e80207c564ccb4e98783aeb16856
- trunc_end.csv: csv, 12,798 bytes, sha256 c28c604d4d9f74ae2de1e73d35ccf80b7be83153fea46603554f66f0ee5b5e5f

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
- premise: no brief

## Data checks

| check | state | reason | checkable with |
| --- | --- | --- | --- |
| window shape | passed |  |  |
| partial window | not_checkable | data_through is not given: date arithmetic alone cannot show that the last day is complete | data_through in the header |
| missing or duplicate rows | failed | 2 missing or duplicate rows; first: no rows for 2026-11-28, which the current window 2026-11-23..2026-11-29 holds, after the last period 2026-11-27 | the tables |
| parts sum to total | passed |  |  |
| late-arriving data | not_checkable | no input of version 1 carries ingestion times | ingestion times or an earlier export |
| definition or tracking change | not_checkable | no change log was given | a definition_change or tracking_change row in the change log |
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
| Daily active players | current against base | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) |

## Outside the usual range?

| metric | series | window | change % | earlier changes | smallest p | median % | min % | max % | position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Daily active players | all | base against the window before it | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) |

The median is that of all the changes, the current one included; min and max are those of the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check can give for exchangeable changes: it is not a false-alarm rate.

0 of 1 looks exceeded

## Where

marginal: the other dimensions are free to shift

| platform | base | current | change | own change % | contribution (x100 = pp) | share of change % | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iOS | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) |
| Android | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) |

residual: withheld (check failed: missing or duplicate rows); values beyond the top: withheld (check failed: missing or duplicate rows); shares withheld: withheld (check failed: missing or duplicate rows)

marginal: the other dimensions are free to shift

| country | base | current | change | own change % | contribution (x100 = pp) | share of change % | share of base % | share of current % | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) |
| ROW | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) |

residual: withheld (check failed: missing or duplicate rows); values beyond the top: withheld (check failed: missing or duplicate rows); shares withheld: withheld (check failed: missing or duplicate rows)

marginal: the other dimensions are free to shift

| cell | change | own change % | share of change % |
| --- | --- | --- | --- |
| platform=iOS;country=US | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) |
| platform=iOS;country=ROW | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) |
| platform=Android;country=ROW | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) |
| platform=Android;country=US | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) | withheld (check failed: missing or duplicate rows) |

## Not shown

- check_failed: the check missing or duplicate rows failed: 2 missing or duplicate rows; first: no rows for 2026-11-28, which the current window 2026-11-23..2026-11-29 holds, after the last period 2026-11-27. Clears with: the corrected input.
- check_not_checkable: the check partial window could not be run: data_through is not given: date arithmetic alone cannot show that the last day is complete. Clears with: data_through in the header.
- check_not_checkable: the check late-arriving data could not be run: no input of version 1 carries ingestion times. Clears with: ingestion times or an earlier export.
- check_not_checkable: the check definition or tracking change could not be run: no change log was given. Clears with: a definition_change or tracking_change row in the change log.
- check_not_checkable: the check players tie-out could not be run: no players file was given. Clears with: a players file and a matching breakdown.
- time_of_year: time of year was not assessed. Clears with: not assessed: no annual seasonality or holiday model.

## Provenance

- Analyst's IV Diagnose 0.1.0
- Analyst's IV 0.1.0
- Answers: none were asked (--no-model).
