"""T12's entry in final.json after the writer edited a fifth file (idempotent, with a backup).

The entry lists four files under `modifies_existing` (computed_table.py, tables.py, gates.py, report.py). The writer also edited
`diagnose.py`, which T10 created and T12 depends on: relayed note 1 of T11 said that the four ValueErrors that T11 raises must
become questions (a Question per stop) and that the only place that can do it is the function of diagnose.py that catches them.
The edit is legitimate under the rule of check_final (the editor of a plan-created file is in a higher layer than the creator and
has the creator in its dependency closure), so the entry is made to say it: a reader of final.json (the coverage lens of the
critics) would otherwise report the fifth file as an undeclared edit.

Refuses to run until T12 has a result (the writer reads its entry; the entry changes after it). Writes final.json in its exact
form (json.dumps(indent=1, ensure_ascii=False), no final newline).
"""
import json
import os
import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
BACKUP = P2 / "work" / "patches" / "final.json.before-t12-diagnose"
ADD = "analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py"


def main() -> None:
    if not (P2 / "status" / "T12.result.json").is_file():
        raise SystemExit("T12 has no result yet: its writer reads this entry; nothing changed")
    raw = FINAL.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
    task = next(t for t in data["tasks"] if t["id"] == "T12")
    if ADD in task["modifies_existing"]:
        print("nothing to change")
        return
    task["modifies_existing"].append(ADD)
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if not BACKUP.exists():
        shutil.copyfile(FINAL, BACKUP)
    out = json.dumps(data, indent=1, ensure_ascii=False)
    tmp = FINAL.with_suffix(".json.tmp")
    tmp.write_text(out, encoding="utf-8")
    os.replace(tmp, FINAL)
    print("T12: modifies_existing +", ADD)


if __name__ == "__main__":
    sys.exit(main())
