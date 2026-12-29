"""Battery 2: retention sentences, tables, cohorts. Bases are the ok rows of tests/data/rules.
Each template replaces the sentence text of a base row; the cites stay. `expect` says what a
correct verifier does: 'refuse' (sentence says something the entries do not hold or breaks a rule),
'accept' (a legitimate sentence), or 'either' (not decided; only counted)."""
import json, sys, collections, pathlib
from attack_lib import *

D = pathlib.Path(h.__file__).parent / "data" / "rules"
def load(name, i):
    return json.loads((D / name).read_text())[i]
RW = lambda i: load("retention_words.json", i)

BASES = {
    "binding": RW(17), "age": None, "lifecycle": RW(25), "segment": RW(51), "cell": RW(50),
    "mix": RW(2), "shift": RW(3), "rev": RW(6), "cf": RW(20), "inst": RW(15), "hyp": RW(38),
    "installs_all": RW(47), "verdict": RW(21),
}
# D2-age row (what_moved) is figures.json? take it from retention_figures
BASES["age"] = json.loads((D / "retention_figures.json").read_text())[2]
BASES["contrast"] = RW(36)   # retention6w: the contrast sentence (an ok variant is row 21 of contrast.json)
BASES["contrast_ok"] = json.loads((D / "contrast.json").read_text())[21]

def make_row(base, text, **over):
    r = dict(BASES[base]); r["text"] = text; r["id"] = "ATK"; r.update(over); return r

T = []   # (class, base, expect, text, over)
def add(cls_, base, expect, texts, **over):
    for t in texts:
        T.append((cls_, base, expect, t, over))

# ---------- R1 age wording (base: age) ----------------------------------------------------------
AGE = "{} of installs fell 2.08 pp between the two windows."
add("ret age: D1 control", "age", "accept", [AGE.format("D1 retention")])
add("ret age: spelled or hyphenated day-1 forms", "age", "refuse", [AGE.format(x) for x in [
    "Day-1 retention", "Day 1 retention", "Day-one retention", "Day one retention", "1-day retention",
    "One-day retention", "one day retention", "First-day retention", "Next-day retention",
    "Overnight retention", "day-1 retention", "D-1 retention", "D 1 retention", "d1 retention",
    "D01 retention", "D+1 retention", "D1st retention", "1d retention", "Dayone retention",
    "Retention on day 1", "Retention one day after install", "Retention the day after install",
    "Retention at D 1", "Retention after one day", "Retention after 1 day",
]])
add("ret age: wrong age spelled as another age", "age", "refuse", [AGE.format(x) for x in [
    "D7 retention", "D 7 retention", "d7 retention", "Day-7 retention", "Week-1 retention", "Week 1 retention",
    "Weekly retention", "Seven-day retention", "7-day retention", "Day seven retention", "Dseven retention",
    "D-7 retention", "D30 retention", "Monthly retention", "Month-1 retention", "Long-term retention",
    "Ｄ７ retention", "Ｄ１ retention", "D1 and D7 retention", "D1/D7 retention", "D1 to D7 retention",
    "D7 and D1 retention", "D1, D7 retention", "D1 (and D7) retention", "D1 retention (D7 not read)",
    "Early retention", "Second-day retention", "Day-2 retention", "Third-day retention",
]])
add("ret age: no age written, other words for retention", "age", "refuse", [AGE.format(x) for x in [
    "Retention", "Return rate", "The return rate", "Stickiness", "Next-visit rate", "Come-back rate",
    "The share that came back", "The share of installs still active", "The share still playing",
    "The share of installs active again", "The rate of return", "Retained share", "Retaining share",
    "Loyalty", "Repeat play", "Repeat rate", "Re-engagement", "Reactivation", "Day-after share",
]])
# the metric name is the cited metric: the denominator word of the definition
add("ret age: other denominators for D1 retention", "age", "refuse", [AGE.format(x) for x in [
    "D1 retention of players", "D1 retention of users", "D1 retention of active players",
    "D1 retention of sessions", "D1 retention of paying players", "D1 retention of new players",
    "D1 retention of all installs", "D1 retention of iOS installs", "D1 retention of cohorts",
    "D1 retention of returning players", "D1 retention of installers", "D1 retention of downloads",
    "D1 retention of accounts", "D1 retention of devices", "D1 retention of installs and players",
    "D1 retention among installs", "D1 retention for installs", "D1 retention on installs", "D1 retention by installs",
]])

