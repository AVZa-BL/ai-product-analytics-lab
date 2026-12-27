# Analyst's IV readout

Results review: invalid. Design review: revise. Every sentence below passed the checks; that is not a verdict on the experiment.

## Inputs

- offer-page.md: text, 1,389 bytes, sha256 10d0ccc101fc74ae817edb07f60fab693714284b3b7090a97d223bae534d4828
- experiment_assignments.csv: csv, 356,765 bytes, sha256 faaa876d41f79dbc80105f44a7640cc0e826d4aa02b0dbc4a16cf42c9f131d8f
- experiment_exposures.csv: csv, 446,405 bytes, sha256 2f8e9ea1fb3bf574ff2a0521b24408e44640deca95456b7dfed0e6c93d834757
- experiment_outcomes.csv: csv, 327,787 bytes, sha256 1bf49d08698ce39c7a1bb0ef6dd43ef1ef4d237e14052370b4e7053a2f70246b

## Mapping

Values registered, each with the words it came from:

- `id` = hybrid_offer_page_2026_10_results (document). Source: E2 (offer-page.md, paragraph 2). Quote: "Experiment hybrid_offer_page_2026_10_results".
- `title` = Subscription offer page variants (read from the lab export) (document). Source: E2 (offer-page.md, paragraph 2). Quote: "titled Subscription offer page variants (read from the lab export)".
- `owner` = analytics (document). Source: E2 (offer-page.md, paragraph 2). Quote: "is owned by analytics".
- `hypothesis.null` = The offer page variants do not change 7-day revenue per player. (document). Source: E3 (offer-page.md, paragraph 3). Quote: "Null hypothesis: The offer page variants do not change 7-day revenue per player.".
- `hypothesis.alternative` = A variant increases 7-day revenue per player. (document). Source: E3 (offer-page.md, paragraph 3). Quote: "Alternative hypothesis: A variant increases 7-day revenue per player.".
- `hypothesis.direction` = increase (document). Source: E3 (offer-page.md, paragraph 3). Quote: "Direction: increase.".
- `population.randomization_unit` = player (document). Source: E4 (offer-page.md, paragraph 4). Quote: "Players are randomised as players".
- `population.analysis_unit` = player (document). Source: E4 (offer-page.md, paragraph 4). Quote: "analysed as players".
- `population.eligibility` = Players who open the offer page and are not subscribed at exposure. (document). Source: E4 (offer-page.md, paragraph 4). Quote: "Eligibility: Players who open the offer page and are not subscribed at exposure.".
- `population.daily_eligible_units` = 135 (document). Source: E4 (offer-page.md, paragraph 4). Quote: "135 eligible players arrive each day".
- `population.exposure_trigger` = offer_page_view (document). Source: E5 (offer-page.md, paragraph 5). Quote: "Exposure trigger: offer_page_view".
- `population.exposure_timing` = pre_treatment (document). Source: E5 (offer-page.md, paragraph 5). Quote: "shown before the treatment (pre_treatment)".
- `population.interference` = none_expected (document). Source: E5 (offer-page.md, paragraph 5). Quote: "No interference is expected (none_expected)".
- `population.kind` = existing_users (document). Source: E4 (offer-page.md, paragraph 4). Quote: "They are existing users.".
- `arms[0].name` = control (document). Source: E6 (offer-page.md, paragraph 6). Quote: "control (the control), variant_b and variant_c".
- `arms[0].allocation` = 1/3 (document). Source: E6 (offer-page.md, paragraph 6). Quote: "Three arms get 1/3 of the players each".
- `arms[0].is_control` = true (document). Source: E6 (offer-page.md, paragraph 6). Quote: "control (the control)".
- `arms[1].name` = variant_b (document). Source: E6 (offer-page.md, paragraph 6). Quote: "variant_b and variant_c".
- `arms[1].allocation` = 1/3 (document). Source: E6 (offer-page.md, paragraph 6). Quote: "Three arms get 1/3 of the players each".
- `arms[1].is_control` = false (document). Source: E6 (offer-page.md, paragraph 6). Quote: "control (the control), variant_b and variant_c".
- `arms[2].name` = variant_c (document). Source: E6 (offer-page.md, paragraph 6). Quote: "variant_b and variant_c".
- `arms[2].allocation` = 1/3 (document). Source: E6 (offer-page.md, paragraph 6). Quote: "Three arms get 1/3 of the players each".
- `arms[2].is_control` = false (document). Source: E6 (offer-page.md, paragraph 6). Quote: "control (the control), variant_b and variant_c".
- `primary_metric.name` = revenue_usd_7d (document). Source: E7 (offer-page.md, paragraph 7). Quote: "Primary metric: revenue_usd_7d".
- `primary_metric.kind` = continuous (document). Source: E7 (offer-page.md, paragraph 7). Quote: "revenue_usd_7d, continuous".
- `primary_metric.baseline` = 1.9 (document). Source: E7 (offer-page.md, paragraph 7). Quote: "baseline 1.9 per player".
- `primary_metric.baseline_std` = 10.0 (document). Source: E7 (offer-page.md, paragraph 7). Quote: "standard deviation 10.0".
- `guardrails[0].name` = sessions_7d (document). Source: E7 (offer-page.md, paragraph 7). Quote: "Guardrail: sessions_7d".
- `guardrails[0].kind` = continuous (document). Source: E7 (offer-page.md, paragraph 7). Quote: "sessions_7d, continuous".
- `guardrails[0].baseline` = 4.5 (document). Source: E7 (offer-page.md, paragraph 7). Quote: "baseline 4.5".
- `guardrails[0].baseline_std` = 3.2 (document). Source: E7 (offer-page.md, paragraph 7). Quote: "standard deviation 3.2".
- `guardrails[0].harmful_direction` = decrease (document). Source: E7 (offer-page.md, paragraph 7). Quote: "harmful if it decreases".
- `guardrails[0].tolerance_relative` = 0.1 (document). Source: E7 (offer-page.md, paragraph 7). Quote: "tolerance 10%".
- `design.mde_relative` = 0.5 (document). Source: E8 (offer-page.md, paragraph 8). Quote: "minimum detectable effect 50%".
- `design.alpha` = 0.05 (document). Source: E8 (offer-page.md, paragraph 8). Quote: "alpha 0.05".
- `design.power` = 0.8 (document). Source: E8 (offer-page.md, paragraph 8). Quote: "power 80%".
- `design.sided` = two_sided (document). Source: E8 (offer-page.md, paragraph 8). Quote: "a two_sided test".
- `design.planned_duration_days` = 21 (document). Source: E8 (offer-page.md, paragraph 8). Quote: "planned duration 21 days".
- `design.min_duration_days` = 14 (document). Source: E8 (offer-page.md, paragraph 8). Quote: "minimum duration 14 days".
- `procedure.stopping_rule` = fixed_horizon (document). Source: E9 (offer-page.md, paragraph 9). Quote: "fixed_horizon stopping rule".
- `procedure.srm_check_cadence` = daily (document). Source: E9 (offer-page.md, paragraph 9). Quote: "srm_check_cadence daily".
- `procedure.bucketing_salt` = hybrid_offer_page_2026_10_results (document). Source: E9 (offer-page.md, paragraph 9). Quote: "bucketing salt hybrid_offer_page_2026_10_results".
- `stated.randomised` = true (document). Source: E10 (offer-page.md, paragraph 10). Quote: "Players were assigned to the arms at random.".
- `data.exported_at_utc` = 2026-06-30T00:00:00Z (document). Source: E11 (offer-page.md, paragraph 11). Quote: "The export was taken at 2026-06-30T00:00:00Z".
- `data.experiment_id` = hybrid_offer_page (document). Source: E11 (offer-page.md, paragraph 11). Quote: "holds the experiment hybrid_offer_page".

