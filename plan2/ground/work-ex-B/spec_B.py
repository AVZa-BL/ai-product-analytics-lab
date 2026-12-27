# ---- spec: typed fields of every slot of section 8.1 to 8.6, in the order they are defined (final order = cell order) ----
IOS, AND = "iOS", "Android"
def cut(cs, *drop):
    return [c for c in cs if c not in drop]
def rm(text, old):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, "")
def rep(text, old, new):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, new)

INSTALLS_STMT = "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23"
RETENTION_CLAUSE = ", and the retention contrast has too few comparable cohort days"

# 8.1 ---------------------------------------------------------------------------------------------
own("D1", "P1", "what_moved", cites=["movement.change_pct"])
derive("D1", "F1", ("D1", "P1"), cites=[])
derive("D1", "F2", ("D1", "P1"), text=" ".join([REC[("D1", "P1")]["text"]] * 8))
assert len(REC[("D1", "F2")]["text"]) == 439
own("D1 (conclusions)", "P1", "conclusions", cites=["movement.change_pct"], others=["movement.change_pct"])
derive("D1 (conclusions)", "F1", ("D1 (conclusions)", "P1"), cites=["coverage.events_listed"])

# 8.2 ---------------------------------------------------------------------------------------------
own("D2, direction word", "P1", "what_moved", cites=["movement.change_pct", "movement.base", "movement.current"])
derive("D2, direction word", "F1", ("D2, direction word", "P1"))
own("D2, period tokens", "P1", "what_moved", cites=["movement.current", "window.dates"])
derive("D2, period tokens", "F1", ("D2, period tokens", "P1"), cites=["movement.current"])
own("D2, names", "P1", "coincides", seg=AND, ev="ev4", cites=EVC("ev4", AND))
derive("D2, names", "F1", ("D2, names", "P1"), cites=cut(REC[("D2, names", "P1")]["cites"], "event.ev4"))
own("D2, digit-only names", "P1", "where", seg="tier=2", fixture="tier", cites=["split.own_change_pct(tier=2)"])
derive("D2, digit-only names", "F1", ("D2, digit-only names", "P1"))
own("D2, interval", "P1", "where", cites=["movement.change_pp[D1]", "retention.newcombe_low[D1]", "retention.newcombe_high[D1]",
                                          "retention.interval_level[D1]", "retention.definition[D1]"])
derive("D2, interval", "F1", ("D2, interval", "P1"))
own("D2, age", "P1", "what_moved", cites=["movement.change_pp[D1]", "retention.definition[D1]"])
derive("D2, age", "F1", ("D2, age", "P1"))
own("D2, counts", "P1", "what_moved", cites=["check.(all)", "check.partial_window", "check.late_arriving_data",
                                              "check.definition_or_tracking_change"])
derive("D2, counts", "F1", ("D2, counts", "P1"), cites=["movement.change_pct", "movement.change_pp[D1]", "retention.definition[D1]"])
own("D2, lists", "P1", "recommendations", action="provide_data", cites=["parameters.share_percent"])
derive("D2, lists", "F1", ("D2, lists", "P1"))
own("D2, a figure", "P1", "where", seg=IOS, cites=["split.own_change_pct(iOS)"])
derive("D2, a figure", "F1", ("D2, a figure", "P1"), seg=AND, cites=["split.own_change_pct(Android)"])
own("D3", "P1", "premise", cites=["brief paragraph 2", "premise.size_agrees", "movement.change_pct"])
own("D3", "P2", "premise", cites=["brief paragraph 2"])
derive("D3", "F1", ("D3", "P2"), text_fn=lambda t: rep(t, '"is it real"', "is it real"))
own("D3", "F2", "what_moved", cites=["brief paragraph 2"])
own("D4", "P1", "what_moved", cites=["movement.change_pct"])
derive("D4", "F1", ("D4", "P1"))

