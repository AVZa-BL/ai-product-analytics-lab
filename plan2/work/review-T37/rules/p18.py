from probe import *
import json
def S(label, want, text, cites, fx="case", **f):
    out = run(text, cites, fx, **f)
    got = "pass" if not out else "fail"
    flag = "" if got == want else "   <<<<<< " + ("FALSE PASS" if got == "pass" else "FALSE FAIL")
    print(f"[{label}] want {want} got {got}{flag}\n    {text[:200]}")
    for line in out[:3]: print("      -", line[:170])
rows = json.load(open(ROOT + "/tests/data/rules/retention_words.json"))
r = rows[40]
keys = ("section","kind","metric","windows","segment","event","age","cause_kind","predicts","check","expect","action")
fld = {k: r[k] for k in keys if k in r}
C = r["cites"]; base = r["text"]
S("hyp-pass", "pass", base, C, "ratio", **fld)
S("hyp-caps", "pass", base.replace("cohort quality", "Cohort Quality"), C, "ratio", **fld)
S("hyp-hyphen", "pass", base.replace("cohort quality", "cohort-quality"), C, "ratio", **fld)
S("desc-cohortq", "fail", base, C, "ratio", **{**fld, "kind": "describes"})
S("hyp-hit-everybody", "n/a", rows[41]["text"].replace("hit everyone", "hit everybody"), C, "ratio", **fld)
S("desc-hit-everyone", "fail", rows[41]["text"], C, "ratio", **{**fld, "kind": "describes"})
# lifecycle words: retention-only cites vs lifecycle cites on daypair
lr = json.load(open(ROOT + "/tests/data/rules/lifecycle.json"))
w = lr[2]
lk = ("section","kind","metric","windows","segment","event","age","cause_kind","predicts","check","expect","action")
lf = {k: w[k] for k in lk if k in w}
print(lf)
S("lc-left-the-game", "fail", w["text"], w["cites"], "daypair", **lf)
LC = [c for c in w["cites"] if c.startswith("lifecycle")]
W = [c for c in w["cites"] if c.startswith("window")]
# a text with a lifecycle word and no lifecycle cite: on daypair cite only window dates
S("lc-word-no-lifecycle-cite", "fail", "5,589 players left the game between 2026-11-22 and 2026-11-29.", W, "daypair", **lf)
S("lc-hazard-no-lifecycle-cite", "fail", "The hazard rose between 2026-11-22 and 2026-11-29.", W, "daypair", **lf)
S("lc-survival-no-lifecycle-cite", "fail", "Survival fell between 2026-11-22 and 2026-11-29.", W, "daypair", **lf)
S("lc-churn-faster-no-cite", "fail", "Players churn faster in the window of 2026-11-22 and 2026-11-29.", W, "daypair", **lf)
