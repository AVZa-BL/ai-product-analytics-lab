import json, re, sys, collections
sys.path.insert(0, ".")
import build
from lib import *
R = json.load(open(build.OUT))
meta = json.load(open("meta.json"))["meta"]
M = {m["cell"]: m for m in meta}
METRIC_FAMS = {"movement", "split", "range", "relation", "funnel", "premise", "retention", "lifecycle"}
out = {}
# counts per contract section
secs = collections.OrderedDict()
rows = collections.defaultdict(set)
for t in build.TABLES:
    if t["header"][-2:] == ["Pass", "Fail"]:
        for r in t["rows"]:
            rows[t["section"]].add(r["cells"][0])
for it in build.ITEMS.values():
    sec = build.ROWSEC[it["line"]]
    d = secs.setdefault(sec, dict(rows=len(rows[sec]), items=0, itemsP=0, itemsF=0, pointers=0, report=0, records=0, recP=0, recF=0, repeats=0))
    d["items"] += 1
    d["itemsP" if it["pf"] == "P" else "itemsF"] += 1
    if it["n"] in build.POINTERS: d["pointers"] += 1
    if it["n"] in build.REPORT_TEXT: d["report"] += 1
for r in R:
    sec = r["row"].split()[0]
    d = secs[sec]
    d["records"] += 1
    d["recP" if r["ok"] else "recF"] += 1
    if r["repeat_of"]: d["repeats"] += 1
out["by_section"] = secs
out["derived_cells"] = [m["cell"] for m in meta if m["derived"] and not m["repeat_item"]]
out["repeat_cells"] = {m["cell"]: R[i]["repeat_of"] for i, m in enumerate(meta) if m["repeat_item"]}
dis = []
nom = []
for r, m in zip(R, meta):
    if m["derived"]:
        mf = metric_for(r["cites"]); af = "1" if any("[D1]" in c for c in r["cites"]) else "none"
        if mf != r["metric"] or af != r["age"]:
            dis.append((r["cell"], r["metric"], mf, r["age"], af))
    fams = {c.split(".")[0] for c in r["cites"] if not c.startswith("brief")}
    if not (fams & METRIC_FAMS) and not (fams <= {"installs", "window"} and "installs" in fams):
        nom.append((r["cell"], r["metric"], sorted(fams)))
out["kept_fields_disagree"] = dis
out["metric_defaulted"] = nom
out["records"] = len(R)
json.dump(out, open("notes.json", "w"), indent=1)
print(json.dumps(out, indent=1)[:6000])