# 8.3 ---------------------------------------------------------------------------------------------
own("D5", "P1", "where", kind="accounts", seg=IOS, cites=["split.contribution_pp(iOS)", "split.share_of_change(iOS)", "movement.change_pct"])
derive("D5", "F1", ("D5", "P1"), seg=AND)
own("D5, crossed cells", "P1", "where", seg="iOS;US", cites=["split.own_change_pct(iOS;US)"])
derive("D5, crossed cells", "F1", ("D5, crossed cells", "P1"), seg=IOS)
own("D5, enumerations", "P1", "where", seg=IOS, cites=["split.own_change_pct(iOS)", "split.own_change_pct(Android)"])
derive("D5, enumerations", "F1", ("D5, enumerations", "P1"), cites=["split.own_change_pct(iOS)"])
derive("D5, enumerations", "F2", ("D5, enumerations", "P1"), seg=AND)
own("D5, metrics", "P1", "where", seg=IOS, cites=["installs.change_pct(iOS)", "split.own_change_pct(iOS)"])
derive("D5, metrics", "F1", ("D5, metrics", "P1"),
       cites=REC[("D5, metrics", "P1")]["cites"] + ["split.rate_change_pp(iOS)[D1]", "retention.definition[D1]"])
own("D9", "P1", "where", kind="accounts", seg=IOS, cites=["split.share_of_change(iOS)", "split.share_base(iOS)"])
derive("D9", "F1", ("D9", "P1"), seg=AND, cites=["split.share_of_change(Android)"])
own("D10", "P1", "where", cites=["movement.change_pp[D1]", "split.mix_effect_pp[D1]", "split.rate_effect_pp[D1]", "retention.definition[D1]"])
own("D10", "P2", "where", seg=AND, cites=["split.share_base(Android)[D1]", "split.share_current(Android)[D1]", "retention.definition[D1]"])
derive("D10", "F1", ("D10", "P2"), cites=cut(REC[("D10", "P2")]["cites"], "retention.definition[D1]"))
own("D10", "F2", "where", seg=IOS, cites=["split.share_base(iOS)[D1]", "split.share_current(iOS)[D1]", "retention.definition[D1]"])
own("D10, reversal", "P1", "where", cites=["movement.change_pp[D1]", "split.mix_effect_pp[D1]", "split.rate_effect_pp[D1]", "split.reversal[D1]",
                                           "split.rate_term_pp(iOS)[D1]", "split.rate_term_pp(Android)[D1]", "retention.definition[D1]"])
derive("D10, reversal", "F1", ("D10, reversal", "P1"), cites=["movement.change_pp[D1]", "split.reversal[D1]", "retention.definition[D1]"])
derive("D10, reversal", "F2", ("D10, reversal", "P1"),
       cites=["split.rate_current(iOS)[D1]", "split.rate_current(Android)[D1]", "retention.definition[D1]"])
own("D11", "P1", "range", seg=IOS, cites=["range.current(iOS)", "range.n(iOS)", "range.median(iOS)", "range.p_min(iOS)", "looks.m"])
derive("D11", "F1", ("D11", "P1"), seg="US", cites=["range.current(US)", "range.n(US)", "range.median(US)", "range.p_min(US)", "looks.m"])
NOTES.append(("D11", "F1", "the cites are the US entries, which do not exist (line 413: a segment's range entry exists only for the total and for dimension values of a change-log scope); that is the Fail"))

own("D13", "P1", "coincides", kind="coincides", seg=IOS, ev="ev5", cites=F4C("ev5", IOS) + INST(IOS))
derive("D13", "P2", ("D13", "P1"), fixture="noretention", cites=F4C("ev5", IOS),
       text_fn=lambda t: rep(t, INSTALLS_STMT, "the installs of the scope were not read"))
derive("D13", "P3", ("D13", "P1"), fixture="weekcohorts", cites=F4C("ev5", IOS) + ["installs.change_pct(iOS)"],
       text_fn=lambda t: rep(t, INSTALLS_STMT, "the daily installs of the scope were not read"))
derive("D13", "P4", ("D13", "P1"), fixture="rise", cites=F4C("ev5", IOS) + INST(IOS, rise=True),
       text_fn=lambda t: rep(t, "fell 49.40% and were below", "rose 49.40% and were above"))
NOTES.append(("D13", "P4", "INST resolved to the rise form (days_above_base, first_day_above_base) because the rise fixture has no below entries (3.4, D13 installs)"))
own("D13", "F1", "coincides", kind="coincides", seg=IOS, ev="ev5",
    cites=["event.ev5", LAG("ev5", IOS), "coverage.events_listed", "parameters.L", "coverage.caveat"])
