# Analyst's IV readout

NEEDS ANSWERS: the inputs do not give everything a review needs. Nothing was guessed, no Referee review or function ran and nothing was drafted.

## Inputs

- clean-offer.md: text, 1,128 bytes, sha256 57d137e197db4c47ca5376ea110c59d1687e694ae83898abbfa858ceb9bc27bf

## Mapping

Values registered, each with the words it came from:

- `id` = clean_test_2026_11 (document). Source: E2 (clean-offer.md, paragraph 2). Quote: "Experiment clean_test_2026_11".
- `title` = A clean synthetic offer test (document). Source: E2 (clean-offer.md, paragraph 2). Quote: "titled A clean synthetic offer test".
- `owner` = analytics (document). Source: E2 (clean-offer.md, paragraph 2). Quote: "is owned by analytics".
- `hypothesis.null` = The variant does not change the 7-day purchase rate. (document). Source: E3 (clean-offer.md, paragraph 3). Quote: "Null hypothesis: The variant does not change the 7-day purchase rate.".
- `hypothesis.alternative` = The variant raises the 7-day purchase rate. (document). Source: E3 (clean-offer.md, paragraph 3). Quote: "Alternative hypothesis: The variant raises the 7-day purchase rate.".
- `hypothesis.direction` = increase (document). Source: E3 (clean-offer.md, paragraph 3). Quote: "Direction: increase.".
- `population.randomization_unit` = player (document). Source: E4 (clean-offer.md, paragraph 4). Quote: "Players are randomised as players".
- `population.analysis_unit` = player (document). Source: E4 (clean-offer.md, paragraph 4). Quote: "analysed as players".
- `population.eligibility` = Players who open the offer page. (document). Source: E4 (clean-offer.md, paragraph 4). Quote: "Eligibility: Players who open the offer page.".
- `population.daily_eligible_units` = 39 (document). Source: E4 (clean-offer.md, paragraph 4). Quote: "39 eligible players arrive each day".
- `population.exposure_trigger` = offer_page_view (document). Source: E5 (clean-offer.md, paragraph 5). Quote: "Exposure trigger: offer_page_view".
- `population.exposure_timing` = pre_treatment (document). Source: E5 (clean-offer.md, paragraph 5). Quote: "shown before the treatment (pre_treatment)".
- `population.interference` = none_expected (document). Source: E5 (clean-offer.md, paragraph 5). Quote: "No interference is expected (none_expected)".
- `population.kind` = new_users (document). Source: E4 (clean-offer.md, paragraph 4). Quote: "They are new users.".
- `arms[0].name` = control (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "control (the control) and variant_b".
- `arms[0].allocation` = 0.5 (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "Two arms get 50% of the players each".
- `arms[0].is_control` = true (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "control (the control)".
- `arms[1].name` = variant_b (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "control (the control) and variant_b".
- `arms[1].allocation` = 0.5 (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "Two arms get 50% of the players each".
- `arms[1].is_control` = false (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "control (the control) and variant_b".
- `primary_metric.name` = purchased_7d (document). Source: E7 (clean-offer.md, paragraph 7). Quote: "Primary metric: purchased_7d".
- `primary_metric.kind` = binary (document). Source: E7 (clean-offer.md, paragraph 7). Quote: "purchased_7d, binary".
- `primary_metric.baseline` = 0.2 (document). Source: E7 (clean-offer.md, paragraph 7). Quote: "baseline 20%".
- `design.mde_relative` = 0.6 (document). Source: E8 (clean-offer.md, paragraph 8). Quote: "minimum detectable effect 60%".
- `design.alpha` = 0.05 (document). Source: E8 (clean-offer.md, paragraph 8). Quote: "alpha 0.05".
- `design.power` = 0.8 (document). Source: E8 (clean-offer.md, paragraph 8). Quote: "power 80%".
- `design.sided` = two_sided (document). Source: E8 (clean-offer.md, paragraph 8). Quote: "a two_sided test".
- `design.planned_duration_days` = 21 (document). Source: E8 (clean-offer.md, paragraph 8). Quote: "planned duration 21 days".
- `design.min_duration_days` = 14 (document). Source: E8 (clean-offer.md, paragraph 8). Quote: "minimum duration 14 days".
- `procedure.stopping_rule` = fixed_horizon (document). Source: E9 (clean-offer.md, paragraph 9). Quote: "fixed_horizon stopping rule".
- `procedure.srm_check_cadence` = daily (document). Source: E9 (clean-offer.md, paragraph 9). Quote: "srm_check_cadence daily".
- `procedure.bucketing_salt` = clean_test_2026_11 (document). Source: E9 (clean-offer.md, paragraph 9). Quote: "bucketing salt clean_test_2026_11".
- `stated.randomised` = true (document). Source: E10 (clean-offer.md, paragraph 10). Quote: "Players were assigned to the arms at random.".
- `data.exported_at_utc` = 2026-05-20T00:00:00Z (document). Source: E11 (clean-offer.md, paragraph 11). Quote: "The export was taken at 2026-05-20T00:00:00Z".
- `data.outcome_window_days` = 7 (document). Source: E7 (clean-offer.md, paragraph 7). Quote: "in the 7 days after assignment".

## Questions

- data, `data.assignments.player_id`: Ask the data owner for the id of each randomised player (one row for each player)
- data, `data.assignments.arm`: Ask the data owner for the arm each player was assigned to, spelled as the arms of the experiment are
- data, `data.assignments.assigned_at_utc`: Ask the data owner for the time each player was assigned to an arm, in UTC (ISO 8601 with Z)
- data, `data.assignments.arm_config_version`: Ask the data owner for the configuration version of each player's arm at assignment (a whole number, 0 or more)
- data, `data.exposures.player_id`: Ask the data owner for the id of each exposed player (a player may have several rows)
- data, `data.exposures.exposed_at_utc`: Ask the data owner for the time each player was exposed to the experiment, in UTC (ISO 8601 with Z); a player who was never exposed has no time
- data, `data.outcomes.player_id`: Ask the data owner for the id of each player in the results (one row for each player)
- data, `data.outcomes.first_purchase_at_utc`: Ask the data owner for the time of each player's first purchase, in UTC (ISO 8601 with Z), empty for a player who did not buy; keep the column even if nobody bought
- data, `data.outcomes.purchased_7d`: Ask the data owner for the column that holds the metric 'purchased_7d' (0 or 1 for each player) or for 'purchases_7d', which derives it
- missing, `data`: No per-player table was given. Referee needs one; if only per-arm totals exist, a small table with one row per arm (the arm, its number of units, its number of successes) gives a readout without a Referee verdict instead.

## Provenance

- Analyst's IV VERSION
- Answers: replayed from hand-written replay files; no model was called.

Model calls:

- map attempt 1: no problems