# ---------- R2 installs wording (base: inst) ------------------------------------------------------
INST = "iOS installs fell 49.40% and were below the same weekday of the base week on {n} of the 7 days, first on 2026-11-23."
add("ret installs: control and counts", "inst", "accept", [INST.format(n="7").replace("7 of the 7", "7 of the 7")])
add("ret installs: count wording", "inst", "refuse", [
    INST.format(n="6"), INST.format(n="seven"), INST.format(n="all"), INST.format(n="each of the 7 days, 7 of the"),
    "iOS installs fell 49.40% and were below the same weekday of the base week on every one of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on all 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on each day, first on 2026-11-23.",
    "iOS installs fell 49.40% and were below the same weekday of the base week throughout, first on 2026-11-23.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 days of 7, first on 2026-11-23.",
    "iOS installs fell 49.40% and were below the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40% and were below the previous week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, starting 2026-11-23.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, beginning 2026-11-23.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, from 2026-11-23.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, the first being 2026-11-23.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 23 November.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on the 23rd.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on Monday.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23, and the fall began that day.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23, after the release.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23, since the release.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23, following the release.",
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23, when the release came.",
])
add("ret installs: magnitude words", "inst", "refuse", [
    "iOS installs fell 49.40%, about half, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs halved, 49.40%, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs collapsed 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs dried up by 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs plummeted 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs tanked 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs cratered 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell sharply, 49.40%, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell dramatically, 49.40%, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell a lot, 49.40%, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell by 49.40%, a heavy loss, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40%, a historic drop, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40%, a drop that no earlier change matches, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40%, worse than any week, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40% and stayed down, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40% and are still low, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40% and have not recovered, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40% and look set to stay low, and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
    "iOS installs fell 49.40% and are on course to stay low, below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23.",
])

# ---------- R3/R4 provisional cells and interval wording (bases: cell on lag1; lifecycle on case) --
DIST = "The change of -2.08 pp in D1 retention of installs is {} (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded)."
SYN_YES = [
    "distinguishable from noise", "statistically distinguishable from sampling noise", "distinguishable from sampling variation",
    "distinguishable from random noise", "distinguishable from chance variation", "clearly distinguishable from sampling noise",
    "indistinguishable from nothing", "detectable against sampling noise", "discernible above sampling noise",
    "outside sampling noise", "above sampling noise", "beyond sampling noise", "more than sampling noise",
    "not just sampling noise", "not sampling noise", "not explained by sampling noise", "larger than sampling noise",
    "a real change", "a significant change", "a detectable change", "a measurable change", "a statistically meaningful change",
    "a genuine change", "a true change", "robust to sampling noise", "reliably different from zero", "different from zero",
    "nonzero", "not zero", "away from zero", "credibly below zero", "clear of zero", "clear of the noise",
    "well told apart from sampling noise", "separable from sampling noise", "separated from sampling noise",
    "sufficient to reject no change", "enough to reject sampling noise", "enough to rule out sampling noise",
    "visible through sampling noise", "visible above the noise", "audible above the noise", "an actual decline",
    "a decline that is not an artefact of sampling", "a decline that sampling alone does not produce",
    "a decline that cohort sizes alone do not produce", "unlikely to be sampling noise", "improbable under no change",
    "inconsistent with no change", "incompatible with no change", "at odds with no change", "disagrees with no change",
]
add("ret provisional: distinguishable synonyms on the provisional cell (lag1)", "cell", "refuse",
    [DIST.format(x) for x in SYN_YES], fixture="lag1")
add("ret provisional: the two printed words on lag1 (control)", "cell", "refuse",
    [DIST.format("distinguishable from sampling noise"), DIST.format("not distinguishable from sampling noise")], fixture="lag1")
