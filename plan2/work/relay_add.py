"""Append the notes of finished tasks to work/relay.md, which every later writer reads (usage: relay_add.py T18 [T19 ...]).
A task already in the file is skipped, so the script can be run again after every layer."""
import json, sys
from pathlib import Path
P2 = Path(__file__).resolve().parent.parent
out = P2 / "work" / "relay.md"
text = out.read_text(encoding="utf-8") if out.exists() else (
    "# Notes of finished tasks for the tasks after them (written by the lead after each layer; read the ones that name your task, your module or a file you touch)\n"
    "# Where a note and the built tree disagree, the built tree wins.\n")
for tid in sys.argv[1:]:
    marker = f"\n## From {tid}\n"
    if marker in text:
        print(tid, "already in relay.md"); continue
    r = json.loads((P2 / "status" / f"{tid}.result.json").read_text(encoding="utf-8"))
    block = marker
    block += f"({r['title']}; {r['collected_tests']} tests; contract changes: {len(r['contract_changes'])})\n"
    for key, label in (("notes_for_later_tasks", "For later tasks"), ("deviations_from_task", "Where it differs from its task entry"), ("contract_changes", "Contract changes")):
        items = r.get(key) or []
        if items:
            block += f"\n{label}:\n" + "".join(f"- {i if isinstance(i, str) else json.dumps(i, ensure_ascii=False)}\n" for i in items)
    text += block
    print(tid, "added")
out.write_text(text, encoding="utf-8")
