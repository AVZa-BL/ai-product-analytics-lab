"""verify step 6: words.py (and each_form_lists.json) against contract 8.4, 8.3 D13 absence, 8.6 D16 markers, 7.4.
Splits the contract's Words cell on commas and compares ordered lists and sets with the constants."""
import importlib.util, json, re, sys
G = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
C = G + "/../base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("words", G + "/oracle-reuse/data/words.py"); W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
L = open(C, encoding="utf-8").read().split("\n")
def cells(n):
    return [c.strip() for c in re.split(r"(?<!\\)\|", L[n - 1].strip())[1:-1]]
def row(label):
    for n in range(426, 445):
        c = cells(n)
        if c[0].startswith(label): return n, c
    raise KeyError(label)
def split_forms(s):
    return [x.strip() for x in s.split(",") if x.strip()]
results = []
def cmp(name, contract_forms, code_forms, line):
    cf, wf = list(contract_forms), list(code_forms)
    same_set = set(cf) == set(wf); same_list = cf == wf
    dup_c = len(cf) - len(set(cf)); dup_w = len(wf) - len(set(wf))
    only_c = sorted(set(cf) - set(wf)); only_w = sorted(set(wf) - set(cf))
    results.append((name, line, len(cf), len(wf), same_set, same_list, dup_c, dup_w, only_c, only_w))
def lemma_table(s):
    """'a: f1, f2; b: f3' -> {lemma: [forms]}; category prefixes ('release content: release: ...') are dropped"""
    out = {}
    for g in [x.strip() for x in s.split(";")]:
        if not g: continue
        parts = [p.strip() for p in g.split(": ")]
        lemma = parts[-2] if len(parts) >= 2 else parts[0]
        out[lemma] = split_forms(parts[-1])
    return out
# --- causal
n, c = row("Causal"); t = lemma_table(c[1])
cmp("causal (lemma table, flattened)", [f for v in t.values() for f in v], W.CLASSES["causal"], n)
ok = all(tuple(t[k]) == W.CAUSAL[k] for k in t) and list(t) == list(W.CAUSAL)
results.append(("causal lemma by lemma (names, order, forms)", n, len(t), len(W.CAUSAL), ok, ok, 0, 0, [], []))
for name, label, const in (("confidence", "Confidence", W.CONFIDENCE), ("quantifier", "Quantifier", W.QUANTIFIER), ("counterfactual", "Counterfactual", W.COUNTERFACTUAL),
                           ("equivalence", "Equivalence", W.EQUIVALENCE), ("forecast", "Forecast", W.FORECAST), ("singling_out", "Singling", W.SINGLING_OUT), ("mix_rate", "Mix and rate", W.MIX_RATE)):
    n, c = row(label); cmp(name, split_forms(c[1]), const, n)