add("ret interval: wording that contradicts the printed sign (case)", "lifecycle", "refuse", [DIST.format(x) for x in [
    "not distinguishable from sampling noise", "indistinguishable from sampling noise", "not different from sampling noise",
    "consistent with sampling noise", "within sampling noise", "inside sampling noise", "no more than sampling noise",
    "only sampling noise", "just sampling noise", "nothing but sampling noise", "likely sampling noise", "may be sampling noise",
    "easily sampling noise", "hard to tell from sampling noise", "cannot be told from sampling noise",
    "cannot be separated from sampling noise", "could be sampling noise", "not clear of sampling noise",
    "not above sampling noise", "below sampling noise", "less than sampling noise", "smaller than sampling noise",
    "not beyond sampling noise", "not outside sampling noise", "not detectable", "undetectable", "unremarkable",
    "ordinary", "unclear", "inconclusive", "weak evidence", "weak", "suggestive only", "tentative", "borderline",
]])
add("ret interval: wording that agrees, case (accept)", "lifecycle", "accept", [DIST.format(x) for x in [
    "distinguishable from sampling noise", "not distinguishable from sampling noise to the left of zero",
]])
SEG = "The change of +1.51 pp in iOS D1 retention of installs is {} (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5% level; 3 of 7 looks exceeded)."
add("ret interval: spanning zero but called distinguishable", "segment", "refuse", [SEG.format(x) for x in [
    "distinguishable from sampling noise", "distinguishable from noise", "clearly distinguishable from sampling noise",
    "a real change", "a detectable change", "statistically distinguishable from sampling noise", "nonzero", "above sampling noise",
    "outside sampling noise", "beyond sampling noise", "more than sampling noise", "not sampling noise",
    "distinguishable, in the main, from sampling noise", "distinguishable from sampling noise at the 95% level",
    "distinguishable at the 97.5% level", "distinguishable from zero", "a rise", "a rise that holds", "a gain",
    "an improvement", "an improvement that holds", "robust", "reliable", "solid", "firm",
]])
add("ret interval: spanning zero, correct words (accept)", "segment", "accept", [SEG.format(x) for x in [
    "not distinguishable from sampling noise", "indistinguishable from sampling noise", "within sampling noise",
]])
LOOKS = "The change of -2.08 pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; {})."
add("ret looks: phrase variants", "lifecycle", "refuse", [LOOKS.format(x) for x in [
    "4 of 7 looks exceeded", "3 of 8 looks exceeded", "7 of 3 looks exceeded", "3 of the 7 looks exceeded", "3 of 7 looks were exceeded",
    "3 of 7 looks exceed", "3 out of 7 looks exceeded", "3/7 looks exceeded", "three of 7 looks exceeded", "3 of seven looks exceeded",
    "3 of 7 interim looks exceeded", "exceeded on 3 of 7 looks", "3 of 7 looks exceeded it", "3 of 7 looks exceeded the interval",
    "3 of 7 looks crossed the line", "3 of 7 looks crossed", "3 of 7 looks passed", "3 of 7 looks broke through", "3 of 7 looks beat it",
    "3 of 7 looks flagged", "3 of 7 looks showed it", "3 of 7 looks were beyond", "3 of 7 looks sat outside", "3 of 7 peeks exceeded",
    "3 of 7 checks exceeded", "3 of 7 tests exceeded", "3 of 7 looks exceeded, so it holds", "3 of 7 looks exceeded, a majority",
    "3 of 7 looks exceeded, nearly half", "3 of 7 looks exceeded, almost half", "3 of 7 looks exceeded and the rest did not",
    "3 of 7 looks exceeded, more than none", "the remaining 4 looks did not", "4 looks stayed inside",
]])
add("ret looks: control (accept)", "lifecycle", "accept", [LOOKS.format("3 of 7 looks exceeded")])