Data map (which column plays which role) for experiment hybrid_offer_page:

- assignments (file experiment_assignments.csv): experiment_id from experiment_id, player_id from player_id, arm from arm, assigned_at_utc from assigned_at_utc, arm_config_version from arm_config_version, first_seen_at_utc from first_seen_at_utc
- exposures (file experiment_exposures.csv): experiment_id from experiment_id, player_id from player_id, exposed_at_utc from exposed_at_utc, arm_config_version from arm_config_version
- outcomes (file experiment_outcomes.csv): experiment_id from experiment_id, player_id from player_id, first_purchase_at_utc from first_purchase_at_utc, window_end_utc from window_end_utc, revenue_usd_7d from revenue_usd_7d, sessions_7d from sessions_7d, purchases_7d from purchases_7d

## Referee's verdict

Results review: invalid. Design review: revise.

No effect size is shown: the verdict is invalid, so Referee's effect table is not reported here and none of its numbers is used.

Figures in the sentences below that Referee did not compute are the sender's own, from a document or a picture; Referee did not check them.

Ship: closed because Referee's verdict is invalid (verdict_invalid); Referee's design review recommends revise (design_revise); the comparison is not shown to be randomised (not_randomised); the test has more than two arms (several_arms). Reasons that read the effect table are left out, because that table is not shown.

