"""Make the risk of T08 and T12 in final.json say what their finished sections say (the assembled index prints final.json's rating, the section its own).
Idempotent, with a backup; writes final.json in its exact form (json.dumps(indent=1, ensure_ascii=False), no final newline).
T08: section says high (list said medium). T12: section says medium (list said low)."""
import json
import os
import shutil
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
BACKUP = P2 / "work" / "patches" / "final.json.before-risk"
WANT = {"T08": "high", "T12": "medium"}

raw = FINAL.read_text(encoding="utf-8")
data = json.loads(raw)
assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
changed = []
for task in data["tasks"]:
    if task["id"] in WANT and task["risk"] != WANT[task["id"]]:
        changed.append(f"{task['id']}: {task['risk']} -> {WANT[task['id']]}")
        task["risk"] = WANT[task["id"]]
if not changed:
    print("nothing to change")
else:
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if not BACKUP.exists():
        shutil.copyfile(FINAL, BACKUP)
    tmp = FINAL.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, FINAL)
    print("; ".join(changed))
