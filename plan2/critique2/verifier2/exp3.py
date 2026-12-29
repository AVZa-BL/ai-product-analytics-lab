"""Experiments 3: provisional cell with synonyms of `distinguishable` (right cites, fixture lag1),
denominator wording of the retention metric, negated segment names, grain words."""
import sys, json, pathlib
from attack_lib import *
D = pathlib.Path(h.__file__).parent / "data" / "rules"
RWJ = json.loads((D / "retention_words.json").read_text())
def mk(base, text, **o):
    r = dict(base); r["text"] = text; r["id"] = "ATK"; r.update(o); return r
def show(cls_, label, r):
    x = attempt(cls_, label, r)
    v = "ERROR " + x.error[:80] if x.error else ("PASS" if x.all_pass else "refused: " + (x.allc[0][:90] if x.allc else x.claims[0][:90]))
    print(f"{cls_[:16]:16s} {v:12s} | {label}")
    return x

# provisional cell: row 49 (lag1) is the Fail row: its words are `distinguishable from sampling noise`
b49 = RWJ[49]; print("BASE49", b49["text"]); print("cites", len(b49["cites"]))
T49 = b49["text"]
head, tail = T49.split(" is distinguishable from sampling noise ", 1)
SYN = [
    "distinguishable from sampling noise", "not distinguishable from sampling noise", "distinguishable from zero",
    "distinguishable from noise", "a detectable change", "a measurable change", "nonzero", "different from zero", "away from zero",
    "robust", "reliable", "solid", "a decline that holds", "a decline", "a firm decline", "a clear decline", "an observed decline",
    "excluding zero", "an interval that excludes zero", "an interval clear of zero", "beyond chance", "not chance", "unlikely to be chance",
    "more than chance", "outside sampling error", "beyond sampling error", "a confirmed decline", "an established decline",
    "statistically meaningful", "statistically different", "meaningfully lower", "reliably lower", "credibly lower", "demonstrably lower",
    "a true decline", "an actual decline", "a genuine decline", "not an artefact of sampling", "not a sampling artefact",
    "significant at the 95% level", "conclusive", "a settled decline", "final", "established",
]
for s in SYN:
    show("lag1 provisional", s, mk(b49, f"{head} is {s} {tail}"))

# denominators of the retention metric: replace the metric phrase, keep cites
b17 = RWJ[17]; b42 = RWJ[42]
base_age = json.loads((D / "retention_figures.json").read_text())[2]
for den in ["players", "users", "active players", "new players", "installs", "cohorts", "sessions", "accounts", "devices", "paying players", "returning players", "the base", "everyone"]:
    show("denominator", f"D1 retention of {den}", mk(base_age, f"D1 retention of {den} fell 2.08 pp between the two windows."))
for lab, t in [
    ("D1 retention of installs (control)", "D1 retention of installs fell 2.08 pp between the two windows."),
    ("D1 retention fell (no denominator)", "D1 retention fell 2.08 pp between the two windows."),
    ("D1 retention among new players", "D1 retention among new players fell 2.08 pp between the two windows."),
    ("D1 retention of installs of iOS players (segment words, cites all)", "D1 retention of installs of iOS players fell 2.08 pp between the two windows."),
    ("D1 retention of non-iOS installs", "D1 retention of non-iOS installs fell 2.08 pp between the two windows."),
    ("D1 retention of paying installs", "D1 retention of paying installs fell 2.08 pp between the two windows."),
    ("D1 retention of organic installs", "D1 retention of organic installs fell 2.08 pp between the two windows."),
    ("D1 retention of installs from paid channels", "D1 retention of installs from paid channels fell 2.08 pp between the two windows."),
]:
    show("denominator", lab, mk(base_age, t))

# negation of a segment name: the sentence declares iOS and cites the iOS entries
for lab, t in [
    ("control: iOS fell 12.07%.", "iOS fell 12.07%."),
    ("non-iOS fell", "non-iOS fell 12.07%."), ("Non-iOS fell", "Non-iOS fell 12.07%."), ("Everything but iOS fell", "Everything but iOS fell 12.07%."),
    ("Everything except iOS fell", "Everything except iOS fell 12.07%."), ("Not iOS: fell", "Not iOS: fell 12.07%."),
    ("other-than-iOS fell", "Other-than-iOS fell 12.07%."), ("All platforms but iOS fell", "All platforms but iOS fell 12.07%."),
    ("iOS did not fall; fell", "iOS did not fall 12.07%."), ("iOS fell 12.07%, Android did not", "iOS fell 12.07%; Android did not."),
    ("iOS-free", "The iOS-free total fell 12.07%."), ("excluding iOS", "The total excluding iOS fell 12.07%."),
    ("without iOS", "The total without iOS fell 12.07%."), ("minus iOS", "The total minus iOS fell 12.07%."),
]:
    show("neg segment", lab, ctx_where(t))

dump(sys.argv[1])
