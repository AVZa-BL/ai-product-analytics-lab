# Analyst's IV readout

Results review: clear. Design review: proceed. Every sentence below passed the checks; that is not a verdict on the experiment.

## Inputs

- clean-offer.md: text, 1,128 bytes, sha256 57d137e197db4c47ca5376ea110c59d1687e694ae83898abbfa858ceb9bc27bf
- experiment_assignments.csv: csv, 51,263 bytes, sha256 183adf5543ea8dc1074a4b3f223ec41a748e07251270edd7c30b2a9cab177914
- experiment_exposures.csv: csv, 44,058 bytes, sha256 bd8074acc42dec59a03937e5d3ff8a5d0f5a478aee87f7400bbc4f549493b656
- experiment_outcomes.csv: csv, 32,339 bytes, sha256 386dfea3ef1af45af10834d92066e03327b4faa49a734dea6345e060b3775be6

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

Data map (which column plays which role) for experiment clean_test_2026_11:

- assignments (file experiment_assignments.csv): experiment_id from experiment_id, player_id from player_id, arm from arm, assigned_at_utc from assigned_at_utc, arm_config_version from arm_config_version
- exposures (file experiment_exposures.csv): experiment_id from experiment_id, player_id from player_id, exposed_at_utc from exposed_at_utc, arm_config_version from arm_config_version
- outcomes (file experiment_outcomes.csv): experiment_id from experiment_id, player_id from player_id, first_purchase_at_utc from first_purchase_at_utc, purchases_7d from purchases_7d

## Referee's verdict

Results review: clear. Design review: proceed.

Primary metric purchased_7d, variant_b against control (Analyst's IV's own criterion):

- Row used: unadjusted. Difference, treatment minus control: +11.00 pp, 95% interval +4.91 pp to +17.09 pp.
- Adjusted p value, corrected for 1 comparison (bonferroni): 0.0004409. Registered alpha: 0.05; registered direction: increase.
- Result: significant. variant_b (unadjusted row): the adjusted p value is below the registered alpha and the difference is in the registered direction (increase).

Ship: open. Nothing the gates read closes a ship recommendation; that is not a recommendation to ship.

Every finding of both reviews, with the severity Referee reports after escalation:

- DES-008 (design review, warning): No pre-period covariate declared
  What to do: Declare design.pre_period_covariate: the name of a column of the experiment's outcomes file that holds, for each player, a measure taken before the player's first exposure, for example the primary metric over the week before. The results review then shows the adjusted estimate, which is the registered analysis, beside the unadjusted one, and checks that the covariate is balanced across the arms. A measure taken after the treatment can act would remove part of the real effect.
- HYP-002 (design review, warning): Primary metric has no governed reference
  What to do: Define the metric in docs/metrics/ and set primary_metric.governed_reference to that file.
- PRO-003 (design review, warning): No guardrail metrics declared
  What to do: Declare at least one guardrail with its harmful direction and a tolerance, for example a refund rate that must not rise by more than 10% relative.

## Observations

- S1: Referee assigned 400 players to control and 400 to variant_b, and analysed all of them.
  - E15 [computed] players assigned, control: 400
  - E16 [computed] players assigned, variant_b: 400
  - E17 [computed] players analysed, control: 400
  - E18 [computed] players analysed, variant_b: 400
- S2: The sample ratio check found no difference from the registered split (p value 1).
  - E23 [computed] sample ratio check: p value: 1
- S3: The purchase rate was 32.25% in variant_b and 21.25% in control, a difference of 11 percentage points.
  - E34 [computed] variant_b vs control, purchased_7d: rate, variant_b: 0.322500
  - E35 [computed] variant_b vs control, purchased_7d: rate, control: 0.212500
  - E36 [computed] variant_b vs control, purchased_7d: difference, unadjusted, treatment minus control: 0.110000
- S4: The 95% interval of the difference runs from 4.91 pp to 17.09 pp, and its two-sided p value is 0.000440872.
  - E37 [computed] variant_b vs control, purchased_7d: difference, unadjusted, 95% interval: low: 0.049128
  - E38 [computed] variant_b vs control, purchased_7d: difference, unadjusted, 95% interval: high: 0.170872
  - E40 [computed] variant_b vs control, purchased_7d: p value, unadjusted, two-sided: 0.000440872

## Reasons

- S5 (supported): The 95% interval of the difference lies wholly above zero, so chance alone is an unlikely explanation for the higher purchase rate in variant_b.
  - E37 [computed] variant_b vs control, purchased_7d: difference, unadjusted, 95% interval: low: 0.049128
  - E38 [computed] variant_b vs control, purchased_7d: difference, unadjusted, 95% interval: high: 0.170872
  - E41 [computed] variant_b vs control, purchased_7d: p value, unadjusted, two-sided, corrected for 1 comparison (bonferroni): 0.000440872

## Conclusions

- S6: Players were assigned at random and the corrected p value of the difference is below the registered alpha, so the variant led to a higher 7-day purchase rate than control. (causal)
  - E10 [parsed] Players were assigned to the arms at random.
  - E36 [computed] variant_b vs control, purchased_7d: difference, unadjusted, treatment minus control: 0.110000
  - E37 [computed] variant_b vs control, purchased_7d: difference, unadjusted, 95% interval: low: 0.049128
  - E38 [computed] variant_b vs control, purchased_7d: difference, unadjusted, 95% interval: high: 0.170872
  - E41 [computed] variant_b vs control, purchased_7d: p value, unadjusted, two-sided, corrected for 1 comparison (bonferroni): 0.000440872

