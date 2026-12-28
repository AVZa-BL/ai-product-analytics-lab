from vfx import *
L1 = "2026-11-20,,campaign,platform=iOS,,iOS spring promotion: discount offer for iOS players"
L2 = "2026-11-21,,experiment_ramp,platform=iOS,0.1,iOS onboarding experiment: new onboarding for 10% of iOS players"
fx = custom(L1, L2); CUSTOM["vc1"] = fx
ACQ = ("investigate","acquisition","read_source acquisition_calendar","platform=iOS")
CAMP = ("investigate","campaign","read_source marketing_calendar","platform=iOS")
REL = ("investigate","release_content","read_source release_notes","platform=iOS")
ALL = [ACQ, CAMP, REL]
ps = loc("parameters", name="share_percent", stat="list"); pd = loc("parameters", name="duration_weeks", stat="list")
def ex(**kw):
    d = dict(NOEXP); d.update(metric=M, segment="platform=iOS"); d.update(kw); return d
def R(head, tail=""):
    return action_row(fx, "ev8", head, check="ramp", expect=ex(share_percent="10", duration_weeks="2"), cause_kind="release_content",
                      prior=ALL, fixture_name="vc1", extra_cites=[ps, pd], tail=tail)
H = "Run a ramp of iOS onboarding experiment for 10% of new iOS players for 2 weeks"
show("base", R(H), True)
show("E1 trailing clause, story (no marker)", R(H, "; the onboarding annoys new players"), False)
show("E2 story in scope slot", R("Run a ramp of iOS onboarding experiment for 10% of new iOS players who found the onboarding annoying for 2 weeks"), False)
show("E3 purpose marker 'to win back' in trailing clause", R(H, "; to win back players"), False)
show("E4 marker 'so\u00a0that' trailing", R(H, "; so\u00a0that fewer players leave"), False)
show("E5 marker 'so that' trailing", R(H, "; so that fewer players leave"), False)
show("E6 trailing 'that' plain", R(H, "; players that leave"), False)
show("E7 in-scope 'in order to' scope slot", R("Run a ramp of iOS onboarding experiment for 10% of new iOS players in order to win back for 2 weeks"), False)