own("D13", "F2", "coincides", kind="coincides", seg=IOS, ev="ev2", cites=EVC("ev2", IOS) + [LAG("ev2", IOS)])
derive("D13", "F3", ("D13", "P2"), fixture="weekcohorts", cites=F4C("ev5", IOS) + ["installs.change_pct(iOS)"])
own("D13", "F4", "coincides", kind="coincides", seg=IOS, ev="ev5", cites=F4C("ev5", IOS) + INST(IOS))
own("D13, F3 and F6", "P1", "coincides", kind="coincides", seg=IOS, ev="ev7", fixture="campaign_logged",
    cites=EVC("ev7", IOS) + [LAG("ev7", IOS)])
own("D13, F3 and F6", "P2", "coincides", kind="coincides", ev="ev6",
    cites=["event.ev6", "relation.in_window(all, ev6)", "coverage.caveat", LAG("ev6", "all")])
derive("D13, F3 and F6", "F1", ("D13, F3 and F6", "P1"))
derive("D13, F3 and F6", "F2", ("D13, F3 and F6", "P2"))
derive("D13, F3 and F6", "F3", ("D13, F3 and F6", "P2"))
pointer("D13, slots", "P1", ("D13", "P1"))
pointer("D13, slots", "F1", ("D13", "F4"))
own("D13, contrast", "P1", "coincides", seg=IOS, ev="ev5", fixture="retention6w",
    cites=EVC("ev5", IOS) + ["contrast.rate_from(iOS, ev5)[D1]", "contrast.rate_before(iOS, ev5)[D1]",
                              "contrast.days_each_side(iOS, ev5)[D1]", "retention.definition[D1]"])
derive("D13, contrast", "F1", ("D13, contrast", "P1"), cites=cut(REC[("D13, contrast", "P1")]["cites"], "retention.definition[D1]"))
own("D13, installs", "P1", "where", seg=IOS, cites=["installs.change_pct(iOS)", "installs.days_below_base(iOS)", "window.length_days",
                                                    "installs.first_day_below_base(iOS)"])
derive("D13, installs", "F1", ("D13, installs", "P1"))
own("D13, absence", "P1", "coincides", seg=IOS, cites=["candidates.n_on_onset_day(iOS)", "range.onset(iOS)", "coverage.caveat"])
derive("D13, absence", "F1", ("D13, absence", "P1"), cites=["range.onset(iOS)", "coverage.caveat", "coverage.events_listed"])
derive("D13, absence", "F2", ("D13, absence", "P1"), fixture="campaign_logged")
own("D19, binding", "P1", "where", cites=["movement.current[D1]", "movement.base[D1]", "window.dates", "retention.definition[D1]"])
derive("D19, binding", "F1", ("D19, binding", "P1"), cites=["movement.change_pp[D1]", "retention.definition[D1]"])
derive("D19, binding", "F2", ("D19, binding", "P1"), cites=["movement.change_pp[D1]", "retention.definition[D1]"])

# 8.4 ---------------------------------------------------------------------------------------------
pointer("Causal (D14)", "P1", ("D5", "P1"))
own("Causal (D14)", "F1", "reasons", kind="hypothesis", seg=IOS, ev="ev5", triple=("release_content", "segment_holds_movement", "read_source release_notes"),
    cites=EVC("ev5", IOS) + ["split.own_change_pct(iOS)"])