Every finding of both reviews, with the severity Referee reports after escalation:

- DES-001 (design review, blocker): Design cannot reach the planned power
  What to do: Run for the required days, bring in more eligible units, accept the larger minimum detectable effect the evidence reports, or choose a target effect that can exist.
- DES-005 (design review, warning): More than two arms without an alpha adjustment
  What to do: Declare design.alpha_adjustment: bonferroni (simple, slightly conservative) or dunnett (less conservative when every variant is compared with control).
- DES-008 (design review, warning): No pre-period covariate declared
  What to do: Declare design.pre_period_covariate: the name of a column of the experiment's outcomes file that holds, for each player, a measure taken before the player's first exposure, for example the primary metric over the week before. The results review then shows the adjusted estimate, which is the registered analysis, beside the unadjusted one, and checks that the covariate is balanced across the arms. A measure taken after the treatment can act would remove part of the real effect.
- HYP-002 (design review, warning): Primary metric has no governed reference
  What to do: Define the metric in docs/metrics/ and set primary_metric.governed_reference to that file.
- RES-001 (results review, blocker): Sample ratio mismatch: the arms are not the size the allocation promised
  What to do: Do not read the effect. Find why the counts differ: assignment or bucketing, logging that loses events in one arm, bot or test-account filters, a crash or redirect on one variant, or an exposure rule applied to some arms only. The week-by-week table in the evidence shows whether the mismatch began at a point in time. Fix the cause and rerun the experiment.
- RES-002 (results review, blocker): Fewer players than the registered sample size
  What to do: Keep the experiment running until every arm reaches its registered n (when the evidence gives sizes, it says how many are missing). If it must stop, report the result as underpowered, with the interval of the effect, and not as evidence of no effect. Do not lower the registered n after seeing the data. If the evidence says the design is unattainable, the spec's baseline and mde_relative cannot be turned into a sample size (the evidence gives the reason): more data will not clear this, so correct them and register the experiment again.
- RES-007 (results review, warning): The effect differs between cohorts of first exposure, or the test could not run
  What to do: Read the table of cohorts in the evidence before the pooled effect: each cohort's difference and its standard error on both scales. Find out what differed between the weeks of the cohorts (a launch, a promotion, a build, a change in where players come from; RES-013 shows a change of configuration), and report the pooled effect together with the cohort table, naming no cause the data cannot show. For existing players, check whether the earliest cohorts are the most active. A flag labelled low information is a lead to re-check with more data at the planned end, not a finding. If the test did not run, the reason code says what was missing: more traffic or a longer run, arms closer in size, an export made after every outcome window has closed, randomisation and analysis in the same independent unit (player, user or device), or a metric that is not a ratio; for an effect that could not be estimated, values that vary in both arms with a mean above 0. The evidence prices the traffic that would let the cohorts be used, from the sizes observed (plans, traffic_needed), says when to export again if the outcome windows of some cohorts had not closed, or says why more traffic would not help.
