from vfx import *
import analyst_iv_diagnose.tables as tables
L1 = "2026-11-20,,campaign,platform=iOS,,iOS spring promotion: discount offer for iOS players"
L2 = "2026-11-21,,experiment_ramp,platform=iOS,0.1,iOS onboarding experiment: new onboarding for 10% of iOS players"
fx = custom(L1, L2); CUSTOM["vc1"] = fx
ACQ = ("investigate","acquisition","read_source acquisition_calendar","platform=iOS")
CAMP = ("investigate","campaign","read_source marketing_calendar","platform=iOS")
REL = ("investigate","release_content","read_source release_notes","platform=iOS")
ALL = [ACQ, CAMP, REL]
pw = loc("parameters", name="within_days", stat="list")
ps = loc("parameters", name="share_percent", stat="list"); pd = loc("parameters", name="duration_weeks", stat="list")
def ex(**kw):
    d = dict(NOEXP); d.update(metric=M, segment="platform=iOS"); d.update(kw); return d
def R(check, expect, head, cites, cause="release_content", ev_id="ev8"):
    return action_row(fx, ev_id, head, check=check, expect=expect, cause_kind=cause, prior=ALL, fixture_name="vc1", extra_cites=cites)
rb = "Run a rollback of iOS onboarding experiment and read the move within 14 days"
ho = "Run a ramp of iOS onboarding experiment for 10% of new iOS players for 2 weeks"
show("base rollback", R("rollback", ex(relation="inside_range", within_days="14"), rb, [pw]), True)
for seg in ("all", "platform=Android"):
    row = R("rollback", ex(relation="inside_range", within_days="14", segment=seg), rb, [pw])
    show(f"X expect.segment={seg}", row, False)
    rep = typed(row); s = rep.sentences[-1]
    print("    sentence.segment =", s.segment, "| support:", tables.support_line(s, fall=True))
show("base ramp", R("ramp", ex(share_percent="10", duration_weeks="2"), ho, [ps, pd]), True)
show("X ramp, relation inside_range", R("ramp", ex(share_percent="10", duration_weeks="2", relation="inside_range"), ho, [ps, pd]), False)
show("X ramp, within_days 14", R("ramp", ex(share_percent="10", duration_weeks="2", within_days="14"), ho, [ps, pd]), False)
show("X rollback, relation none", R("rollback", ex(relation="none", within_days="14"), rb, [pw]), False)
show("X rollback, relation outside_range", R("rollback", ex(relation="outside_range", within_days="14"), rb, [pw]), False)
show("X rollback, share_percent 10", R("rollback", ex(relation="inside_range", within_days="14", share_percent="10"), rb, [pw]), False)
show("X rollback, duration_weeks 2", R("rollback", ex(relation="inside_range", within_days="14", duration_weeks="2"), rb, [pw]), False)