own("Confidence (D14)", "P1", "coincides", kind="coincides", seg=IOS, ev="ev5", cites=EVC("ev5", IOS) + [LAG("ev5", IOS)])
derive("Confidence (D14)", "F1", ("Confidence (D14)", "P1"))
own("Quantifier, size, evaluation (D6)", "P1", "where", seg=IOS, cites=["split.share_of_change(iOS)"])
derive("Quantifier, size, evaluation (D6)", "F1", ("Quantifier, size, evaluation (D6)", "P1"))
textual_repeat("Quantifier, size, evaluation (D6)", "F2", ("D10, reversal", "F1"))
textual_repeat("Quantifier, size, evaluation (D6)", "F3", ("D10, reversal", "F2"))
own("Counterfactual (D6)", "P1", "where", cites=["split.rate_effect_pp[D1]", "split.mix_effect_pp[D1]", "retention.definition[D1]"])
derive("Counterfactual (D6)", "F1", ("Counterfactual (D6)", "P1"), cites=["movement.change_pct"])
pointer("Equivalence (D6)", "P1", ("D2, counts", "P1"))
own("Equivalence (D6)", "F1", "what_moved", cites=["check.definition_or_tracking_change"])
own("Equivalence (D6)", "F2", "where", seg=AND, cites=["split.own_change_pct(Android)"])
own("Noise and size of result (D8)", "P1", "range", cites=["range.current", "range.n", "range.median", "range.p_min", "looks.m"])
derive("Noise and size of result (D8)", "F1", ("Noise and size of result (D8)", "P1"), fixture="short")
own("Range phrases (D8)", "P1", "range", cites=["range.current", "range.n", "range.median", "range.p_min", "looks.m"])
own("Range phrases (D8)", "P2", "range", windows="W0", cites=["range.current", "range.n", "range.p_min", "looks.m"])
derive("Range phrases (D8)", "F1", ("Range phrases (D8)", "P1"), cites=["range.current", "range.n", "range.p_min", "looks.m"])
derive("Range phrases (D8)", "F2", ("Range phrases (D8)", "P1"), cites=["range.current", "range.n", "looks.m"])
own("Range phrases (D8)", "F3", "range", cites=["range.current", "range.n", "looks.m"])
own("Range phrases (D8)", "F4", "range", cites=["range.current", "range.n", "looks.m"])
derive("Range phrases (D8)", "F5", ("Range phrases (D8)", "P2"), windows="W1",
       cites=["range.current@W0", "range.n@W0", "range.p_min@W0", "looks.m"])
NOTES.append(("Range phrases (D8)", "F5", "the cites are the W0 entries while the declared window is W1; '@W0' is a mark added by this export (the contract's notation has no window mark in a cite)"))
own("Time words (D6)", "P1", "coincides", kind="coincides", seg=IOS, ev="ev5", cites=EVC("ev5", IOS) + ["event.start(ev5)", LAG("ev5", IOS)])
derive("Time words (D6)", "F1", ("Time words (D6)", "P1"), section="where", kind="describes", ev="none", cites=["split.own_change_pct(iOS)"])
derive("Time words (D6)", "F2", ("Time words (D6)", "P1"), section="where", kind="describes", ev="none", cites=["split.own_change_pct(iOS)"])
pointer("Forecast and persistence (D6)", "P1", ("D4", "P1"))
own("Forecast and persistence (D6)", "F1", "what_moved", cites=["movement.change_pct"])
own("Verdict, proof, refutation, fit (D14, D15)", "P1", "where", seg=IOS,
    cites=["split.rate_base(iOS)[D1]", "split.rate_current(iOS)[D1]", "retention.definition[D1]"])
derive("Verdict, proof, refutation, fit (D14, D15)", "F1", ("Verdict, proof, refutation, fit (D14, D15)", "P1"),
       section="reasons", kind="hypothesis", ev="ev5", triple=("release_content", "rate_moves_with_movement", "read_source release_notes"),
       cites=REC[("Verdict, proof, refutation, fit (D14, D15)", "P1")]["cites"] + ["event.ev5", "relation.in_window(iOS, ev5)", "coverage.caveat"])
own("Verdict, proof, refutation, fit (D14, D15)", "F2", "where", seg=IOS,
    cites=["split.rate_base(iOS)[D1]", "split.rate_current(iOS)[D1]", "retention.definition[D1]"])
own("Direction (D6)", "P1", "where", seg=AND, cites=["split.own_change_pct(Android)", "split.share_base(Android)"])
derive("Direction (D6)", "F1", ("Direction (D6)", "P1"))
pointer("Share and coincidence (D9, D13)", "P1", ("D9", "P1"))
own("Share and coincidence (D9, D13)", "F1", "where", seg=IOS, cites=["split.contribution_pp(iOS)", "split.share_of_change(iOS)", "movement.change_pct"])
pointer("Singling out (D13)", "P1", ("D5", "P1"))
own("Singling out (D13)", "F1", "reasons", kind="hypothesis", seg=IOS, ev="ev5", triple=("release_content", "segment_holds_movement", "read_source release_notes"),
    cites=EVC("ev5", IOS) + ["split.own_change_pct(iOS)"])