- RES-008 (results review, warning): Skewed or heavy-tailed metric: its 95% interval can be wrong more or less often than 5% of the time
  What to do: Where an entry gives a simulated rate, read it in place of 5%: an interval that failed in 10% of simulated experiments behaved like a 90% interval, and for a small effect and arms of unequal size it mostly favoured the larger group. Where an entry states no error rate (a metric that is not revenue-like, units that are not independent players, a group with no analysed players, or no player who spends in the smaller group), treat its interval as unchecked: the signs show that it may be unreliable, but Referee has not measured how much. Do not call the result significant, or not, on one edge of this interval: if an end of it is close to zero or to a decision threshold, say that the result is uncertain. Where you can choose, do not make the control the larger arm, which was the worst case in the simulations (where the arm has the higher mean; for a metric you expect to fall, avoid the larger arm instead), and plan for more players who spend in the smaller arm. For a decision that rests on this metric, consider a less skewed version of it (a cap on the amount per player, or a transformation): Kohavi et al. report that capping revenue per user cut its skewness from about 18 to about 5. It changes what is estimated, and Referee has not measured how well capping, trimming or a transformation works, so register the choice before the next test and not after seeing the data. Referee shows no bootstrap interval, because in its simulations the percentile bootstrap interval failed more often than Welch's in most of the cells it was run on.
- RES-012 (results review, warning): Players first exposed after their first purchase
  What to do: Check how exposure is triggered. If it can follow a purchase, say so in the design and analyse from first exposure. Compare the estimates with and without these players in the evidence, and say which one the conclusion rests on. If the late share of the purchasers differs between arms, find out why before reading the effect; if only the delay to first exposure differs, check the exposure trigger of each arm.
- RES-013 (results review, warning): An arm's configuration changed during the test
  What to do: Find out what changed and when. Analyse the versions separately or restart the test on the final configuration; do not pool the versions and read a trend over weeks as novelty. The difference within a week in the evidence is descriptive only: the versions were not randomised.

## Observations

- S1: Referee counted 997 players assigned to control, 1046 to variant_b and 781 to variant_c.
  - E15 [computed] players assigned, control: 997
  - E16 [computed] players assigned, variant_b: 1046
  - E17 [computed] players assigned, variant_c: 781
- S2: The sample ratio check against the registered allocation gave a chi-square of 42.2387 with 2 degrees of freedom and a p value of 6.72961e-10.
  - E24 [computed] sample ratio check: chi-square: 42.2387
  - E25 [computed] sample ratio check: degrees of freedom: 2
  - E26 [computed] sample ratio check: p value: 6.72961e-10
- S3: Referee analysed 926 players in control, 969 in variant_b and 731 in variant_c, against the 2107 per arm that the registered design needs (RES-002).
  - E18 [computed] players analysed, control: 926
  - E19 [computed] players analysed, variant_b: 969
  - E20 [computed] players analysed, variant_c: 731
  - E27 [computed] players required by the registered design, control: 2107
- S4: 198 players were first exposed after their first purchase (RES-012).
  - E52 [computed] RES-012 finding, warning: Players first exposed after their first purchase
  - E56 [computed] players first exposed after their first purchase, in all: 198

## Reasons

- S5 (supported): Referee blocks the comparison on the sample ratio check (RES-001): variant_c has 781 players assigned where the registered allocation expects 941.33.
  - E17 [computed] players assigned, variant_c: 781
  - E23 [computed] sample ratio check: expected players, variant_c: 941.33
  - E45 [computed] RES-001 finding, blocker: Sample ratio mismatch: the arms are not the size the allocation promised