## Recommendations

- S7 (ship): Ship variant_b to all players: it beat control on the registered metric, and the corrected p value of the difference is below the registered alpha.
  - E36 [computed] variant_b vs control, purchased_7d: difference, unadjusted, treatment minus control: 0.110000
  - E37 [computed] variant_b vs control, purchased_7d: difference, unadjusted, 95% interval: low: 0.049128
  - E38 [computed] variant_b vs control, purchased_7d: difference, unadjusted, 95% interval: high: 0.170872
  - E41 [computed] variant_b vs control, purchased_7d: p value, unadjusted, two-sided, corrected for 1 comparison (bonferroni): 0.000440872

Registered alpha: 0.05. A ship recommendation needs the adjusted p value of the primary arm below it.

A ship also rests on these values, which a model read from the documents. Code checked that each quote is in a document and, for a number, that the quote writes it; it did not check that the quote says what the value says, and one wrong value here (the control arm taken the wrong way round, a direction read from a sentence about something else, a planned duration that is not the plan, an export time that is another date of the brief) would open a ship that should stay closed. Read each quote.

- `hypothesis.direction` = increase (document). Source: E3 (clean-offer.md, paragraph 3). Quote: "Direction: increase.".
- `arms[0].name` = control (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "control (the control) and variant_b".
- `arms[0].allocation` = 0.5 (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "Two arms get 50% of the players each".
- `arms[0].is_control` = true (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "control (the control)".
- `arms[1].name` = variant_b (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "control (the control) and variant_b".
- `arms[1].allocation` = 0.5 (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "Two arms get 50% of the players each".
- `arms[1].is_control` = false (document). Source: E6 (clean-offer.md, paragraph 6). Quote: "control (the control) and variant_b".
- `design.alpha` = 0.05 (document). Source: E8 (clean-offer.md, paragraph 8). Quote: "alpha 0.05".
- `design.planned_duration_days` = 21 (document). Source: E8 (clean-offer.md, paragraph 8). Quote: "planned duration 21 days".
- `procedure.stopping_rule` = fixed_horizon (document). Source: E9 (clean-offer.md, paragraph 9). Quote: "fixed_horizon stopping rule".
- `stated.randomised` = true (document). Source: E10 (clean-offer.md, paragraph 10). Quote: "Players were assigned to the arms at random.".
- `data.exported_at_utc` = 2026-05-20T00:00:00Z (document). Source: E11 (clean-offer.md, paragraph 11). Quote: "The export was taken at 2026-05-20T00:00:00Z".

## What this does not tell you

- Significant here is Analyst's IV's own criterion, not Referee's: the Bonferroni-adjusted p value of the primary arm (the plain p value when the spec registers no adjustment) is below the registered alpha, Referee calls the effect table readable and, when the hypothesis registers a direction (increase or decrease), the difference has that direction. A two-sided hypothesis registers none: it can be significant, and ship stays closed. Referee's table is two-sided at 95% and ignores the registered sidedness and alpha in its own numbers, the criterion covers one primary arm, and a chance win passes at the registered alpha (an alpha above 0.1 never ships).
- Randomisation is taken from the brief, not verified: a document states that assignment was random, the randomisation unit is mapped and Referee raised no sample ratio finding (RES-001, RES-011). Whether assignment really was random is not checked.
- The spec was written from the brief after the data existed, so Referee's design review judges a registration made after the fact and not a plan made before the test.
- Referee's verdict says what its rules found, not whether the effect is real: clear means that no rule that ran found a blocker or a warning, and it does not say that the effect is real.
- Referee has no time-trend check at any plan length, so nothing here shows whether an effect fades or grows over the weeks; its cohort check (RES-007) compares weekly cohorts of players first exposed and is not a test for novelty or fading.
- Code checked every kept sentence against the ledger: each cited entry exists, each number equals a cited entry at the stated rounding and what Referee's verdict forbids is not said. It does not check that a number belongs to the arm or the metric the sentence names, that a cited entry is relevant to the sentence, or that a causal or directional claim is not made in other words: the word lists are lists.
- A quantity written in words is refused from three up, as a big unit (hundreds of players), a fraction (a third), a ratio (one in five) or a multiple (doubled). Not checked: one and two in words, a vague amount (most, several), a comparator that is not on the list (capped at), digits glued to a letter (x10), the digits of a name (RES-001, a 90-day period) and a direction word that contradicts a sign (fell, lower).
- A number read from an image appears only as an observation marked (from image); the model's reading of the image is not checked.

## Provenance

- Analyst's IV VERSION
- Referee VERSION
- Experiment clean_test_2026_11, spec fingerprint sha256:0469ad5d07182cf4c47d1c1df8b4fa1e81086d4a3903811b77c5d1a2e7d19cc4
- Answers: replayed from hand-written replay files; no model was called.

Model calls:

- map attempt 1: no problems
- draft attempt 1: 1 problem(s) to repair
- draft attempt 2: no problems
