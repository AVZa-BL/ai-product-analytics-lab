#!/usr/bin/env python3
"""Compare the fenced file blocks of slice 1's plan at two commits: diff_plan_blocks.py REPO OLD NEW"""
import re, subprocess, sys
repo, old, new = sys.argv[1:4]
PLAN = "analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md"
def blocks(c):
    L = subprocess.run(["git", "-C", repo, "show", f"{c}:{PLAN}"], capture_output=True, text=True, check=True).stdout.split("\n")
    out, i = {}, 0
    while i < len(L):
        m = re.match(r"<!-- file: (\S+) -->", L[i])
        if m and i + 1 < len(L) and L[i + 1].startswith("```"):
            j = i + 2
            while not L[j].startswith("```"):
                j += 1
            out.setdefault(m.group(1), []).append("\n".join(L[i + 2:j]))
            i = j
        i += 1
    return out
a, b = blocks(old), blocks(new)
same = diff = 0
for p in sorted(set(a) | set(b)):
    if a.get(p) == b.get(p):
        same += 1
    else:
        diff += 1
        print("DIFFERS", p, len(a.get(p, [])), "->", len(b.get(p, [])))
print(same, "same,", diff, "differ")