own("Closed world (D12)", "P1", "coincides", seg=IOS, ev="ev5", cites=EVC("ev5", IOS))
derive("Closed world (D12)", "F1", ("Closed world (D12)", "P1"), section="where", ev="none", cites=["split.own_change_pct(iOS)"])
derive("Closed world (D12)", "F2", ("Closed world (D12)", "P1"), seg="none", ev="none", cites=["window.as_of"])
pointer("Mix and rate (D10)", "P1", ("D10", "P1"))
own("Mix and rate (D10)", "F1", "where", cites=["movement.change_pp[D1]", "split.mix_effect_pp[D1]", "split.rate_effect_pp[D1]", "retention.definition[D1]"])
own("Retention and lifecycle (D19)", "P1", "where", cites=["movement.change_pp[D1]", "retention.newcombe_low[D1]", "retention.newcombe_high[D1]",
                                                           "retention.interval_level[D1]", "retention.definition[D1]", "looks.m", "looks.k"])
own("Retention and lifecycle (D19)", "P2", "where", fixture="daypair", cites=["lifecycle.new[players]", "lifecycle.new_previous[players]", "window.dates"])
own("Retention and lifecycle (D19)", "P3", "where", fixture="daypair",
    cites=["lifecycle.churned[players]", "lifecycle.active_before[players]", "window.dates", "check.late_arriving_data"])
derive("Retention and lifecycle (D19)", "F1", ("Retention and lifecycle (D19)", "P2"), cites=["window.dates", "lifecycle.churned[players]"])
derive("Retention and lifecycle (D19)", "F2", ("Retention and lifecycle (D19)", "P3"),
       cites=["lifecycle.churned[players]", "lifecycle.active_before[players]", "window.dates"])
own("Premise agreement (D18)", "P1", "premise", cites=["premise.size_agrees", "movement.change_pct"])
derive("Premise agreement (D18)", "F1", ("Premise agreement (D18)", "P1"))

# 8.5 ---------------------------------------------------------------------------------------------
own("D7", "P1", "recommendations", action="rerun_when_complete", fixture="partial_failed",
    cites=["check.partial_window", "window.data_through", "window.dates"])
ACQ_TRIPLE = ("acquisition", "new_players_move_with_movement", "read_source acquisition_calendar")
derive("D7", "F1", ("D7", "P1"), section="reasons", kind="hypothesis", seg=IOS, triple=ACQ_TRIPLE, action="none",
       cites=["split.own_change_pct(iOS)", "installs.change_pct(iOS)"])
own("D8", "P1", "reasons", kind="hypothesis", seg=IOS, triple=ACQ_TRIPLE, cites=["split.own_change_pct(iOS)", "installs.change_pct(iOS)"])
own("D8", "P2", "recommendations", action="provide_data", cites=["parameters.p_reference", "range.five_percent_n", "range.n"])
own("D8", "P3", "recommendations", seg=IOS, triple=("none", "none", "split_by platform"), action="investigate", fixture="tiny",
    cites=["split.own_change_pct(iOS)"])
own("D8", "P4", "recommendations", seg="US", triple=("none", "none", "split_by country"), action="investigate", cites=["split.own_change_pct(US)"])
derive("D8", "F1", ("D8", "P1"), fixture="within")
textual_repeat("D18", "P1", ("Premise agreement (D18)", "P1"))
own("D18", "P2", "premise", cites=["brief paragraph 2", "premise.cause_event"])
own("D18", "P3", "premise", seg=IOS, cites=["brief paragraph 2", "split.rank(iOS)"])
own("D18", "P4", "premise", cites=["brief paragraph 2", "premise.other_metric_agrees", "movement.change_pp[D1]", "retention.definition[D1]"])
textual_repeat("D18", "F1", ("Premise agreement (D18)", "F1"))
derive("D18", "F2", ("D18", "P2"))
derive("D18", "F3", ("D18", "P2"), seg=IOS, ev="ev5", cites=["brief paragraph 2", "premise.size_agrees", "premise.cause_event", "event.ev5"])

# 8.6 ---------------------------------------------------------------------------------------------
textual_repeat("D15", "P1", ("D8", "P1"))
REL_TRIPLE = ("release_content", "segment_holds_movement", "read_source release_notes")
own("D15", "P2", "reasons", kind="hypothesis", seg=IOS, ev="ev5", triple=REL_TRIPLE, cites=EVC("ev5", IOS) + ["split.own_change_pct(iOS)"])
own("D15", "P3", "reasons", kind="hypothesis", seg=IOS, ev="ev5", triple=REL_TRIPLE, fixture="ratio",
    cites=["event.ev5", "coverage.caveat", "movement.change_pp[D1]", "retention.definition[D1]"])