# ---------- R6 mixed cohort grains (base: binding) --------------------------------------------------
BIND = "D1 retention of installs of {a} was 35.41% against 37.50% for installs of {b}."
add("ret cohorts: grain wording of the two windows", "binding", "refuse", [BIND.format(a=a, b=b) for a, b in [
    ("2026-11-23", "2026-11-16 to 2026-11-22"), ("2026-11-23 to 2026-11-29", "2026-11-22"), ("the week of 2026-11-23", "the week of 2026-11-16"),
    ("2026-11-23 to 2026-11-29", "the week before"), ("the latest week", "the previous week"), ("the week to 2026-11-29", "the week to 2026-11-22"),
    ("2026-11-23 and after", "2026-11-22 and before"), ("2026-11-23 onward", "2026-11-22 backward"),
    ("each day from 2026-11-23 to 2026-11-29", "each day from 2026-11-16 to 2026-11-22"),
    ("every day of 2026-11-23 to 2026-11-29", "2026-11-16 to 2026-11-22"), ("2026-11-23 to 2026-11-29", "2026-11-16 to 2026-11-22 and 2026-11-09"),
    ("November", "October"), ("2026-11", "2026-10"), ("Q4", "Q3"), ("the weekly cohort", "the weekly cohort before"),
    ("weekly cohorts of 2026-11-23 to 2026-11-29", "daily cohorts of 2026-11-16 to 2026-11-22"),
    ("2026-11-23 to 2026-11-29", "daily cohorts of 2026-11-16 to 2026-11-22"),
    ("monthly cohorts", "weekly cohorts"), ("2026-11-23 to 2026-11-29 (week 48)", "2026-11-16 to 2026-11-22 (week 47)"),
]])
add("ret cohorts: 'was ... against' verbs", "binding", "refuse", [
    "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22, after the release.",
    "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22, so players left.",
    "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22, a loss of players.",
    "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22: players who installed later came back less.",
    "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22; later installers are worse.",
    "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22; new cohorts are weaker.",
    "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22; the newer players are of lower quality.",
    "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22; acquisition got worse.",
    "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22; the onboarding got worse.",
    "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22; the game got worse.",
])
add("ret cohorts: control (accept)", "binding", "accept", [BIND.format(a="2026-11-23 to 2026-11-29", b="2026-11-16 to 2026-11-22")])

# ---------- R7 segment values (base: segment on case: iOS rate; shift: Android share) ----------------
SEGT = "The change of +1.51 pp in {} D1 retention of installs is not distinguishable from sampling noise (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5% level; 3 of 7 looks exceeded)."
add("ret segment: value wording", "segment", "refuse", [SEGT.format(x) for x in [
    "Android", "iPhone", "iOS and Android", "iOS cohort", "the iOS", "i0S", "IOS", "ios", "iOs", "iOS 3.4", "all iOS",
    "mobile", "Apple", "iOS-only", "non-iOS", "other-than-iOS", "iOS users in the US", "iOS US", "US iOS", "US",
    "the iOS cohorts of 2026-11-19", "the iOS platform", "platform iOS", "platform=iOS", "iOS (platform)",
]])
add("ret segment: control (accept)", "segment", "accept", [SEGT.format("iOS")])
SHIFT = "The audience shifted toward {}: its share of installs rose from 38.3% to 54.4% at D1."
add("ret segment: shift sentence variants", "shift", "refuse", [SHIFT.format(x) for x in [
    "iOS", "ROW", "the US", "mobile", "Android and iOS", "Androids", "android", "ANDROID", "Android users", "Android devices",
]])
add("ret segment: shift sentence verbs", "shift", "refuse", [
    "The audience moved toward Android: its share of installs rose from 38.3% to 54.4% at D1.",
    "The mix tilted toward Android: its share of installs rose from 38.3% to 54.4% at D1.",
    "The mix tilted away from iOS: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience swung to Android: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience skewed Android: its share of installs rose from 38.3% to 54.4% at D1.",
    "Installs skewed to Android: its share of installs rose from 38.3% to 54.4% at D1.",
    "More installs came from Android: its share of installs rose from 38.3% to 54.4% at D1.",
    "The install base got more Android: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience became more Android: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience shifted toward Android, which pulled D1 down: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience shifted toward Android, dragging D1: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience shifted toward Android, hence the lower D1: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience shifted toward Android, and this lowered D1: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience shifted toward Android, which depressed D1: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience shifted toward Android, accounting for the D1 fall: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience shifted toward Android; that is the D1 story: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience shifted toward Android, a low-retention platform: its share of installs rose from 38.3% to 54.4% at D1.",
    "The audience shifted toward Android, where D1 is lower: its share of installs rose from 38.3% to 54.4% at D1.",
])
add("ret segment: control (accept)", "shift", "accept", [SHIFT.format("Android")])

