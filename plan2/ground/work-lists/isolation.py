"""Throwaway: does each each-form sentence hold, besides its own form, another form of ITS OWN class (vacuous-pass hazard)?"""
import json, re, sys, importlib.util, collections
sys.dont_write_bytecode = True
D = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/oracle-reuse/data/"
spec = importlib.util.spec_from_file_location("words", D + "words.py"); W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
recs = json.load(open(D + "each_form_lists.json"))
CL = {k: v for k, v in W.CLASSES.items() if not k.startswith("direction") and k not in ("retention_allowed_with_interval", "range_loose")}
# classes that share one refusal list in the test
GROUP = {"noise_unusual": "noise", "time_after": "time", "time_when": "time", "verdict": "verdict", "refutation": "verdict",
         "premise_agree": "premise", "premise_disagree": "premise", "share": "share", "coincidence": "share"}
def hits(sentence):
    out = []
    for cls, forms in CL.items():
        for f in forms:
            if re.search(r"(?<![\w])" + re.escape(f) + r"(?![\w])", sentence, flags=0 if f in ("Referee", "SDK", "SDKs") else re.I):
                out.append((cls, f))
    return out
bad = collections.defaultdict(list); other = collections.Counter()
for r in recs:
    s = r["sentence"]
    if r["class"] == "free_text_marker":
        s = s.split("; ", 1)[0]   # only the first clause is scanned for markers
    h = hits(s)
    own = GROUP.get(r["class"], r["class"])
    for cls, f in h:
        g = GROUP.get(cls, cls)
        if (cls, f) == (r["class"], r["form"]): continue
        if g == own:
            # same-class extra form: ignore pure containment of the slotted form in the other or vice versa
            if f.lower() in r["form"].lower() or r["form"].lower() in f.lower(): continue
            bad[(r["class"], r["form"])].append((cls, f))
        else:
            other[(r["class"], cls, f)] += 1
print("same-class extra hits (not containment):", len(bad))
for k, v in list(bad.items())[:40]: print("  ", k, v)
print("other-class hits by (record class, hit class, form):")
for k, n in sorted(other.items()): print("  ", k, n)
