"""Shared loading: plan lines, fenced blocks, task sections, committed headings."""
import re, json
from pathlib import Path

ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
PLAN = ROOT / "assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
DESIGN = ROOT / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md"
CONTRACT = ROOT / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
WORKING = ROOT / "contract/CONTRACT.md"

plan_lines = PLAN.read_text(encoding="utf-8").split("\n")

FENCE = re.compile(r"^(`{3,})([^`]*)$")

def fenced_mask(lines):
    """mask[i] True if line i is inside (or is the fence line of) a fenced block; also kind of block."""
    mask = [False] * len(lines)
    kind = [None] * len(lines)
    i = 0
    while i < len(lines):
        m = FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        n = len(m.group(1))
        end = i + 1
        while end < len(lines):
            c = lines[end].strip()
            if c and set(c) == {"`"} and len(c) >= n and lines[end][0] == "`":
                break
            end += 1
        info = m.group(2).strip()
        marker = lines[i - 1] if i else ""
        k = "file" if marker.startswith("<!-- file:") else "patch" if marker.startswith("<!-- patch:") else (info or "plain")
        for j in range(i, min(end + 1, len(lines))):
            mask[j] = True
            kind[j] = k
        i = end + 1
    return mask, kind

mask, kind = fenced_mask(plan_lines)

def task_of_line():
    cur = None
    out = [None] * len(plan_lines)
    for i, l in enumerate(plan_lines):
        if l.startswith("## "):
            m = re.match(r"^## (?:Manual task|Task) (T\d\d)\b", l)
            cur = m.group(1) if m else "§" + l[3:40]
        out[i] = cur
    return out

task = task_of_line()

def headings(path):
    hs = {}
    for l in Path(path).read_text(encoding="utf-8").split("\n"):
        m = re.match(r"^(#{2,3}) (\d+(?:\.\d+)?)\.? (.*)$", l)
        if m:
            hs[m.group(2)] = m.group(3)
    return hs

contract_h = headings(CONTRACT)
design_h = headings(DESIGN)
