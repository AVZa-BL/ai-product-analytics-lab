"""Build work/review/inputs.json: for each of the 147 findings of the whole-plan critique, the facts the review
writers need (the critic's claim, the triage, the fixer's note) and the disposition that the sources fix.

Run:  python3 -I work/review/make_inputs.py      (from P2; reads only, writes work/review/inputs.json and chunk files)
"""
import glob
import json
import re
from pathlib import Path

P2 = Path(__file__).resolve().parents[2]
W = P2 / "work"
OUT = W / "review"

crit = json.load(open(W / "critique2_result_inner.json", encoding="utf-8"))
standing = {f["id"]: f for f in crit["standing"]}
triage = crit["triage"]

# ---- the owner questions of the critique, by the number they got in owner_questions.json
QMAP = {"Q-ADV": "Q31", "Q-ROLES": "Q32", "Q-KIND": "Q33", "Q-PP": "Q34", "Q-ZERO": "Q35", "Q-REV": "Q36",
        "Q-CLOSING": "Q37", "Q-LIVEFAIL": "Q38", "Q-RAW": "Q39"}
live = {q["id"]: q for q in json.load(open(P2 / "assembly/data/owner_questions.json", encoding="utf-8"))}
assert all(v in live for v in QMAP.values())

# ---- fixer notes, by finding id (composite ids split, a lens prefix cut)
notes: dict[str, list[dict]] = {}
group_notes: dict[str, list[dict]] = {}
for fn in sorted(glob.glob(str(W / "fixd_chunk*_result.json"))):
    for g in json.load(open(fn, encoding="utf-8"))["fixed"]:
        for x in g["findings"]:
            raw = x["id"]
            if raw in QMAP or raw in ("a", "b", "c", "d", "e", "f", "g") or raw.startswith("build-marks"):
                group_notes.setdefault(g["group"], []).append({"label": raw, "outcome": x["outcome"], "note": x["note"]})
                continue
            for part in raw.split(" / "):
                fid = part.split("/")[-1] if part.startswith("citations/") else part
                notes.setdefault(fid, []).append({"group": g["group"], "outcome": x["outcome"], "note": x["note"]})

groups = {g["group"]: g for g in triage["fix_groups"]}
group_of = {i: g["group"] for g in triage["fix_groups"] for i in g["finding_ids"]}
deferred = {x["finding_id"]: x for x in triage["deferred"]}
rejected = {x["finding_id"]: x for x in triage["rejected"]}
owner = {i: q for q in triage["owner_questions"] for i in q["finding_ids"]}
REFUTED = {"STAT1-02", "XT-04"}  # rejected because the claim itself is wrong (the others: left as they are on purpose)

inputs = []
for fid, f in standing.items():
    rec = {"id": fid, "severity": f["severity"], "lens": f["lens"], "area_critic": f["area"], "claim_critic": f["claim"],
           "tasks_in_text": sorted(set(re.findall(r"\bT\d\d\b", f["claim"] + " " + f["area"])))}
    if fid in owner:
        q = owner[fid]
        rec.update(disposition="owner_question", question=QMAP[q["id"]],
                   source=f"triage: owner question {q['id']} (live {QMAP[q['id']]}): {q['question']} Why it matters: {q['why_it_matters']} "
                          f"Recommended: {q['recommended']}. Built: see the question.",
                   fixer_notes=[x for x in group_notes.get("FD", []) if x["label"] == q["id"]])
    elif fid in deferred:
        d = deferred[fid]
        m = re.search(r"owner question (Q\d+)", d["record_as"])
        if m:
            rec.update(disposition="owner_question", question=m.group(1))
        else:
            rec.update(disposition="left_on_purpose")
        rec["source"] = f"triage, deferred: {d['why']} Recorded as: {d['record_as']}"
        rec["fixer_notes"] = notes.get(fid, [])
    elif fid in rejected:
        rec.update(disposition="refuted" if fid in REFUTED else "left_on_purpose")
        rec["source"] = f"triage, rejected: {rejected[fid]['why']}"
        rec["fixer_notes"] = notes.get(fid, [])
    else:
        gid = group_of[fid]
        g = groups[gid]
        ns = notes.get(fid, [])
        outs = {x["outcome"] for x in ns}
        rec["disposition"] = "left_on_purpose" if outs == {"not fixed on purpose"} else "fixed"
        rec["group"] = f"{gid}: {g['title']}"
        rec["group_tasks"] = g["tasks"]
        rec["source"] = f"triage, fix group {gid} ({g['title']}): {g['instructions']}"
        rec["fixer_notes"] = ns if ns else group_notes.get(gid, [])
        if not ns:
            rec["note_missing"] = "no note names this finding; the group's own notes are given"
    inputs.append(rec)

order = sorted(inputs, key=lambda r: (r["lens"], r["id"]))
(OUT / "inputs.json").write_text(json.dumps(order, indent=1, ensure_ascii=False), encoding="utf-8")

# ---- chunks of about the same size in characters
CHUNK_CHARS = 38_000
chunks, cur, size = [], [], 0
for r in order:
    n = len(json.dumps(r, ensure_ascii=False))
    if cur and size + n > CHUNK_CHARS:
        chunks.append(cur)
        cur, size = [], 0
    cur.append(r)
    size += n
if cur:
    chunks.append(cur)
for i, c in enumerate(chunks, 1):
    (OUT / f"chunk-{i:02d}.in.json").write_text(json.dumps(c, indent=1, ensure_ascii=False), encoding="utf-8")
import collections
print(len(order), "findings;", len(chunks), "chunks;", [len(c) for c in chunks])
print(collections.Counter(r["disposition"] for r in order))
print("owner_question:", sorted((r["id"], r["question"]) for r in order if r["disposition"] == "owner_question"))
print("no note:", sorted(r["id"] for r in order if r.get("note_missing")))
