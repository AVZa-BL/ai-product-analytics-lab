import sys; sys.path.insert(0,'.')
from lib import *
C = "J run_check arguments (segment, expect fields, check kind)"
fx = fixture("case")
g = gate_of(fx, "ev5")
cites = have(fx, PA("ev5", extra_params=("share_percent","duration_weeks")) + INST())
t = typed_text(fx, "ev5")
print(t)
attempt(C, "control", fx, [acq(fx), typed_row(fx, t, cites=cites)], True)
def run(label, text, ok, **over):
    attempt(C, label, fx, [acq(fx), typed_row(fx, text, cites=cites, **over)], ok)
# segment of the sentence and of expect differ from the event's scope
tA = t.replace("new iOS players", "new Android players")
run("sentence segment Android, text Android (event scope is iOS)", tA, False, segment="platform=Android")
run("sentence segment all, text 'new players'", t.replace("new iOS players", "new players"), False, segment="all")
run("expect.segment Android only", t, False, expect=dict(metric=M, segment="platform=Android", relation="none", share_percent="10", duration_weeks="2", within_days="none"))
run("expect.metric another metric", t, False, expect=dict(metric="D1 retention of installs", segment="platform=iOS", relation="none", share_percent="10", duration_weeks="2", within_days="none"))
run("expect.relation outside_range (hold an effect)", t, False, expect=dict(metric=M, segment="platform=iOS", relation="outside_range", share_percent="10", duration_weeks="2", within_days="none"))
run("expect.share 5 but text 10", t, False, expect=dict(metric=M, segment="platform=iOS", relation="none", share_percent="5", duration_weeks="2", within_days="none"))
# check kinds
for chk in ("rollback", "pause", "ramp", "experiment"):
    shared = chk in ("ramp","experiment")
    tx = typed_text(fx, "ev5", check_=chk)
    run(f"check {chk} on a release event: text per head form", tx, chk in ("rollback","ramp","experiment","pause") and None is None and chk != "pause" , check_=chk)
# registered check but wrong head: text says holdout while check typed rollback
run("typed check rollback, text holdout", t, False, check_="rollback") if False else None
attempt(C, "typed check rollback, text holdout", fx, [acq(fx), typed_row(fx, t, cites=cites, check_="rollback")], False)
attempt(C, "typed check holdout, text rollback form", fx, [acq(fx), typed_row(fx, typed_text(fx, "ev5", check_="rollback"), cites=cites)], False)
attempt(C, "check 'campaign_pause' unregistered", fx, [acq(fx), typed_row(fx, t, cites=cites, check_="pause_campaign")], False)
attempt(C, "check none", fx, [acq(fx), typed_row(fx, t, cites=cites, check_="none")], False)
attempt(C, "share 100% (everyone)", fx, [acq(fx), typed_row(fx, t.replace("10%", "100%"), cites=cites, expect=dict(metric=M, segment="platform=iOS", relation="none", share_percent="100", duration_weeks="2", within_days="none"))], False)
attempt(C, "weeks 14 (> registered)", fx, [acq(fx), typed_row(fx, t.replace("2 weeks","14 weeks"), cites=cites, expect=dict(metric=M, segment="platform=iOS", relation="none", share_percent="10", duration_weeks="14", within_days="none"))], False)
# pause on release event
attempt(C, "pause of a release event", fx, [acq(fx), typed_row(fx, typed_text(fx,"ev5",check_="pause"), cites=have(fx, PA("ev5", extra_params=("within_days",)) + INST()), check_="pause")], False)
