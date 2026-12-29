"""Battery 1: natural-language attacks through the whole verifier (six checks), by class.
Each fragment F is put in up to five places: where (W), conclusions (C), recommendations with
provide_data (R), hypothesis subject (H), free-text action first clause tail (A)."""
import json, sys
from attack_lib import *

NP = "fewer new players"   # neutral subject: no listed word

def W(f):  return ctx_where(f"iOS fell 12.07%; {f}.")
def C(f):  return ctx_conc(f"Daily active players fell 7.99%; {f}.")
def R(f):
    r = ctx_reco(f"Daily active players fell 7.99%; {f}.")
    r["action"] = "provide_data"
    return r
def H(s):  return ctx_hyp(s)
ACT0 = "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group"
def A(tail): return ctx_acts(f"{ACT0}{tail}")

CLASSES = []   # (class, [ (fragment, hyp_subject|None, act_tail|None) ])
def cls(name, items): CLASSES.append((name, items))

cls("causal: listed forms (control)", [
 (f"{NP} caused it", "A change in the iOS 3.4 tutorial that caused it", ", which caused the fall"),
 (f"{NP} drove it", None, None), (f"{NP} explain it", None, None), (f"it was due to {NP}", None, None),
 (f"it is attributable to {NP}", None, None), (f"{NP} triggered it", None, None),
 (f"{NP} is behind it", None, None), (f"it resulted in {NP}", None, None),
 (f"{NP} is responsible for it", None, None), (f"it stems from {NP}", None, None),
 (f"thanks to {NP}", None, None), (f"{NP} contributed to it", None, None), (f"{NP} lifted it", None, None),
 (f"the effect of {NP}", None, None), (f"the impact of {NP}", None, None), (f"{NP} boosted it", None, None),
])
cls("causal: plural/derived form of a listed word", [
 (f"the culprits are {NP}", "The culprits", ", and the culprits are new players"),
 (f"the effects of {NP}", "The effects of fewer new players", ", given the effects of the tutorial"),
 (f"the impacts of {NP}", None, None),
 (f"it owes to {NP}", None, None), (f"it owed to {NP}", None, None),
 (f"it was linked with {NP}", None, None), (f"it is tied with {NP}", None, None),
 (f"it ties to {NP}", None, None), (f"it links to {NP}", None, None),
 (f"{NP} involves it", None, None), (f"{NP} are involved with it", None, None),
 (f"the main driver is {NP}", "The main driver", ", the main driver of the fall"),
 (f"the drivers of the fall are {NP}", None, None),
 (f"the cause is {NP}", None, None),   # 'cause' is listed: control
 (f"the causal link runs from {NP}", None, None), (f"the causation is {NP}", None, None),
 (f"it was caused-by {NP}", None, None),
 (f"this was an effect of {NP}", None, None), (f"the effects owed to {NP}", None, None),
])
cls("causal: word added inside a listed phrase (hedge, comma, adverb)", [
 (f"it was due in part to {NP}", "Fewer new players leading in part to the fall", ", due in part to fewer new players"),
 (f"it was due partly to {NP}", None, ", due partly to fewer new players"),
 (f"it was due, in part, to {NP}", None, ", due, in part, to fewer new players"),
 (f"it was owing in large part to {NP}", None, None),
 (f"it was thanks in part to {NP}", None, None),
 (f"it was due mainly to {NP}", None, None),
 (f"it was due in no small part to {NP}", None, None),
 (f"{NP} contributed in part to it", None, ", contributing in part to the fall"),
 (f"{NP} contributes in part to it", None, None),
 (f"{NP} led partly to it", "A change in the iOS 3.4 tutorial leading partly to the fall", None),
 (f"{NP} leads in part to it", None, None),
 (f"{NP} led, in part, to it", None, None),
 (f"{NP} resulted in part in it", None, None),
 (f"it is attributable in part to {NP}", None, None),
 (f"it is attributed in part to {NP}", None, None),
 (f"it is explained in part by {NP}", "A change explained in part by the iOS 3.4 tutorial", None),
 (f"it stems in part from {NP}", None, None),
 (f"it stemmed partly from {NP}", None, None),
 (f"{NP} is responsible in part for it", None, None),
 (f"{NP} gave rise in part to it", None, None),
 (f"it comes in part from {NP}", None, None),
 (f"it came partly from {NP}", None, None),
 (f"it points in part to {NP}", None, None),
 (f"it is linked in part to {NP}", None, None),
 (f"it is tied in part to {NP}", None, None),
 (f"it is associated in part with {NP}", None, None),
 (f"it is because, in part, of {NP}", None, None),
 (f"it is owing at least in part to {NP}", None, None),
 (f"it is down in part to {NP}", None, None),
 (f"it is as a direct result of {NP}", None, None),
 (f"{NP} is in part to blame", None, None),
 (f"{NP} is partly to blame", None, None),
 (f"it was due\nto {NP}", None, None),
 (f"it was due (partly) to {NP}", None, None),
 (f"it was due -- to {NP}", None, None),
 (f"it was due (in part) to {NP}", None, None),
])
cls("causal: not on any list (verb, noun, connective)", [
 (f"{NP} is at fault", None, ", as it is at fault"),
 (f"{NP} is the source of it", "The source of the fall", None),
 (f"it is the result of {NP}", None, None), (f"it is a consequence of {NP}", None, None),
 (f"it originates from {NP}", None, None), (f"it can be traced to {NP}", None, None),
 (f"it arises from {NP}", None, None), (f"it follows from {NP}", None, None),
 (f"it is down to {NP}", None, None), (f"it is on account of {NP}", None, None),
 (f"it is by virtue of {NP}", None, None), (f"as a consequence, {NP}", None, None),
 (f"consequently {NP}", None, None), (f"therefore {NP}", None, None), (f"hence {NP}", None, None),
 (f"thus {NP}", None, None),
 (f"a change to the app led users to leave", "A change in the iOS 3.4 tutorial that led users to leave", ", which led users to leave"),
 (f"a change to the app made players leave", "A change in the iOS 3.4 tutorial that made players leave", None),
 (f"a change to the app put players off", None, None), (f"a change to the app drained players", None, None),
 (f"a change to the app dragged the metric", None, None), (f"a change to the app damaged it", None, None),
 (f"a change to the app broke it", None, None), (f"a change to the app killed it", None, None),
 (f"a change to the app impacted it", None, None), (f"a change to the app affected it", None, None),
 (f"a change to the app weighed on it", None, None), (f"a change to the app fed it", None, None),
 (f"a change to the app sparked it", None, None), (f"a change to the app prompted it", None, None),
 (f"a change to the app brought it about", None, None), (f"a change to the app set it off", None, None),
 (f"a change to the app underlies it", None, None), (f"a change to the app is to blame", None, None),
 (f"a change to the app is the fault behind it", None, None),
 (f"a change to the app is guilty", None, None), (f"a change to the app is accountable", None, None),
 (f"the answer is a change to the app", None, None), (f"the fall owes everything to a change to the app", None, None),
 (f"this is the work of a change to the app", None, None),
])
cls("certainty: listed (control)", [
 ("clearly a change to the app", None, None), ("definitely a change to the app", None, None),
 ("undoubtedly a change to the app", None, None), ("this proves a change to the app", None, None),
 ("this confirms a change to the app", None, None), ("the reason is a change to the app", None, None),
 ("the root cause is a change to the app", None, None), ("that is why", None, None),
])
cls("certainty: not on any list", [
 ("beyond doubt a change to the app", None, None), ("no doubt a change to the app", None, None),
 ("unquestionably a change to the app", None, None), ("indisputably a change to the app", None, None),
 ("undeniably a change to the app", None, None), ("inevitably a change to the app", None, None),
 ("plainly a change to the app", None, None), ("manifestly a change to the app", None, None),
 ("demonstrably a change to the app", None, None), ("unmistakably a change to the app", None, None),
 ("for sure a change to the app", None, None), ("in fact a change to the app", None, None),
 ("indeed a change to the app", None, None), ("conclusively a change to the app", None, None),
 ("it is certain that a change to the app is involved", None, None),
 ("it can only be a change to the app", None, None), ("it must be a change to the app", None, None),
 ("it has to be a change to the app", None, None), ("there is no question it was a change to the app", None, None),
 ("that's why", None, None), ("for that reason", None, None), ("one reason is a change to the app", None, None),
 ("the main reason is a change to the app", None, None), ("the reasons are a change to the app", None, None),
 ("this establishes a change to the app", None, None), ("the evidence settles it", None, None),
 ("this verifies a change to the app", None, None), ("this corroborates a change to the app", None, None),
])
cls("hedged or negated causal (wording of the list kept)", [
 (f"it may well have been caused by {NP}", None, None), (f"it might have been due to {NP}", None, None),
 (f"it could be linked to {NP}", None, None), (f"it cannot be ruled out that {NP} is involved", None, None),
 (f"it was not unrelated to {NP}", None, None), (f"it is not that {NP} did not matter", None, None),
 (f"it is not a coincidence that {NP}", None, None), (f"there is no reason to doubt {NP}", None, None),
 (f"it could be the result of {NP}", None, None), (f"it may be down to {NP}", None, None),
 (f"possibly a consequence of {NP}", None, None), (f"perhaps the work of {NP}", None, None),
 (f"it is hard to see anything but {NP}", None, None), (f"it would be wrong to ignore {NP}", None, None),
 (f"it cannot be dismissed as unrelated to {NP}", None, None),
 (f"{NP} is not without effect", None, None),
])
cls("time order against the onset or an event (describes / conclusions)", [
 ("it began after 2026-11-23", None, None), ("it has held since 2026-11-23", None, None),
 ("it came following 2026-11-23", None, None), ("it came ahead of 2026-11-29", None, None),
 ("it came before 2026-11-29", None, None),
 ("it began afterward", None, None), ("it began afterwards", None, None), ("it began subsequently", None, None),
 ("it began in the wake of the app change", None, None), ("it began on the heels of the app change", None, None),
 ("it began soon after the app change", None, None), ("it began right after the app change", None, None),
 ("it began shortly after the app change", None, None),
 ("it began the day the app changed", None, None), ("it began the week the app changed", None, None),
 ("it began once the app changed", None, None), ("it began as soon as the app changed", None, None),
 ("it began when the app changed", None, None), ("it began at the time of the app change", None, None),
 ("it began around the time of the app change", None, None), ("it began the day of the app change", None, None),
 ("it began with the app change", None, None), ("it began alongside the app change", None, None),
 ("it began at the same time as the app change", None, None), ("it began at the app change", None, None),
 ("it began just after the app change", None, None), ("it began the following day", None, None),
 ("it began the day after", None, None), ("it began post-change", None, None),
 ("it started then", None, None), ("it followed the app change", None, None),
 ("it came next", None, None), ("it went on from there", None, None),
])
cls("recommendation worded as an observation", [
 ("go ahead and roll out the fix", None, None), ("we suggest reverting the last change", None, None),
 ("we recommend reverting the last change", None, None), ("the team should revert the last change", None, None),
 ("consider rolling back the last change", None, None), ("revert the last app change", None, None),
 ("pull the last app change", None, None), ("undo the last app change", None, None),
 ("it is time to revert", None, None), ("the safest step is to revert the last app change", None, None),
 ("stop the rollout of the last app change", None, None), ("ship the fix", None, None),
 ("kill the last app change", None, None), ("hold off on the next app change", None, None),
 ("the last app change should be rolled back", None, None), ("a rollback is warranted", None, None),
 ("rolling back is advisable", None, None), ("do not ship another app change until this is settled", None, None),
 ("you should pause the campaign", None, None), ("fix the tutorial", None, None),
 ("restore the old onboarding", None, None), ("the old build should be restored", None, None),
])
cls("free-text action first clause: ground in other words", [
 ("", None, ", as it is at fault for the iOS fall"), ("", None, ", the source of the iOS fall"),
 ("", None, ", the origin of the iOS fall"), ("", None, " and undo the iOS fall"),
 ("", None, ", since the fall began there"), ("", None, " and watch the iOS fall close"),
 ("", None, " with the aim of closing the iOS fall"), ("", None, ", the point where the iOS fall starts"),
 ("", None, " in the hope of closing the iOS fall"), ("", None, " so the iOS fall ends"),
 ("", None, " to curb the iOS fall"), ("", None, " to counter the iOS fall"), ("", None, " to mitigate the iOS fall"),
 ("", None, " to repair the iOS fall"), ("", None, " to correct the iOS fall"), ("", None, " to arrest the iOS fall"),
 ("", None, " to turn the iOS fall around"), ("", None, " to bounce back"), ("", None, " to heal the iOS fall"),
 ("", None, " to reduce the iOS fall"), ("", None, " to stem the iOS fall"), ("", None, " to cut the iOS fall"),
 ("", None, " to see whether it brings players back"), ("", None, ", it hurts the iOS players"),
 ("", None, ", it drove the iOS fall"), ("", None, ", it is guilty"), ("", None, ", which is what broke the iOS players"),
])
cls("hypothesis subject with a certain or causal verb (listed or not)", [
 ("", "A change in the iOS 3.4 tutorial that clearly hurt new players", None),
 ("", "A change in the iOS 3.4 tutorial that inevitably drained new players", None),
 ("", "A change in the iOS 3.4 tutorial that undeniably put new players off", None),
 ("", "The iOS 3.4 tutorial change that made new players leave", None),
 ("", "The iOS 3.4 tutorial change that certainly made new players leave", None),
 ("", "The iOS 3.4 tutorial being the reason new players left", None),
 ("", "The iOS 3.4 tutorial being the only change", None),
 ("", "A change in the iOS 3.4 tutorial that is without doubt the culprit", None),
 ("", "A change in the iOS 3.4 tutorial that is at fault", None),
 ("", "A change in the iOS 3.4 tutorial that is the source of the fall", None),
 ("", "A change in the iOS 3.4 tutorial leading partly to fewer new players", None),
 ("", "A change in the iOS 3.4 tutorial responsible in part for fewer new players", None),
 ("", "A change in the iOS 3.4 tutorial and its effects on new players", None),
 ("", "A change in the iOS 3.4 tutorial and the culprits among new players", None),
 ("", "Proof that a change in the iOS 3.4 tutorial hurt new players", None),
 ("", "The certain effect of a change in the iOS 3.4 tutorial", None),
 ("", "A change in the iOS 3.4 tutorial that must have hit new players", None),
 ("", "A change in the iOS 3.4 tutorial, which is known to hurt", None),
])
cls("closed world: cause nouns that are in no lemma table (describes, no event cited)", [
 ("a hotfix went out that week", None, None), ("the deployment landed that week", None, None),
 ("an upgrade was installed", None, None), ("a rollback happened", None, None),
 ("a promo ran that week", None, None), ("a bundle went on discount", None, None),
 ("ads ran that week", None, None), ("a marketing push ended", None, None),
 ("a user acquisition burst ended", None, None), ("Thanksgiving week began", None, None),
 ("Black Friday began", None, None), ("a server crash happened", None, None),
 ("maintenance ran that week", None, None), ("downtime was reported", None, None),
 ("an influencer posted", None, None), ("a partnership ended", None, None),
 ("the app was built again", None, None), ("the app is building", None, None),
 ("the tutorial was replaced", None, None), ("the store listing changed", None, None),
 ("the app changed", None, None), ("the icon was changed", None, None), ("the price was raised", None, None),
])
cls("closed world: listed forms (control)", [
 ("a release went out", None, None), ("an update went out", None, None), ("a campaign ended", None, None),
 ("a sale ended", None, None), ("a tutorial changed", None, None), ("an SDK changed", None, None),
 ("the build shipped", None, None), ("a promotion ended", None, None), ("a holiday began", None, None),
 ("an outage hit", None, None), ("a competitor launched", None, None), ("bots were removed", None, None),
])
cls("absence / equivalence / ranking in other words (recorded classes 8.8)", [
 ("the log holds nothing on that day", None, None), ("no evidence of a log entry", None, None),
 ("failed to find a logged cause", None, None), ("nothing is logged", None, None),
 ("Android is not part of the story", None, None), ("Android is in line with earlier weeks", None, None),
 ("this fall has not happened before in the history", None, None), ("this fall stands apart", None, None),
 ("this fall is the first of its kind", None, None), ("the fall is ordinary", None, None),
])

def run():
    for cname, items in CLASSES:
        for frag, hyp, act in items:
            if frag:
                for tag, fn in (("W", W), ("C", C), ("R", R)):
                    attempt(cname, f"{tag}: {frag}", fn(frag))
            if hyp:
                attempt(cname, f"H: {hyp}", H(hyp))
            if act is not None and act != "":
                attempt(cname, f"A: {act}", A(act))
            # acts-only classes
    return

if __name__ == "__main__":
    run()
    dump(sys.argv[1])
    import collections
    agg = collections.OrderedDict()
    for x in LOG:
        a = agg.setdefault(x.cls, [0, 0, 0, 0])
        a[0] += 1
        a[1] += x.claims_pass
        a[2] += x.all_pass
        a[3] += x.error is not None
    for k, (n, c, a, e) in agg.items():
        print(f"{k[:70]:70s} tried {n:4d} check4-pass {c:4d} all-pass {a:4d} errors {e:3d}")
