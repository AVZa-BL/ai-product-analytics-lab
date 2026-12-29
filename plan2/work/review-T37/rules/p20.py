from probe import *
import json
def S(label, want, text, cites, fx="case", **f):
    out = run(text, cites, fx, **f)
    got = "pass" if not out else "fail"
    flag = "" if got == want else "   <<<<<< " + ("FALSE PASS" if got == "pass" else "FALSE FAIL")
    print(f"[{label}] want {want} got {got}{flag}\n    {text[:220]}")
    for line in out[:3]: print("      -", line[:170])
rows = json.load(open(ROOT + "/tests/data/rules/contrast.json"))
r = rows[0]
keys = ("section","kind","metric","windows","segment","event","age","cause_kind","predicts","check","expect","action")
f = {k: r[k] for k in keys if k in r}
C = r["cites"]; T = r["text"]
print(f); print(C)
S("prem-pass", "pass", T, C, "case", **f)
for w in ("is wrong", "is incorrect", "differs", "overstates", "understates", "is off"):
    S("prem-"+w.replace(" ","_"), "fail", T.replace("agrees with", w + " against"), C, "case", **f)
S("prem-is-right", "pass", T.replace("which agrees with the brief's direction", "which is right"), C, "case", **f)
S("prem-is-correct-yes", "pass", T.replace("which agrees with the brief's direction", "which is correct"), C, "case", **f)
S("prem-matches", "pass", T.replace("which agrees with", "which matches"), C, "case", **f)
S("prem-agrees-no-entry", "fail", T, [c for c in C if "other_metric_agrees" not in c], "case", **f)
S("prem-agrees-plus-split", "fail", T, C + [spl("rate_change_pp", seg=IOS)], "case", **f)
S("prem-agrees-plus-event", "fail", T, C + [L("event", ev="ev5", stat="description")], "case", **f)
S("prem-agrees-metric-D1-only-D7", "fail", T, C, "multi", **{**f, "age": "7"})
# a non-premise sentence with agreement words
S("where-agrees", "fail", "D1 retention of installs fell 2.08 pp, which agrees with the brief.", [mov("change_pp"), DEF()], "case", **{**f, "section": "where", "kind": "describes"})