own("D15", "P4", "reasons", kind="hypothesis", seg=IOS, ev="ev5", triple=("instrumentation", "none", "instrumentation_audit sdk_changelog"),
    cites=EVC("ev5", IOS) + ["split.own_change_pct(iOS)"])
own("D15", "F1", "reasons", kind="hypothesis", seg=AND, ev="ev1", triple=("instrumentation", "none", "instrumentation_audit sdk_changelog"),
    cites=EVC("ev1", AND) + ["split.own_change_pct(Android)"])
derive("D15", "F2", ("D15", "P1"), triple=("acquisition", "new_players_move_with_movement", "none"))
derive("D15", "F3", ("D15", "P2"), triple=("release_content", "segment_holds_movement", "holdout"))
derive("D15", "F4", ("D15", "P2"), cites=cut(REC[("D15", "P2")]["cites"], "relation.in_window(iOS, ev5)"))
pointer("D15, placement", "P1", ("D8", "P3"))
own("D15, placement", "F1", "recommendations", seg=IOS, triple=("none", "none", "rollback"), action="investigate", fixture="tiny",
    cites=["split.own_change_pct(iOS)"])

# D16, order first (its Pass 1 is the base of several later cells)
own("D16, order (condition 7)", "P1", "recommendations", kind="hypothesis", seg=IOS, ev="ev5", triple=("release_content", "segment_holds_movement", "holdout"),
    action="run_check", prior=[ACQ], cites=PA("ev5", IOS) + INST(IOS), expect=fix_expect("iOS"))
own("D16, order (condition 7)", "P2", "recommendations", kind="hypothesis", seg=IOS, ev="ev5", triple=("release_content", "segment_holds_movement", "holdout"),
    action="run_check", fixture="noretention", prior=[ACQ], cites=PA("ev5", IOS), expect=fix_expect("iOS"))
derive("D16, order (condition 7)", "P3", ("D16, order (condition 7)", "P1"), fixture="installs_up", prior=[], cites=PA("ev5", IOS),
       text_fn=lambda t: rm(t, INSTALLS_STMT + "; "))
O1 = ("D16, order (condition 7)", "P1"); O3 = ("D16, order (condition 7)", "P3")
derive("D16, order (condition 7)", "F1", O1, prior=[])
derive("D16, order (condition 7)", "F2", O1, prior=[["investigate", "acquisition", "split_by platform", "platform=iOS"]])
derive("D16, order (condition 7)", "F3", O1, prior=[["investigate", "acquisition", "read_source acquisition_calendar", "platform=Android"]])
derive("D16, order (condition 7)", "F4", O1, prior=[ACQ + ["dropped"]])
derive("D16, order (condition 7)", "F5", O3, fixture="case", prior=[ACQ])
derive("D16, order (condition 7)", "F6", O3, fixture="installs_small")
NOTES.append(("D16, order (condition 7)", "F4", "prior entry carries a fifth element 'dropped' (a prior that is dropped after two repairs); the other prior entries have the four elements action, cause_kind, check, segment"))

own("D16", "P1", "recommendations", kind="hypothesis", seg=IOS, triple=("acquisition", "none", "read_source acquisition_calendar"),
    action="investigate", fixture="noretention", cites=["split.own_change_pct(iOS)"])
own("D16", "P2", "recommendations", kind="hypothesis", seg=IOS, triple=ACQ_TRIPLE, action="investigate",
    cites=["installs.change_pct(iOS)", "split.own_change_pct(iOS)"])
own("D16", "P3", "recommendations", kind="hypothesis", seg=IOS, ev="ev7", triple=("campaign", "new_players_move_with_movement", "read_source marketing_calendar"),
    action="investigate", fixture="campaign_logged", cites=EVC("ev7", IOS) + ["installs.change_pct(iOS)", "split.own_change_pct(iOS)"])
own("D16", "F1", "recommendations", kind="hypothesis", seg=IOS, ev="ev5", triple=("release_content", "segment_holds_movement", "rollback"),
    action="run_check", cites=EVC("ev5", IOS))
