#!/usr/bin/env python3
"""Independent check of the Origin lines of the derived files (F18): for each header, the block path
and the line range must frame a fenced block of that path in slice 1's plan at the named commit.
usage: check_origin_lines.py REPO SANDBOX_PKG_ROOT"""
import re, subprocess, sys, pathlib
repo, root = sys.argv[1], pathlib.Path(sys.argv[2])
PLAN = "analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md"
plans = {}
def plan(commit):
    if commit not in plans:
        plans[commit] = subprocess.run(["git", "-C", repo, "show", f"{commit}:{PLAN}"], capture_output=True, text=True, check=True).stdout.split("\n")
    return plans[commit]
bad = ok = 0
for f in sorted(list(root.glob("src/analyst_iv_diagnose/**/*.py")) + list(root.glob("tests/*.py"))):
    head = []
    for line in f.read_text(encoding="utf-8").split("\n"):
        if not line.startswith("#"):
            break
        head.append(line[1:].strip())
    text = " ".join(head)
    m = re.search(r"\(commit ([0-9a-f]{7,40});.*?the block `([^`]+)`,? lines (\d+) to (\d+) of `([^`]+)`", text)
    if not m:
        if text.startswith("Origin:"):
            print("UNPARSED", f.relative_to(root)); bad += 1
        continue
    commit, path, a, b, doc = m.group(1), m.group(2), int(m.group(3)), int(m.group(4)), m.group(5)
    if doc != PLAN:
        print("OTHER DOC", f.relative_to(root), doc); bad += 1; continue
    L = plan(commit)               # 1-based line n is L[n-1]
    before, first, last, after = L[a - 2], L[a - 1], L[b - 1], L[b]
    marker_ok = path in "\n".join(L[max(0, a - 6):a - 1])
    fence_ok = before.startswith("```") and after.strip() == "```"
    status = "ok" if (marker_ok and fence_ok) else "BAD"
    if status == "ok": ok += 1
    else: bad += 1
    print(f"{status:3} {str(f.relative_to(root)):42} {commit} {a}-{b} marker={marker_ok} fences={fence_ok} before={before[:14]!r} after={after[:6]!r}")
print(f"{ok} ok, {bad} bad")