- S6 (hypothesis): Assignment or tracking may not have followed the registered plan: the arms are unequal and some players were first exposed after their first purchase.
  What would test it: Compare the assignment log with the registered bucketing rule for each arm and day, and list the players whose first exposure is after their first purchase.
  - E26 [computed] sample ratio check: p value: 6.72961e-10
  - E56 [computed] players first exposed after their first purchase, in all: 198

## Conclusions

- S7: Referee's verdict on the results is invalid, so the comparison of the arms cannot be relied on and no effect size is reported.
  - E45 [computed] RES-001 finding, blocker: Sample ratio mismatch: the arms are not the size the allocation promised
  - E46 [computed] RES-002 finding, blocker: Fewer players than the registered sample size
- S8: The design review recommends a revision: the registered design cannot reach its planned power with the players the plan can collect (DES-001).
  - E41 [computed] DES-001 finding, blocker: Design cannot reach the planned power

## Recommendations

- S9 (hold): Hold this readout: do not act on the variants until the arms are the size the registered allocation promises.
  - E45 [computed] RES-001 finding, blocker: Sample ratio mismatch: the arms are not the size the allocation promised
- S10 (fix_tracking): Fix assignment and tracking first: check how players were put into arms and when their exposures were logged.
  - E45 [computed] RES-001 finding, blocker: Sample ratio mismatch: the arms are not the size the allocation promised
  - E52 [computed] RES-012 finding, warning: Players first exposed after their first purchase
- S11 (rerun): Rerun the test once the arms match the registered allocation and exposures are logged before purchases.
  - E45 [computed] RES-001 finding, blocker: Sample ratio mismatch: the arms are not the size the allocation promised
  - E52 [computed] RES-012 finding, warning: Players first exposed after their first purchase

## What this does not tell you

- Significant here is Analyst's IV's own criterion, not Referee's: the Bonferroni-adjusted p value of the primary arm (the plain p value when the spec registers no adjustment) is below the registered alpha, Referee calls the effect table readable and, when the hypothesis registers a direction (increase or decrease), the difference has that direction. A two-sided hypothesis registers none: it can be significant, and ship stays closed. Referee's table is two-sided at 95% and ignores the registered sidedness and alpha in its own numbers, the criterion covers one primary arm, and a chance win passes at the registered alpha (an alpha above 0.1 never ships).
- The spec was written from the brief after the data existed, so Referee's design review judges a registration made after the fact and not a plan made before the test.
- Referee's verdict says what its rules found, not whether the effect is real: clear means that no rule that ran found a blocker or a warning, and it does not say that the effect is real.
- Referee has no time-trend check at any plan length, so nothing here shows whether an effect fades or grows over the weeks; its cohort check (RES-007) compares weekly cohorts of players first exposed and is not a test for novelty or fading.
- Code checked every kept sentence against the ledger: each cited entry exists, each number equals a cited entry at the stated rounding and what Referee's verdict forbids is not said. It does not check that a number belongs to the arm or the metric the sentence names, that a cited entry is relevant to the sentence, or that a causal or directional claim is not made in other words: the word lists are lists.
- A quantity written in words is refused from three up, as a big unit (hundreds of players), a fraction (a third), a ratio (one in five) or a multiple (doubled). Not checked: one and two in words, a vague amount (most, several), a comparator that is not on the list (capped at), digits glued to a letter (x10), the digits of a name (RES-001, a 90-day period) and a direction word that contradicts a sign (fell, lower).
- A number read from an image appears only as an observation marked (from image); the model's reading of the image is not checked.

## Provenance

- Analyst's IV VERSION
- Referee VERSION
- Experiment hybrid_offer_page, spec fingerprint sha256:90fb71599fc0142801844991562f23ec0c8668a91ceff1a3295dcff235c0d861
- Answers: replayed from hand-written replay files; no model was called.

Model calls:

- map attempt 1: no problems
- draft attempt 1: no problems
