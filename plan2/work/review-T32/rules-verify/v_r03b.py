from vfx import *
L1 = "2026-11-20,,campaign,platform=iOS,,iOS spring promotion: discount offer for iOS players"
L2 = "2026-11-21,,experiment_ramp,platform=iOS,0.1,iOS onboarding experiment: new onboarding for 10% of iOS players"
fx = custom(L1, L2); CUSTOM["vc1"] = fx
for g in fx.gates.events:
    if g.ev in ("ev5","ev7","ev8"):
        print(g.ev, g.kind, [(r.ev, r.cause_kind, r.fit.state, r.sources) for r in g.rivals])
def ex(**kw):
    d = dict(NOEXP); d.update(metric=M, segment="platform=iOS", **kw); return d
ACQ = ("investigate","acquisition","read_source acquisition_calendar","platform=iOS")
CAMP = ("investigate","campaign","read_source marketing_calendar","platform=iOS")
REL = ("investigate","release_content","read_source release_notes","platform=iOS")
ALL = [ACQ, CAMP, REL]
pw = loc("parameters", name="within_days", stat="list")
ps = loc("parameters", name="share_percent", stat="list"); pd = loc("parameters", name="duration_weeks", stat="list")
def P(label, ev_id, head, check, expect, cause_kind, extra, want):
    r = action_row(fx, ev_id, head, check=check, expect=expect, cause_kind=cause_kind, prior=ALL, fixture_name="vc1", extra_cites=extra)
    show(label, r, want)
read = lambda n: ex(relation="inside_range", within_days="14")
sh = ex(share_percent="10", duration_weeks="2")
P("Q1 pause of campaign ev7 (table allows)", "ev7", "Run a pause of iOS spring promotion and read the move within 14 days", "pause", read(0), "campaign", [pw], True)
P("Q2 holdout of campaign ev7 (table: pause only)", "ev7", "Run a holdout of iOS spring promotion for 10% of new iOS players for 2 weeks", "holdout", sh, "campaign", [ps,pd], False)
P("Q3 rollback of campaign ev7 (table: pause only)", "ev7", "Run a rollback of iOS spring promotion and read the move within 14 days", "rollback", read(0), "campaign", [pw], False)
P("Q4 ramp of campaign ev7", "ev7", "Run a ramp of iOS spring promotion for 10% of new iOS players for 2 weeks", "ramp", sh, "campaign", [ps,pd], False)
P("Q5 pause of experiment_ramp ev8 (table: pause=release only)", "ev8", "Run a pause of iOS onboarding experiment and read the move within 14 days", "pause", read(0), "release_content", [pw], False)
P("Q6 ramp of experiment_ramp ev8 (allowed)", "ev8", "Run a ramp of iOS onboarding experiment for 10% of new iOS players for 2 weeks", "ramp", sh, "release_content", [ps,pd], True)
P("Q7 rollback of experiment_ramp ev8 (allowed)", "ev8", "Run a rollback of iOS onboarding experiment and read the move within 14 days", "rollback", read(0), "release_content", [pw], True)
