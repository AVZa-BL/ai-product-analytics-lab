from probe import *
import json
def S(label, want, text, cites, fx="case", **f):
    out = run(text, cites, fx, **f)
    got = "pass" if not out else "fail"
    flag = "" if got == want else "   <<<<<< " + ("FALSE PASS" if got == "pass" else "FALSE FAIL")
    print(f"[{label}] want {want} got {got}{flag}\n    {text[:200]}")
    for line in out[:3]: print("      -", line[:170])
rows = json.load(open(ROOT + "/tests/data/rules/reasons.json")) if False else None
import glob
for fn in glob.glob(ROOT + "/tests/data/rules/*.json"):
    for r in json.load(open(fn)):
        if r["id"] == "D13-installs" and r["ok"]:
            WH = r; break
keys = ("section","kind","metric","windows","segment","event","age","cause_kind","predicts","check","expect","action")
f = {k: WH[k] for k in keys if k in WH}
print(WH["cites"])
extra = [L("parameters", name="L", stat="value")]
S("where-pass", "pass", WH["text"], WH["cites"], "case", **f)
S("where-7of14-extra-cite", "fail", WH["text"].replace("7 of the 7", "7 of the 14"), WH["cites"] + extra, "case", **f)
S("where-14of7-extra-cite", "fail", WH["text"].replace("7 of the 7", "14 of the 7"), WH["cites"] + extra, "case", **f)
S("where-7of7-only-days-below-cited", "fail", WH["text"], [c for c in WH["cites"] if "window" not in c], "case", **f)
