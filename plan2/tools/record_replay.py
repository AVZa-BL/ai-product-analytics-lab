#!/usr/bin/env python3
"""Record a clean replay for the plan document.

usage: record_replay.py REPORT.json ROUND

REPORT.json is what `replay_plan.py --report` wrote. This writes assembly/data/replay.json, the one place the
prose of the document takes its replay numbers from: build_parts.py reads it, and lint_document.py refuses a
document whose blocks no longer hash to the recorded digest (so the sentence "replay N is clean" can only stand
in a document whose code blocks are the ones that were replayed). Refuses a report that is not clean: any fatal
problem, any output difference (fix it, or normalise it in replay_plan.py if it is noise), or no whole-suite count.
"""

from __future__ import annotations

import datetime
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "assembly" / "data"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if not report.get("ok") or report.get("fatal"):
        print("record_replay: the replay has fatal problems; nothing recorded", file=sys.stderr)
        return 1
    if report.get("soft"):
        print(f"record_replay: the replay has {len(report['soft'])} output difference(s); fix or normalise them first", file=sys.stderr)
        return 1
    if not report.get("tests") or not report.get("digest"):
        print("record_replay: the report holds no whole-suite count or no digest; was it made by this version of replay_plan.py?", file=sys.stderr)
        return 1
    record = {
        "round": int(sys.argv[2]),
        "date": datetime.date.today().isoformat(),
        "files": report["files"],
        "patches": report["patches"],
        "commands": report["commands"],
        "differences": len(report["soft"]),
        "fatal": len(report["fatal"]),
        "tests": report["tests"],
        "digest": report["digest"],
    }
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "replay.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(f"record_replay: {record}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
