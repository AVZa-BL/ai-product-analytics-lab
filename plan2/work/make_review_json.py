"""Make assembly/data/review.json from the facts that the sources fix (work/review/inputs.json: severity,
disposition, question) and the texts that the review writers wrote (work/review/out-*.json, out-lenses.json).

usage (from P2):  python3 -I work/make_review_json.py [--write]
Without --write it checks and prints the counts; with --write it writes assembly/data/review.json (the form of
json.dumps(indent=1, ensure_ascii=False), a final newline).
"""
import collections
import glob
import json
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parents[1]
R = P2 / "work" / "review"
DATE = "2026-12-29"  # the day the critique of the whole plan ran

inputs = json.load(open(R / "inputs.json", encoding="utf-8"))
facts = {r["id"]: r for r in inputs}
texts: dict[str, dict] = {}
for fn in sorted(glob.glob(str(R / "out-[0-9]*.json"))):
    for x in json.load(open(fn, encoding="utf-8")):
        assert x["id"] not in texts, f"{x['id']} written twice"
        texts[x["id"]] = x
assert set(texts) == set(facts), (sorted(set(facts) - set(texts)), sorted(set(texts) - set(facts)))
lens = json.load(open(R / "out-lenses.json", encoding="utf-8"))
assert len(lens["lenses"]) == 19

findings = []
for fid in sorted(facts, key=lambda i: (facts[i]["lens"], i)):
    f, t = facts[fid], texts[fid]
    rec = {"id": fid, "severity": f["severity"], "area": t["area"], "claim": t["claim"], "disposition": f["disposition"],
           "note": t["note"], "tasks": sorted(set(t["tasks"]))}
    if f["disposition"] == "owner_question":
        rec["question"] = f["question"]
    findings.append(rec)

review = {"date": DATE, "summary": lens["summary"],
          "lenses": [{"name": x["name"], "checked": x["checked"], "not_checked": x["not_checked"]} for x in lens["lenses"]],
          "findings": findings}
print(len(findings), "findings;", dict(collections.Counter(f["disposition"] for f in findings)), dict(collections.Counter(f["severity"] for f in findings)))
if "--write" in sys.argv:
    (P2 / "assembly/data/review.json").write_text(json.dumps(review, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote assembly/data/review.json")