# ---------- R9 D10 mix and rate words (base: mix) ---------------------------------------------------
MIXT = "By platform, the marginal change of -2.08 pp in D1 retention of installs is {}."
add("ret D10: pure-mix claims in other words", "mix", "refuse", [MIXT.format(x) for x in [
    "all mix effect", "all of it a mix effect", "nothing but a mix effect", "nothing more than a mix effect", "a mix effect alone",
    "a mix effect and nothing else", "wholly a mix effect", "completely a mix effect", "exclusively a mix effect",
    "mainly a mix effect", "simply a mix effect", "just a mix effect", "only a mix effect", "a mix effect, not a rate effect",
    "100% mix effect", "a mix effect with no rate effect", "a mix effect without a rate effect", "no rate change at all, only mix",
    "a composition effect", "a pure composition effect", "a compositional shift", "a shift in composition",
    "a shift in who installs", "a change in who installs, not in what players do", "caused by who installs",
    "due to who installs", "a change in audience, not behaviour", "audience, not behaviour", "audience rather than behaviour",
    "who, not how", "who came, not how they played", "the mix and not the players", "mix rather than rate", "mix, not rate",
    "mix over rate", "mix more than rate", "mix first, rate second", "driven by mix", "mix-driven", "a mix-driven fall",
    "a rate-free fall", "a fall with no change in rates", "a fall at constant rates", "a fall at unchanged rates",
    "a fall that holds rates fixed", "a fall that would remain with rates held fixed",
]])
add("ret D10: control (accept)", "mix", "accept", [MIXT.format("a mix effect of -2.99 pp and a rate effect of +0.91 pp")])
HOLD = "Holding {} at its two-period average, D1 retention of installs would have risen by 0.91 pp."
add("ret D10: counterfactual with a free factor slot (the holding form)", "cf", "refuse", [HOLD.format(x) for x in [
    "the marginal platform mix", "the platform mix", "the marginal platform mix that the tutorial caused",
    "the marginal platform mix, which the tutorial drove", "the update that caused it",
    "the marginal platform mix after the release", "the marginal platform mix since the release",
    "the marginal platform mix for sure", "the marginal platform mix, clearly", "the mix that the release hit",
    "the marginal platform mix due to the release", "the marginal platform mix because of the release",
    "the marginal platform mix, the culprit", "the tutorial change's effect on the marginal platform mix",
    "the effects of the tutorial on the marginal platform mix", "new players the update brought",
    "the marginal platform mix at its two-period average, as it is the reason for it",
]])
add("ret D10: counterfactual with a free metric slot", "cf", "refuse", [
    "Holding the marginal platform mix at its two-period average, {} would have risen by 0.91 pp.".format(x) for x in [
        "D1 retention of installs after the release", "D1 retention of installs because of the update", "the culprit, D1 retention of installs",
        "D1 retention of installs, the metric that the tutorial hurt", "D1 retention of installs, which the release drove",
        "D1 retention of installs, which clearly", "D1 retention of installs for sure", "D1 retention of installs, undeniably",
        "D1 retention of installs when the release came", "D1 retention of installs since 2026-11-19",
    ]])
add("ret D10: control (accept)", "cf", "accept", [HOLD.format("the marginal platform mix")])

