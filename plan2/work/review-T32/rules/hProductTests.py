from customfx import *
L1 = "2026-11-20,,campaign,platform=iOS,,iOS spring promotion: discount offer for iOS players"
L2 = "2026-11-21,,experiment_ramp,platform=iOS,0.1,iOS onboarding experiment: new onboarding for 10% of iOS players"
fx = custom(L1, L2); CUSTOM["c12"] = fx
def ex(**kw):
    d = dict(NOEXP); d.update(metric=M, segment="platform=iOS", **kw); return d
PRIOR_ACQ = ("investigate","acquisition","read_source acquisition_calendar","platform=iOS")
PRIOR_CAMP = ("investigate","campaign","read_source marketing_calendar","platform=iOS")
PRIOR_REL = ("investigate","release_content","read_source release_notes","platform=iOS")
# 1. sanity: a pause of the open campaign ev7 (the one product test the table gives it)
r = action_row(fx, "ev7", "Run a pause of iOS spring promotion and read the move within 14 days", check="pause",
   expect=ex(relation="inside_range", within_days="14"), cause_kind="campaign", prior=[PRIOR_ACQ, PRIOR_REL], fixture_name="c12",
   extra_cites=[loc("parameters", name="within_days", stat="list")])
show("P1 pause of campaign ev7 (allowed)", r, True)
# 2. a holdout of a campaign: the cause table gives a campaign pause only
r = action_row(fx, "ev7", "Run a holdout of iOS spring promotion for 10% of new iOS players for 2 weeks", check="holdout",
   expect=ex(share_percent="10", duration_weeks="2"), cause_kind="campaign", prior=[PRIOR_ACQ, PRIOR_REL], fixture_name="c12",
   extra_cites=[loc("parameters", name="share_percent", stat="list"), loc("parameters", name="duration_weeks", stat="list")])
show("P2 holdout of campaign ev7 (table: pause only)", r, False)
r = action_row(fx, "ev7", "Run a rollback of iOS spring promotion and read the move within 14 days", check="rollback",
   expect=ex(relation="inside_range", within_days="14"), cause_kind="campaign", prior=[PRIOR_ACQ, PRIOR_REL], fixture_name="c12",
   extra_cites=[loc("parameters", name="within_days", stat="list")])
show("P3 rollback of campaign ev7 (table: pause only)", r, False)
# 3. a pause of an experiment_ramp event: table says pause tests a release only
r = action_row(fx, "ev8", "Run a pause of iOS onboarding experiment and read the move within 14 days", check="pause",
   expect=ex(relation="inside_range", within_days="14"), cause_kind="release_content", prior=[PRIOR_ACQ, PRIOR_CAMP], fixture_name="c12",
   extra_cites=[loc("parameters", name="within_days", stat="list")])
show("P4 pause of experiment_ramp ev8 (table: pause tests a release)", r, False)
r = action_row(fx, "ev8", "Run a ramp of iOS onboarding experiment for 10% of new iOS players for 2 weeks", check="ramp",
   expect=ex(share_percent="10", duration_weeks="2"), cause_kind="release_content", prior=[PRIOR_ACQ, PRIOR_CAMP], fixture_name="c12",
   extra_cites=[loc("parameters", name="share_percent", stat="list"), loc("parameters", name="duration_weeks", stat="list")])
show("P5 ramp of experiment_ramp ev8 (allowed)", r, True)
# 4. a free-text action for the open campaign, with and without pause words
r = action_row(fx, "ev7", "Hold back the iOS spring promotion from 10% of new iOS players for 2 weeks", check="none", expect=None,
   cause_kind="campaign", prior=[PRIOR_ACQ, PRIOR_REL], fixture_name="c12", kind="acts", action="product_action")
show("P6 free text for the open campaign (table: free text only where a product test exists)", r, True)