n, c = row("Noise"); g = c[1].split(";"); cmp("noise", split_forms(g[0]), W.NOISE, n); cmp("noise_unusual", split_forms(g[1]), W.NOISE_UNUSUAL, n)
n, c = row("Time words"); g = c[1].split(";"); cmp("time_after", split_forms(g[0]), W.TIME_AFTER, n); cmp("time_when", split_forms(g[1]), W.TIME_WHEN, n)
n, c = row("Verdict"); g = [x.strip() for x in c[1].split(";")]
cmp("verdict", split_forms(g[0]), W.VERDICT, n); cmp("refutation", split_forms(g[1].split(": ", 1)[1]), W.REFUTATION, n); cmp("fit", split_forms(g[2].split(": ", 1)[1]), W.FIT, n)
n, c = row("Direction"); g = [x.strip() for x in c[1].split(";")]
cmp("direction_up", split_forms(g[0].split(": ", 1)[1]), W.DIRECTION_UP, n); cmp("direction_down", split_forms(g[1].split(": ", 1)[1]), W.DIRECTION_DOWN, n)
n, c = row("Share and coincidence"); g = c[1].split(";"); cmp("share", split_forms(g[0]), W.SHARE, n); cmp("coincidence", split_forms(g[1]), W.COINCIDENCE, n)
n, c = row("Closed world"); body = c[1].split(";", 1)[1]            # after the bold lead-in
t = lemma_table(body)
cmp("closed_world (forms, flattened)", [f for v in t.values() for f in v], W.CLASSES["closed_world"], n)
ok = all(tuple(t[k]) == W.CLOSED_WORLD[k] for k in t) and list(t) == list(W.CLOSED_WORLD)
results.append(("closed_world lemma by lemma (names, order, forms)", n, len(t), len(W.CLOSED_WORLD), ok, ok, 0, 0, [], []))
n, c = row("Retention and lifecycle"); m = re.match(r"refused: (.*?); in kind `hypothesis` only: (.*?); allowed with the interval entries cited: (.*)$", c[1])
cmp("retention_refused", split_forms(m.group(1)), W.RETENTION_REFUSED, n); cmp("retention_hypothesis_only", split_forms(m.group(2)), W.RETENTION_HYPOTHESIS_ONLY, n); cmp("retention_allowed_with_interval", split_forms(m.group(3)), W.RETENTION_ALLOWED_WITH_INTERVAL, n)
n, c = row("Premise agreement"); m = re.match(r"agree: (.*?); disagree: (.*)$", c[1]); cmp("premise_agree", split_forms(m.group(1)), W.PREMISE_AGREE, n); cmp("premise_disagree", split_forms(m.group(2)), W.PREMISE_DISAGREE, n)
n, c = row("Range phrases"); rule = c[2]; tail = rule.split("(these and `the smallest p this check can give`):", 1)[1]
cmp("range_comparative (Rule cell tail)", split_forms(tail.strip().rstrip(".")), W.RANGE_COMPARATIVE, n)
# D13 absence (line 419) and D16 markers (line 464)
r419 = cells(419)[1]; seg = r419.split("writes the entry's figure.", 1)[1].split("are refused unless", 1)[0]
cmp("absence (8.3 D13 absence)", re.findall(r"`([^`]+)`", seg), W.ABSENCE_FORMS, 419)
r464 = cells(464)[1]
mk = re.search(r"(that, which, whose.*?to win back)", r464).group(1)
cmp("free_text_marker (8.6 D16 free text)", split_forms(mk), W.FREE_TEXT_MARKERS, 464)
# 7.4
t74 = {cells(n)[0].strip("`"): cells(n)[1] for n in range(355, 361)}
cmp("7.4 read_source", split_forms(t74["read_source"]), W.READ_SOURCE, 355)
cmp("7.4 instrumentation_audit", split_forms(t74["instrumentation_audit"]), W.INSTRUMENTATION_AUDIT, 356)
cmp("7.4 share_percent", split_forms(t74["share_percent"].replace("`", "").split(" (")[0]), W.SHARE_PERCENT, 357)
cmp("7.4 duration_weeks", split_forms(t74["duration_weeks"].replace("`", "")), W.DURATION_WEEKS, 358)
cmp("7.4 within_days", split_forms(t74["within_days"].replace("`", "")), W.WITHIN_DAYS, 359)
cmp("7.4 event kinds", split_forms(t74["event kinds"]), W.EVENT_KINDS, 360)
bad = 0
print("%-52s %5s %5s %5s %6s %6s" % ("class (contract line)", "in-C", "in-W", "set=", "order=", "dups"))
for name, line, nc, nw, ss, sl, dc, dw, oc, ow in results:
    print("%-52s %5d %5d %5s %6s %3d/%-2d  %s" % (f"{name} ({line})", nc, nw, ss, sl, dc, dw, ("only in contract: %s; only in words.py: %s" % (oc, ow)) if (oc or ow) else ""))
    bad += (not ss) or (not sl) or dc or dw
print("classes compared:", len(results), " with a difference (set, order or duplicate):", bad)
# each_form_lists.json against words.py: per class the set of forms
ef = json.load(open(G + "/oracle-reuse/data/each_form_lists.json"))
import collections
by = collections.defaultdict(list)
for x in ef: by[x["class"]].append(x["form"])
diff = []
for k, forms in W.CLASSES.items():
    if k in by and sorted(by[k]) != sorted(forms): diff.append(k)
print("each_form_lists.json: %d records, classes %d; classes whose forms differ from words.py:" % (len(ef), len(by)), diff or "none",
      "| classes in words.py not in each_form_lists.json:", sorted(set(W.CLASSES) - set(by)))
