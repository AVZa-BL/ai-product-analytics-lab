"""Throwaway: parse the committed contract text independently and compare with words.py."""
import re, sys, importlib.util
sys.dont_write_bytecode = True
C = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
spec = importlib.util.spec_from_file_location("words", "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/oracle-reuse/data/words.py")
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
L = open(C, encoding="utf-8").read().split("\n")
def row(n):  # 1-based line -> cells
    return [c.strip() for c in L[n-1].strip().strip("|").split(" | ")]
def csv(s):
    return tuple(x.strip() for x in s.split(",") if x.strip())
ok = True
def eq(name, got, want):
    global ok
    if tuple(got) != tuple(want):
        ok = False
        print("MISMATCH", name, "\n  words.py:", got, "\n  contract:", want)
    else:
        print("ok", name, len(want))

# 8.4 rows
w = lambda n: row(n)[1].replace("**", "")
# causal lemma table
causal = {}
for g in w(428).split(";"):
    lab, body = g.strip().split(": ", 1)
    causal[lab] = csv(body)
eq("causal lemmas", list(W.CAUSAL.keys()), list(causal.keys()))
for k in causal: eq("causal/"+k, W.CAUSAL[k], causal[k])
eq("confidence", W.CONFIDENCE, csv(w(429)))
eq("quantifier", W.QUANTIFIER, csv(w(430)))
eq("counterfactual", W.COUNTERFACTUAL, csv(w(431)))
eq("equivalence", W.EQUIVALENCE, csv(w(432)))
a, b = w(433).split(";"); eq("noise", W.NOISE, csv(a)); eq("unusual", W.NOISE_UNUSUAL, csv(b))
a, b = w(435).split(";"); eq("time_after", W.TIME_AFTER, csv(a)); eq("time_when", W.TIME_WHEN, csv(b))
eq("forecast", W.FORECAST, csv(w(436)))
v, r, f = w(437).split(";")
eq("verdict", W.VERDICT, csv(v)); eq("refutation", W.REFUTATION, csv(r.split(":",1)[1])); eq("fit", W.FIT, csv(f.split(":",1)[1]))
u, d = w(438).split(";"); eq("dir up", W.DIRECTION_UP, csv(u.split(":",1)[1])); eq("dir down", W.DIRECTION_DOWN, csv(d.split(":",1)[1]))
a, b = w(439).split(";"); eq("share", W.SHARE, csv(a)); eq("coincidence", W.COINCIDENCE, csv(b))
eq("singling", W.SINGLING_OUT, csv(w(440)))
eq("mix_rate", W.MIX_RATE, csv(w(442)))
ret = w(443)
m = re.match(r"refused: (.*?); in kind `hypothesis` only: (.*?); allowed with the interval entries cited: (.*)$", ret)
eq("ret refused", W.RETENTION_REFUSED, csv(m.group(1))); eq("ret hyp", W.RETENTION_HYPOTHESIS_ONLY, csv(m.group(2))); eq("ret allowed", W.RETENTION_ALLOWED_WITH_INTERVAL, csv(m.group(3)))
a, b = w(444).split(";"); eq("agree", W.PREMISE_AGREE, csv(a.split(":",1)[1])); eq("disagree", W.PREMISE_DISAGREE, csv(b.split(":",1)[1]))
# closed world: parse "class: lemma: forms; lemma: forms ..." with the doubled-name quirk
cw = w(441).split("; ", 1)[1]
groups = [g.strip() for g in cw.split(";")]
flat = {}; classes = {}; cur = None
cls_names = ["release content", "acquisition", "campaign", "holiday", "instrumentation", "other external"]
for g in groups:
    parts = g.split(": ")
    # a group starts a class when its first label is a class name and it has two labels
    if len(parts) == 3:        # class: lemma: forms
        cur = parts[0]; lem = parts[1]; forms = csv(parts[2])
    elif len(parts) == 2 and parts[0] in cls_names and parts[0] != "acquisition" and False:
        pass
    else:
        lem, forms = parts[0], csv(parts[1])
    if len(parts) == 2 and parts[0] == "release content":
        pass
    flat[lem] = forms
# the first group is "release content: release: release, ..." (3 parts), handled above; "acquisition: acquisition: acquisition" too
eq("closed world lemmas", list(W.CLOSED_WORLD.keys()), list(flat.keys()))
for k in flat: eq("cw/"+k, W.CLOSED_WORLD[k], flat[k])
# class membership order of the row
order = []; cur = None
for g in groups:
    parts = g.split(": ")
    if len(parts) == 3: cur = parts[0]; order.append((cur, parts[1]))
    else: order.append((cur, parts[0]))
for cls, lem in order:
    key = cls.replace(" ", "_")
    assert lem in W.CLOSED_WORLD_CLASSES[key], (cls, lem)
eq("cw class lemma order", [l for c in W.CLOSED_WORLD_CLASSES.values() for l in c], [l for _, l in order])
# range comparatives: the Rule cell of the range row
rule = row(434)[2]
m = re.search(r"\(these and `the smallest p this check can give`\): (.*?)\.$", rule)
eq("range comparative", W.RANGE_COMPARATIVE, csv(m.group(1)))
# 8.3 absence (line 419) and 8.6 markers (line 464)
ab = re.search(r"writes the entry's figure\. (.*?) are refused unless", L[419-1]).group(1)
ab_forms = tuple(re.findall(r"`([^`]+)`", ab))
eq("absence", W.ABSENCE_FORMS, ab_forms)
mk = re.search(r"\*\*the relative and purpose markers\*\* (.*?to win back)\.", L[464-1]).group(1)
eq("markers", W.FREE_TEXT_MARKERS, csv(mk))
# 7.4
eq("read_source", W.READ_SOURCE, csv(row(355)[1]))
eq("instrumentation_audit", W.INSTRUMENTATION_AUDIT, csv(row(356)[1]))
eq("share_percent", W.SHARE_PERCENT, csv(re.match(r"`([^`]+)`", row(357)[1]).group(1)))
eq("duration_weeks", W.DURATION_WEEKS, csv(row(358)[1].strip("`")))
eq("within_days", W.WITHIN_DAYS, csv(row(359)[1].strip("`")))
eq("event kinds", W.EVENT_KINDS, csv(row(360)[1]))
# 6 short names
names = []
for n in range(300, 307):
    c0 = row(n)[0]
    names.append(re.search(r"\(([^)]+)\)", c0).group(1))
eq("check short names", tuple(W.CHECK_SHORT_NAMES.values()), tuple(names))
# 9.1 read_source column: union equals 7.4
u = set()
for n in range(512, 518):
    cell = row(n)[3]
    for m in re.finditer(r"`read_source` ([a-z_, ]+)", cell):
        u |= set(csv(m.group(1)))
print("9.1 read_source union equals 7.4:", u == set(W.READ_SOURCE), sorted(u ^ set(W.READ_SOURCE)))
print("ALL OK" if ok else "FAILED")
