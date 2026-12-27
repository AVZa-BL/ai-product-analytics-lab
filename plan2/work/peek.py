"""Compact look at the result files of finished build tasks (slice 2 plan).

usage: python3 peek.py [--all] [--mark]
  default: the tasks whose result file is new since the last --mark
  --all:   every finished task
  --mark:  remember the tasks shown, so that the next call shows only newer ones

Prints one line of flags per task, the contract changes in full, the deviations and the unverified items cut
to a few hundred characters, and the hand-made changes that no test refused.
"""

import json
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
STATUS = P2 / "status"
SEEN = P2 / "work" / "peek_seen.json"
CUT = 230


def cut(text: str) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= CUT else text[: CUT - 1] + "…"


def main() -> None:
    show_all = "--all" in sys.argv[1:]
    mark = "--mark" in sys.argv[1:]
    seen = set(json.loads(SEEN.read_text())) if SEEN.exists() else set()
    done = sorted(p.name.split(".")[0] for p in STATUS.glob("T*.result.json"))
    todo = [t for t in done if show_all or t not in seen]
    print(f"{len(done)} result files; showing {len(todo)}: {', '.join(todo) or 'none'}")
    for tid in todo:
        d = json.loads((STATUS / f"{tid}.result.json").read_text(encoding="utf-8"))
        muts = d.get("mutations") or []
        uncaught = [m for m in muts if not m.get("caught")]
        flags = {
            "tests": d.get("collected_tests"),
            "green": d.get("green"),
            "ruff": d.get("ruff_clean"),
            "quote": d.get("quote_check_clean"),
            "red": d.get("red_confirmed"),
            "examples": d.get("examples_passing"),
            "mut": f"{len(muts) - len(uncaught)}/{len(muts)}",
            "cuts": len(d.get("cuts") or []),
            "src": len(d.get("source_files") or []),
        }
        print(f"\n=== {tid} {d.get('title')!r}")
        print("   " + " ".join(f"{k}={v}" for k, v in flags.items()))
        for c in d.get("contract_changes") or []:
            print(f"   CONTRACT CHANGE: {c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)}")
        if not (d.get("contract_changes") or []):
            print("   contract changes: none")
        for m in uncaught:
            print(f"   NOT REFUSED BY ANY TEST: {cut(m.get('change'))}")
        for i, x in enumerate(d.get("deviations_from_task") or [], 1):
            print(f"   deviation {i}: {cut(x)}")
        for i, x in enumerate(d.get("unverified") or [], 1):
            print(f"   unverified {i}: {cut(x)}")
    if mark:
        SEEN.write_text(json.dumps(sorted(seen | set(todo))))
        print(f"\nmarked {len(todo)} as seen")


if __name__ == "__main__":
    main()
