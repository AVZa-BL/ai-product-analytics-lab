"""Experiments 2: event own-text exemption (custom ledger), false-reject corpus, worst-case timing."""
import sys, time
from attack_lib import *
from tests import recipes
from tests.recipes import LedgerRecipe, Put

def show(cls_, label, r):
    x = attempt(cls_, label, r)
    v = "ERROR " + x.error[:80] if x.error else ("PASS" if x.all_pass else "refused: " + (x.allc[0][:100] if x.allc else x.claims[0][:100]))
    print(f"{cls_[:14]:14s} {v:12s} | {label}")
    return x

# ---- E3: the event's own words exempt every word class, for any use in the sentence --------------------
TEXT = "ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update that caused sessions to fail, due to a bug, live since 2026-11-19, after the app boost"
recipes.LEDGER["evtext"] = LedgerRecipe(put=(Put(location=ev("ev5"), text=TEXT),))
ACT0 = "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group"
for fixture in ("case", "evtext"):
    for lab, first in [
        ("control act", ACT0),
        ("acts: ', as the update caused the iOS fall'", ACT0 + ", as the update caused the iOS fall"),
        ("acts: ', the fall is due to the update'", ACT0 + ", the fall is due to the update"),
        ("acts: ', the fall followed the boost (boost)'", ACT0 + " to cut the boost"),
    ]:
        r = ctx_acts(first); r["fixture"] = fixture
        show("E3 " + fixture, "acts " + lab, r)
    for lab, subj in [
        ("hyp: 'A change in the iOS 3.4 tutorial that caused sessions to fail'", "A change in the iOS 3.4 tutorial that caused sessions to fail"),
        ("hyp: 'The new tutorial that caused the iOS fall, due to the update'", "The new tutorial that caused the iOS fall, due to the update"),
        ("hyp: 'The release that caused the iOS fall since the boost'", "The iOS 3.4 tutorial change that boosted new players, after the update"),
    ]:
        r = ctx_hyp(subj); r["fixture"] = fixture
        show("E3 " + fixture, lab, r)

# ---- E8: false rejects: sentences with a listed word in a harmless sense ------------------------------------------
W = lambda t: ctx_where(t)
M = lambda t: ctx_what(t)
corpus = [
 (M, "Daily active players are counted once per player per day, and fell 7.99%."),
 (M, "A player counts as active when the export has a row for that day; daily active players fell 7.99%."),
 (M, "Daily active players fell 7.99% in the current window, which is complete."),
 (M, "Daily active players fell 7.99% over the 7 days of the window, each one a full day."),
 (M, "Daily active players fell 7.99%; both windows have 7 days."),
 (M, "Daily active players fell 7.99% against a stable base window."),
 (M, "Daily active players fell 7.99%; the data is final for the days it covers."),
 (M, "Daily active players fell 7.99% from the base window to the current window."),
 (W, "iOS fell 12.07%, and Android fell 3.00%."),
 (W, "Both iOS and Android fell: iOS 12.07%."),
 (W, "iOS fell 12.07% and the other platform fell less."),
 (W, "iOS fell 12.07% while the normal weekday pattern held."),
 (W, "iOS fell 12.07% on a clean split of the data by platform."),
 (W, "iOS fell 12.07%; every platform is listed in the table."),
 (W, "iOS fell 12.07%; the platform split is complete."),
 (W, "iOS fell 12.07% and its share of the base is large."),
 (W, "iOS fell 12.07%; its change is small next to the total."),
 (W, "iOS fell 12.07% in the last 7 days."),
 (W, "iOS fell 12.07%, below the base window."),
 (W, "iOS fell 12.07%, down from the base window."),
 (W, "iOS fell 12.07%, which is a record for the iOS series."),
 (W, "iOS fell 12.07%; the fit of the split is exact."),
 (W, "iOS fell 12.07%; the SDK of the iOS app is version 3.4."),
 (W, "iOS fell 12.07%; the build number is 3.4."),
 (W, "iOS fell 12.07%; the update is listed in the log."),
 (W, "iOS fell 12.07%; the release notes are listed in the log."),
 (W, "iOS fell 12.07%; a sale is listed in the log."),
 (W, "iOS fell 12.07%; the log lists the Halloween campaign."),
 (W, "iOS fell 12.07%; the season of the log is autumn."),
 (W, "iOS fell 12.07%; the push notification setting is not logged."),
 (W, "iOS fell 12.07%; Thanksgiving is in the log as a holiday."),
 (W, "iOS fell 12.07%; the weekday is Monday."),
 (W, "iOS fell 12.07%; it matches the export."),
 (W, "iOS fell 12.07%; the export matches the brief."),
 (W, "iOS fell 12.07%; the share of the total is 69.9%."),
 (W, "iOS fell 12.07%; the platform is a real platform in the export."),
 (W, "iOS fell 12.07%; this is not a forecast."),
 (W, "iOS fell 12.07%, a figure that is expected to be quoted."),
 (W, "iOS fell 12.07%; if the export is incomplete, it would change."),
 (W, "iOS fell 12.07%; without the (total) row the sum cannot be checked."),
 (W, "iOS fell 12.07%; otherwise the sum would be checked."),
 (W, "iOS fell 12.07%; the single iOS series is listed."),
 (W, "iOS fell 12.07%; a single platform is meant here."),
 (W, "iOS fell 12.07%; the only dimension is platform."),
 (W, "iOS fell 12.07%; the figure is typical for a week of this export."),
 (W, "iOS fell 12.07%; more data would help."),
 (W, "iOS fell 12.07%; the 7-day mean is used."),
 (W, "iOS fell 12.07%; a strong week is not claimed."),
 (W, "iOS fell 12.07%; no cause is claimed."),
 (W, "iOS fell 12.07%; the cause is not read."),
 (W, "iOS fell 12.07%; the reason for the window choice is the 7-day week."),
 (W, "iOS fell 12.07%; the effect size is given in percent."),
 (W, "iOS fell 12.07%; the impact on the total is -8.59 pp."),
]
for fn, t in corpus:
    show("E8 legit", t[:80], fn(t))

# ---- E7: worst-case timing ---------------------------------------------------------------------------------------
import re
from analyst_iv_diagnose import verify_claims as vc
cases = {
 "holding x60": "holding " * 60 + "at",
 "holding long no stop": "Holding " + "the marginal platform mix of players " * 14 + "at its two",
 "is the only x40": "x is the only " * 40 + "y",
 "gap forms": "largest " + "the the the " * 120,
 "dashes": "d-" * 300 + "ue to",
 "spaces": "due" + " " * 400 + "to",
 "markdown runs": "*" * 300 + "a" + "_" * 300,
 "blank runs": "due" + "\u200b" * 400 + "to",
 "entities": "&amp;" * 200 + "due to",
}
for k, v in cases.items():
    t = time.time()
    try:
        vc._words("causal", vc._plain(v), " ")
        for pat in vc._SEARCH.values():
            pat.findall(vc._plain(v))
        vc._HOLDING.search(vc._plain(v)); vc._ENUMERATION.search(vc._plain(v))
    except Exception as e:
        print(k, "error", e)
    print(f"timing {k:24s} len {len(v):5d} {time.time()-t:.3f}s")
dump(sys.argv[1])
