"""Apply work/final-edit-{a,b,c}.json to final.json: replace the named fields of the named tasks, nothing else.
Refuses an unknown task or field; keeps final.json in the form the checkers read; backs the old file up once."""
import json, shutil, sys
from pathlib import Path
P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
raw = FINAL.read_text(encoding="utf-8")
data = json.loads(raw)
assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
by_id = {t["id"]: t for t in data["tasks"]}
changed = {}
for k in "abc":
    patch = json.loads((P2 / "work" / f"final-edit-{k}.json").read_text(encoding="utf-8"))
    for tid, fields in patch.items():
        if tid not in by_id:
            sys.exit(f"patch {k}: unknown task {tid}")
        for name, value in fields.items():
            if name not in by_id[tid]:
                sys.exit(f"patch {k}: {tid} has no field {name}")
            if by_id[tid][name] != value:
                by_id[tid][name] = value
                changed.setdefault(tid, []).append(name)
bad = [t["id"] for t in data["tasks"] if t["copies"]]
if bad:
    sys.exit(f"copies not empty after the patches: {bad}")
backup = P2 / "work" / "patches" / "final.json.before-rebase-edit"
backup.parent.mkdir(parents=True, exist_ok=True)
if not backup.exists():
    shutil.copyfile(FINAL, backup)
FINAL.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
print(sum(len(v) for v in changed.values()), "fields changed in", len(changed), "tasks")
print({k: len(v) for k, v in changed.items()})