derive("D16", "F2", O1, cites=cut(REC[O1]["cites"], "gate.state(ev5)"))
NOTES.append(("D16", "F2", "'Pass 1' read as Pass 1 of 'D16, order (condition 7)' (the typed holdout that cites PA): the D16 row's own Pass 1 cites no gate.state"))

FREE1 = ("D16, free text", "P1")
own("D16, free text", "P1", "recommendations", kind="acts", seg=IOS, ev="ev5", triple=("release_content", "none", "none"), action="product_action",
    prior=[ACQ], cites=PA("ev5", IOS) + INST(IOS) + [LAG("ev5", IOS)])
derive("D16, free text", "P2", FREE1, fixture="lean",
       text_fn=lambda t: rep(t, "data and definition or tracking change", "data, definition or tracking change, players tie-out and parts sum to total"))
derive("D16, free text", "F1", FREE1, fixture="retention6w", text_fn=lambda t: rm(t, RETENTION_CLAUSE))
CHECKS5 = ["check.partial_window", "check.late_arriving_data", "check.definition_or_tracking_change", "check.parts_sum_to_total", "check.players_tie_out"]
c18 = []
for c in REC[FREE1]["cites"]:
    if c == "gate.unread(ev5)": c18.extend(CHECKS5)
    else: c18.append(c)
derive("D16, free text", "F2", ("D16, free text", "P2"), cites=c18)
assert len(c18) == 18
derive("D16, free text", "F3", FREE1, prior=[])
FIRST = "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group"
derive("D16, free text", "F4", FREE1, text_fn=lambda t: rep(t, FIRST, "Revert iOS 3.4 because the tutorial caused the iOS fall from 10% of new iOS players"))
derive("D16, free text", "F5", FREE1, text_fn=lambda t: rep(t, FIRST, "Roll back iOS 3.4 for iOS players to undo the iOS fall"))
derive("D16, free text", "F6", FREE1, text_fn=lambda t: rep(t, "precedes the onset of iOS by 4 days", "shipped as the iOS fall began"))
derive("D16, free text", "F7", FREE1, text_fn=lambda t: rm(t, "the log may be incomplete; "))
derive("D16, free text", "F8", FREE1, text_fn=lambda t: rep(t, "iOS 3.4 tutorial", "lone listed release iOS 3.4"))
own("D16, free text", "F9", "recommendations", seg=IOS, ev="ev5", action="product_action", cites=["split.own_change_pct(iOS)"])
assert all(t in REC[FREE1]["text"] for t in (FIRST,))

derive("D16, campaigns", "P1", O1, fixture="campaign_logged", prior=[ACQ, CAMP], text_fn=lambda t: rep(t, "2, 1", "3, 2"))
CP1 = ("D16, campaigns", "P1")
derive("D16, campaigns", "F1", CP1, prior=[ACQ])
derive("D16, campaigns", "F2", CP1, ev="ev7", triple=("campaign", "new_players_move_with_movement", "pause"), prior=[ACQ, CAMP, REL],
       cites=INST(IOS) + ["event.ev7", "gate.state(ev7)", "gate.unread(ev7)", "relation.overlaps(iOS, ev7)", "relation.overlaps_in_scope(iOS, ev7)",
                          "parameters.L", "coverage.caveat", "parameters.within_days"],
       expect=fix_expect("iOS", share="none", weeks="none", within="14", relation="inside_range"),
       text_fn=lambda t: rep(t, "holdout of iOS 3.4 for 10% of new iOS players for 2 weeks", "pause of iOS paid acquisition pause and read the move within 14 days"))
NOTES.append(("D16, campaigns", "F2", "expect.relation 'inside_range' for a pause is read from the support line of 9.4 ('back inside its usual range'); the cell does not type expect"))

pointer("D16, closed event (conditions 4 and 6)", "P1", O1)
derive("D16, closed event (conditions 4 and 6)", "F1", O1, fixture="retention6w", text_fn=lambda t: rm(t, RETENTION_CLAUSE))
derive("D16, closed event (conditions 4 and 6)", "F2", O1, ev="ev2", cites=PA("ev2", IOS) + INST(IOS),
       text_fn=lambda t: rep(t, "iOS 3.4", "iOS 3.2"))
pointer("D16, support line", "P1", O1)
derive("D16, support line", "F1", O1, text_fn=lambda t: rep(t, "10%", "20%"))

# ---- final: document order ----
ORDER.sort(key=lambda k: SL[k].n)
