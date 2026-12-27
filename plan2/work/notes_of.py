"""What finished build tasks tell the tasks that come after them (slice 2 build).

usage: python3 notes_of.py T05 T06          the notes, the contract changes and the files of those tasks
       python3 notes_of.py --for T11        the same for every finished task that T11 depends on, directly or
                                            through other tasks, in task order

Prints only what a later writer needs: the files the task created, its notes for later tasks and its
contract changes (never the list of hand-made changes). Read-only.
"""

import json
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent


def closure(tasks: dict[str, dict], start: str) -> list[str]:
    seen: set[str] = set()
    todo = list(tasks[start]["depends_on"])
    while todo:
        t = todo.pop()
        if t in seen or t not in tasks:
            continue
        seen.add(t)
        todo.extend(tasks[t]["depends_on"])
    return sorted(seen)


def main() -> None:
    args = sys.argv[1:]
    final = json.loads((P2 / "final.json").read_text(encoding="utf-8"))
    tasks = {t["id"]: t for t in final["tasks"]}
    if args[:1] == ["--for"]:
        assert len(args) == 2 and args[1] in tasks, "usage: notes_of.py --for Tnn"
        ids = closure(tasks, args[1])
    else:
        assert args and all(a in tasks for a in args), "usage: notes_of.py Tnn [Tnn ...]"
        ids = args
    shown = 0
    for tid in ids:
        path = P2 / "status" / f"{tid}.result.json"
        if not path.exists():
            continue
        d = json.loads(path.read_text(encoding="utf-8"))
        shown += 1
        print(f"===== {tid} {d.get('title')}")
        print("files: " + ", ".join(list(d.get("source_files") or []) + list(d.get("test_files") or [])))
        for i, c in enumerate(d.get("contract_changes") or [], 1):
            print(f"contract change {i}: {c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)}")
        for i, n in enumerate(d.get("notes_for_later_tasks") or [], 1):
            print(f"note {i}: {n}")
        print()
    print(f"{shown} finished task(s) shown")


if __name__ == "__main__":
    main()
