"""Replace the fenced body of every block that is the LAST quote of one of the 22 derived files with the
sandbox file's exact text (group F18; only the fenced bodies change).

    python3 -I patch_sections.py [--check]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SANDBOX = P2 / "sandbox2"
PROJECT = "analyst-iv-diagnose"
BLOCK = re.compile(
    r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n"
    r"(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)",
    re.S,
)
NAMES = (
    "cli draft errors fence figures inputs ledger problems quotes readers/table readers/text repair "
    "report tables verify verify_claims verify_evidence verify_figures vocab"
).split()
PATHS = {f"{PROJECT}/src/analyst_iv_diagnose/{n}.py" for n in NAMES} | {
    f"{PROJECT}/tests/{n}.py" for n in ("blanks", "conftest", "test_independence")
}


def main() -> int:
    check = "--check" in sys.argv
    files = sorted((P2 / "sections").glob("T[0-9][0-9].md"))
    last: dict[str, str] = {}
    for p in files:
        for m in BLOCK.finditer(p.read_text(encoding="utf-8")):
            if m.group("kind") == "file":
                last[m.group("path")] = p.stem
    touched = 0
    for p in files:
        text = p.read_text(encoding="utf-8")
        out, pos, n = [], 0, 0
        for m in BLOCK.finditer(text):
            path = m.group("path")
            if m.group("kind") != "file" or path not in PATHS or last[path] != p.stem:
                continue
            now = (SANDBOX / path).read_text(encoding="utf-8")
            assert now.endswith("\n") and not now.endswith("\n\n"), path
            new_body = now[:-1]
            body = m.group("body")
            assert body is not None, path
            if new_body == body:
                continue
            out.append(text[pos : m.start("body")])
            out.append(new_body)
            pos = m.end("body")
            n += 1
            print(f"{p.stem}: {path}")
        if n:
            out.append(text[pos:])
            touched += 1
            if not check:
                p.write_text("".join(out), encoding="utf-8")
    print(f"{touched} sections {'would change' if check else 'changed'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
