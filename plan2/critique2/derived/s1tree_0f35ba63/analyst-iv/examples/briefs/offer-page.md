Synthetic brief written for the Analyst's IV tests; no real data.

Experiment hybrid_offer_page_2026_10_results, titled Subscription offer page variants (read from the lab export), is owned by analytics.

Null hypothesis: The offer page variants do not change 7-day revenue per player. Alternative hypothesis: A variant increases 7-day revenue per player. Direction: increase.

Players are randomised as players and analysed as players. Eligibility: Players who open the offer page and are not subscribed at exposure. 135 eligible players arrive each day. They are existing users.

Exposure trigger: offer_page_view, shown before the treatment (pre_treatment). No interference is expected (none_expected).

Three arms get 1/3 of the players each: control (the control), variant_b and variant_c.

Primary metric: revenue_usd_7d, continuous, baseline 1.9 per player, standard deviation 10.0. Guardrail: sessions_7d, continuous, baseline 4.5, standard deviation 3.2, harmful if it decreases, tolerance 10%.

Design: minimum detectable effect 50%, alpha 0.05, power 80%, a two_sided test, planned duration 21 days, minimum duration 14 days.

Procedure: fixed_horizon stopping rule, srm_check_cadence daily, bucketing salt hybrid_offer_page_2026_10_results.

Players were assigned to the arms at random.

The export was taken at 2026-06-30T00:00:00Z and holds the experiment hybrid_offer_page.
