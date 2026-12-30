import json
import sys
from collections import Counter
from pathlib import Path

for folder in sys.argv[1:]:
    path = Path(folder) / "diagnosis.json"
    if not path.exists():
        print(f"{folder}: no diagnosis.json (read its stderr record)")
        continue
    report = json.loads(path.read_text())
    logs = {log["stage"]: log["attempts"] for log in report["attempts"]}
    calls = sum(len(attempts) for attempts in logs.values())
    dropped = Counter(c for item in report["dropped"] for c in {p["code"] for p in item["problems"]})
    raised = Counter(line[1 : line.index("]")] for a in sum(logs.values(), []) for line in a["problems"])
    print(f"{folder}: status {report['status']}; calls {calls}; repairs {calls - len(logs)}; "
          f"kept {len(report['sentences'])}; dropped {len(report['dropped'])}")
    print(f"  dropped by code: {dict(sorted(dropped.items())) or 'none'}")
    print(f"  raised by code, every attempt: {dict(sorted(raised.items())) or 'none'}")
    for item in report["dropped"]:
        last = logs["draft"][-1]
        text = json.loads(last["answer"])["sentences"][int(item["id"][1:]) - 1]["text"]
        print(f"  {item['id']} ({item['section']}): {text!r}")
        for line in last["problems"]:
            if f"] {item['id']}:" in line:
                print(f"    {line!r}")
