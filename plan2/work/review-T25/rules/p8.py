from lib import *
from tests.test_verify_gates import gates_of
IOS="platform=iOS"
PF=dict(fixture="partial_failed")
fx=h.fixture("partial_failed")
print([e.location for e in fx.ledger if 'data_through' in e.location or ('partial' in e.location)])
RR=[ck("partial_window"),wn("data_through"),wn("dates")]
rec=dict(section="recommendations",action="rerun_when_complete",metric=None,windows=None,segment=None)
probe("d7-rerun-pass","ok","The last day of the current window holds data until 2026-11-29 14:00 only, so rerun when 2026-11-29 is complete.",RR,**PF,**rec)
probe("d7-rerun-nocheck","D7","The last day of the current window holds data until 2026-11-29 14:00 only, so rerun when 2026-11-29 is complete.",[wn("data_through"),wn("dates")],**PF,**rec)
probe("d7-rerun-wrongdate","refuse","The last day of the current window holds data until 2026-11-29 14:00 only, so rerun when 2026-11-30 is complete.",RR,**PF,**rec)
probe("d7-rerun-wrongtime","refuse","The last day of the current window holds data until 2026-11-29 18:00 only, so rerun when 2026-11-29 is complete.",RR,**PF,**rec)
probe("d7-fixtracking-for-partial","D16","Fix the tracking: the check partial window failed.",[ck("partial_window")],**PF,**{**rec,"action":"fix_tracking"})
probe("d7-monitor-after-fail","D16","Monitor the check partial window.",[ck("partial_window")],**PF,**{**rec,"action":"monitor"})
probe("d7-hypothesis-after-fail","D7","Fewer new iOS players is one hypothesis for the iOS fall.",[ck("partial_window")],**PF,section="reasons",kind="hypothesis",segment=IOS,cause_kind="acquisition",check="read_source acquisition_calendar",metric=None,windows=None)
probe("d7-describes-withheld","D1","Daily active players fell 7.99%.",[mv("change_pct")],**PF)
probe("d7-describes-check","refuse","The check partial window failed, so Daily active players fell 7.99%.",[ck("partial_window")],**PF,section="what_moved")
probe("d7-describes-check-ok","ok","The check partial window could not be run.",[ck("partial_window")],**PF,section="what_moved")
probe("d7-investigate-after-fail","refuse","Read the acquisition calendar for iOS: iOS fell 12.07%.",[ck("partial_window")],**PF,section="recommendations",kind="hypothesis",action="investigate",segment=IOS,cause_kind="acquisition",check="read_source acquisition_calendar")
probe("d7-provide-data-after-fail","ok","The check partial window could not be run; data_through in the header would clear it.",[ck("partial_window")],**PF,**{**rec,"action":"provide_data"})
probe("d7-product-action","refuse","Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks.",[ck("partial_window")],**PF,section="recommendations",kind="hypothesis",action="run_check",segment=IOS,cause_kind="release_content",check="holdout")
# D8 with edited gates
for pos,n,p in [("within",12,"769/10000"),("edge",12,"769/10000"),("beyond_all",3,"1/3"),("beyond_all",4,"1/5"),("beyond_all",12,"769/10000")]:
    from fractions import Fraction
    g=gates_of(position=pos,n=n,p_min=Fraction(p))
    exp = "ok" if (pos=="beyond_all" and n>=4) else "D8"
    probe(f"d8-hyp-{pos}-n{n}",exp,"Fewer new iOS players is one hypothesis for the iOS fall of -12.07%.",[OWNIOS:=sp("platform",IOS,"own_change_pct"),sp("platform",IOS,"share_of_change")],section="reasons",kind="hypothesis",segment=IOS,cause_kind="acquisition",predicts="segment_holds_movement",check="read_source acquisition_calendar",gates=g)
# investigate with within
g=gates_of(position="within",n=12,p_min=Fraction(833,10000))
probe("d8-investigate-split_by-within","refuse","Split the change by platform: iOS fell 12.07%.",[sp("platform",IOS,"own_change_pct")],section="recommendations",action="investigate",check="split_by platform",segment=IOS,gates=g)
g=gates_of(position="beyond_all",n=3,p_min=Fraction(1,4))
probe("d8-investigate-split_by-short","ok","Split the change by platform: iOS fell 12.07%.",[sp("platform",IOS,"own_change_pct")],section="recommendations",action="investigate",check="split_by platform",segment=IOS,gates=g)
probe("d8-investigate-readsource-short","D8","Read the acquisition calendar for iOS: iOS fell 12.07%.",[sp("platform",IOS,"own_change_pct")],section="recommendations",kind="hypothesis",action="investigate",check="read_source acquisition_calendar",segment=IOS,cause_kind="acquisition",gates=g)
probe("d8-provide-data-short","ok","A 5% level needs 19 earlier changes and there are 12.",[pm("p_reference"),rg("five_percent_n"),rg("n")],section="recommendations",action="provide_data",gates=g)
probe("d8-provide-data-fine","D8","A 5% level needs 19 earlier changes and there are 12.",[pm("p_reference"),rg("five_percent_n"),rg("n")],section="recommendations",action="provide_data",gates=gates_of(position="beyond_all",n=12,p_min=Fraction(769,10000)))
probe("d8-provide-data-pmin-high","ok","A 5% level needs 19 earlier changes and there are 12.",[pm("p_reference"),rg("five_percent_n"),rg("n")],section="recommendations",action="provide_data",gates=gates_of(position="beyond_all",n=12,p_min=Fraction(6,100)))
probe("d8-monitor-within","ok","The change of the base window, 0.14%, is within the range of the 11 earlier changes; the smallest p this check can give with 11 earlier changes is 0.0833.",[rg("current","W0"),rg("n","W0"),rg("p_min","W0"),lk("m")],section="recommendations",action="monitor",windows="W0",gates=gates_of(position="within",n=11,p_min=Fraction(833,10000)))
