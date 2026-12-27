"""Apply the items of rebase/REV8.md to the design and the contract of a repository, in place.

    python apply_rev8.py REV8.md REPO_ROOT

Each item is `**N. `design:LINE`, replace ...**` (or contract:LINE, or insert) followed by a Now block and a
Must read block between ~~~ lines. A Now text must occur exactly once on its line; otherwise nothing is written.
"""
import re
import sys
from pathlib import Path

rev = Path(sys.argv[1]).read_text()
root = Path(sys.argv[2])
files = {
    "design": root / "analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md",
    "contract": root / "analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md",
}
text = {k: v.read_text().split("\n") for k, v in files.items()}
items = re.split(r"\n\*\*(\d+)\. `(design|contract):(\d+)`, (replace|insert)", rev)
inserts = []
problems = []
count = 0
for i in range(1, len(items), 5):
    n, doc, line, verb, body = int(items[i]), items[i + 1], int(items[i + 2]), items[i + 3], items[i + 4]
    blocks = re.findall(r"~~~\n(.*?)\n~~~", body, re.S)
    count += 1
    if verb == "replace":
        old, new = blocks[0], blocks[1]
        if text[doc][line - 1].count(old) != 1:
            problems.append(f"item {n}: the Now text occurs {text[doc][line - 1].count(old)} times on {doc}:{line}")
            continue
        text[doc][line - 1] = text[doc][line - 1].replace(old, new)
    else:
        inserts.append((doc, line, blocks[0]))
for doc, line, new in sorted(inserts, key=lambda t: -t[1]):
    text[doc].insert(line, new)
if problems:
    print("\n".join(problems))
    sys.exit(1)
for doc, path in files.items():
    path.write_text("\n".join(text[doc]))
print(f"applied {count} items")
