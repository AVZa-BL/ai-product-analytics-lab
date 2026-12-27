import json, sys
sys.path.insert(0, ".")
import build
recs, notes = build.main()
KEYS = ["id","ok","why","section","kind","text","cites","metric","windows","segment","event","age","cause_kind","predicts","check","action","expect","fixture","others","prior","row","cell","line","repeat_of","battery","notation_cites"]
out = [{k: r[k] for k in KEYS} for r in recs]
json.dump(out, open(build.OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "records written to", build.OUT)
json.dump({"notes": {k: v for k, v in notes.items()}, "meta": [{"cell": r["cell"], "item": r["_item"], "derived": r["_derived"], "base": r["_base"], "repeat_item": r["_repeat_item"]} for r in recs]}, open("meta.json", "w"), indent=1)
