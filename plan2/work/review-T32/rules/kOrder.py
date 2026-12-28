from lib import *
R = rows("reasons")
for r in R:
    if r["id"].startswith("D16-free"):
        print(r["id"], r["ok"], r["fixture"], r["why"][:60], r["prior"][:2])
FREE = next(r for r in R if r["id"]=="D16-free" and r["ok"])
print(FREE["fixture"], FREE["prior"], FREE["event"], FREE["cause_kind"], FREE["action"], FREE["kind"], FREE["section"])
print(FREE["text"])
ACQ = ["investigate","acquisition","read_source acquisition_calendar","platform=iOS"]
CAMP = ["investigate","campaign","read_source marketing_calendar","platform=iOS"]
REL = ["investigate","release_content","read_source release_notes","platform=iOS"]
def with_prior(row, prior, fixture=None):
    d = dict(row, prior=prior)
    if fixture: d["fixture"]=fixture
    return d
show("O1 free base", FREE, True)
show("O2 free no prior at all", with_prior(FREE, []), False)
show("O3 free prior acquisition only on campaign_logged", with_prior(FREE, [ACQ], "campaign_logged"), False)
show("O4 free prior acq+camp on campaign_logged (counts differ 3,2) ", with_prior(FREE, [ACQ, CAMP], "campaign_logged"), None)
show("O5 prior acquisition with wrong source (marketing_calendar)", with_prior(FREE, [["investigate","acquisition","read_source marketing_calendar","platform=iOS"]]), False)
show("O6 prior acquisition 'read_source store_listing_history' (registered)", with_prior(FREE, [["investigate","acquisition","read_source store_listing_history","platform=iOS"]]), True)
show("O7 prior acquisition segment all", with_prior(FREE, [["investigate","acquisition","read_source acquisition_calendar","all"]]), False)
show("O8 prior acquisition 'audit_source acquisition_calendar'", with_prior(FREE, [["investigate","acquisition","audit_source acquisition_calendar","platform=iOS"]]), False)
show("O9 prior acquisition 'read_source acquisition_calendar' + extra unrelated release prior", with_prior(FREE, [ACQ, REL]), True)
show("O10 prior has action investigate but cause_kind none", with_prior(FREE, [["investigate","none","read_source acquisition_calendar","platform=iOS"]]), False)
show("O11 free-text for closed event ev2", dict(FREE, event="ev2", text=FREE["text"].replace("iOS 3.4","iOS 3.2")), False)
show("O12 free-text for holiday ev6", dict(FREE, event="ev6", text=FREE["text"].replace("iOS 3.4","US Thanksgiving"), cause_kind="holiday"), False)
show("O13 free-text, cause_kind of rival (acquisition) declared", dict(FREE, cause_kind="acquisition"), False)
show("O14 free-text, cause_kind none", dict(FREE, cause_kind="none"), None)
show("O15 free-text kind hypothesis with action product_action", dict(FREE, kind="hypothesis", predicts="segment_holds_movement"), False)
show("O16 typed holdout check carried by kind acts", dict(FREE, check="holdout"), False)
show("O17 free-text predicts set", dict(FREE, predicts="segment_holds_movement"), False)
show("O18 free-text action in section reasons", dict(FREE, section="reasons"), None)