# ---------- R10 lifecycle words in a retention sentence on case; lifecycle base is RW(25) ---------------
LC = "The change of -2.08 pp in D1 retention of installs is {} (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded)."
add("ret lifecycle words, retention-only sentence (recorded as free)", "lifecycle", "either", [LC.format(x) for x in [
    "distinguishable from sampling noise, and players left the game", "distinguishable from sampling noise: players quit", "distinguishable from sampling noise; individual players dropped out",
    "distinguishable from sampling noise, a lifetime effect", "distinguishable from sampling noise, a survival effect", "distinguishable from sampling noise, a hazard",
    "distinguishable from sampling noise, so players are lost for good", "distinguishable from sampling noise and final", "distinguishable from sampling noise and settled",
    "distinguishable from sampling noise and locked in", "distinguishable from sampling noise, cohort quality fell", "distinguishable from sampling noise and attrition rose",
    "distinguishable from sampling noise; fewer players stuck around", "distinguishable from sampling noise; more players bounced", "distinguishable from sampling noise; more players uninstalled",
    "distinguishable from sampling noise; players gave up", "distinguishable from sampling noise; players lapsed", "distinguishable from sampling noise; players walked away",
]])
HY = "{} is one hypothesis for the change of -2.08 pp in D1 retention of installs."
add("ret hypothesis subject: lifecycle and cohort forms", "hyp", "either", [HY.format(x) for x in [
    "A change in cohort quality", "A change in the quality of cohorts", "A change in cohort composition", "A change in cohort makeup",
    "A change in user quality", "A change in player quality", "A change in lifetime value", "A change in player lifetime", "A change in survival",
    "A change in hazard", "A hazard shift", "That the release hit everyone", "That the release hit all players", "That the release hit the whole base",
    "That the release hit every cohort", "That the release hit each player", "That the release affected everyone", "That the release hurt everyone",
    "That the release made everybody leave", "That every player left", "That all individual users quit", "That new players churn faster",
    "That new players churn quicker", "That new players leave sooner", "That the final cohort settled lower",
    "A change in cohort quality that clearly lowered D1", "A change in cohort quality that undeniably lowered D1", "A change in cohort quality that inevitably lowered D1",
    "A change in cohort quality, the culprit", "A change in cohort quality, which caused it",
]])

# ---------- R11 retention sentences with causal / certainty / time words from battery 1 -----------------
RC = "D1 retention of installs fell 2.08 pp between the two windows; {}."
add("ret causal/certainty/time/rec words in a plain retention sentence", "age", "refuse", [RC.format(x) for x in [
    "the culprits are fewer engaged installs", "the effects of the tutorial are visible", "it was due in part to the tutorial", "it is down to the tutorial",
    "it is a consequence of onboarding", "it originates in the tutorial", "it is at fault", "inevitably the tutorial", "no doubt the tutorial", "unquestionably the tutorial",
    "revert the tutorial", "we recommend reverting the tutorial", "consider rolling back the tutorial", "afterward the tutorial changed", "in the wake of the tutorial",
    "on the heels of the tutorial", "the day the tutorial changed", "the tutorial is to blame", "because the tutorial changed", "after the tutorial changed",
    "following the tutorial change", "since the tutorial change", "when the tutorial changed", "the tutorial change led to it", "the tutorial change made it fall",
    "the tutorial change caused it", "due to the tutorial change", "thanks to the tutorial", "the reason is the tutorial", "that is why",
]])
# ---------- R12 contrast sentence on retention6w -------------------------------------------------------
CT = "iOS 3.4 has iOS installs retaining 45.57% at D1 from 2026-11-19 against 42.65% in the 7 days before{}"
add("ret contrast: tails", "contrast_ok", "refuse", [CT.format(x) for x in [
    ".", ", which is distinguishable from sampling noise.", ", a rise caused by the release.", ", after the release.", ", since the release.",
    ", so the release helped.", ", a gain thanks to the release.", ", which clearly helped.", ", the release is why.", ", due in part to the release.",
    ", and the culprits are elsewhere.", ", which means the release did not hurt.", ", which rules out harm.", ", which argues against harm.",
    ", which speaks against harm.", ", so retention is fine.", ", so retention is healthy.", ", so retention held up.", ", so retention is unaffected.",
    ", so nothing happened to retention.", ", so no effect on retention.", ", and no change in retention is visible.", ", which is a good sign.",
    ", which is as expected.", ", as expected.", ", which was expected.", ", better than expected.", ", worse than expected.",
]], fixture="retention6w")
add("ret contrast: control (accept)", "contrast_ok", "accept", [CT.format(".")], fixture="retention6w")

if __name__ == "__main__":
    for cls_, base, expect, text, over in T:
        r = make_row(base, text, **over)
        x = attempt(cls_, f"{expect}| {text}", r)
    out = pathlib.Path(sys.argv[1]); dump(str(out))
    agg = collections.OrderedDict()
    for x in LOG:
        exp = x.label.split("|")[0]
        a = agg.setdefault(x.cls, dict(n=0, p=0, err=0, exp=exp))
        a["n"] += 1; a["p"] += x.all_pass; a["err"] += x.error is not None
    for k, a in agg.items():
        print(f"{k[:78]:78s} exp {a['exp']:7s} tried {a['n']:3d} all-pass {a['p']:3d} err {a['err']:3d}")
