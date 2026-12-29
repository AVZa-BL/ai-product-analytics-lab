#!/usr/bin/env python3
"""Say, for one plan section, whether re-expanding its template is safe, and which quoted files it would change.

    python3 section_state.py T36 [T37 ...]          (env PLAN_SANDBOX, run from anywhere)

A quoted file block of a section is
  - "latest"     when no later section quotes the same path: the section must quote the sandbox file as it is now;
  - "superseded" when a later section quotes it again: the replay writes the file at this task, so the block must keep
                 the text of THAT era and a re-expansion of the template, which quotes the sandbox as it is now, would
                 break the replay if the sandbox file has changed since.
Output per section: the blocks that differ from the sandbox now, marked latest or SUPERSEDED. Re-expansion is safe only
when no SUPERSEDED block differs (for those, patch the latest-quoting section instead). The recorded output of a RUN
marker is not looked at here.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

P2 = Path(os.environ.get("P2", "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"))
SANDBOX = Path(os.environ.get("PLAN_SANDBOX", str(P2 / "sandbox2"))).resolve()
BLOCK = re.compile(r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)


def blocks(section: Path):
    text = section.read_text(encoding="utf-8")
    for m in BLOCK.finditer(text):
        if m.group("kind") == "file":
            body = m.group("body")
            yield m.group("path"), ("" if body is None else body + "\n")


def main() -> int:
    wanted = sys.argv[1:]
    files = sorted(p for p in (P2 / "sections").glob("T[0-9][0-9].md"))
    order = [p.stem for p in files]
    quotes: dict[str, list[tuple[str, str]]] = {}
    for p in files:
        for path, body in blocks(p):
            quotes.setdefault(path, []).append((p.stem, body))
    bad = 0
    for t in wanted:
        if t not in order:
            print(f"{t}: no such section")
            return 2
        n_latest = n_same = 0
        diffs = []
        for path, body in blocks(P2 / "sections" / f"{t}.md"):
            later = [s for s, _ in quotes[path] if order.index(s) > order.index(t)]
            f = SANDBOX / path
            now = f.read_text(encoding="utf-8") if f.exists() else None
            same = now == body
            n_same += same
            if not later:
                n_latest += 1
            if not same:
                diffs.append((path, "SUPERSEDED by " + later[-1] if later else "latest", "file missing" if now is None else "differs"))
        unsafe = [d for d in diffs if d[1].startswith("SUPERSEDED")]
        print(f"{t}: {n_same} quoted blocks equal the sandbox now, {len(diffs)} differ ({n_latest} blocks are the latest quote of their file); re-expansion is {'UNSAFE' if unsafe else 'safe'}")
        for d in diffs:
            print(f"   {d[1]:28} {d[2]:12} {d[0]}")
        bad += bool(unsafe)
    return 0


if __name__ == "__main__":
    sys.exit(main())
