import re, sys, json, pickle
from pathlib import Path
PLAN = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md")
MARKER = re.compile(r"^<!-- (file|patch): (\S+) -->\s*$")
FENCE = re.compile(r"^(`{3,})([^`]*)$")
TASK = re.compile(r"^## (?:Manual task|Task) (T\d\d)\b")
lines = PLAN.read_text(encoding="utf-8").split("\n")
blocks = []
task=None; i=0
while i < len(lines):
    line=lines[i]
    if line.startswith("## "):
        m=TASK.match(line); task=m.group(1) if m else None
    f=FENCE.match(line)
    if not f:
        i+=1; continue
    end=i+1
    while end < len(lines):
        c=lines[end].strip()
        if c and set(c)=={"`"} and len(c)>=len(f.group(1)) and lines[end][0]=="`": break
        end+=1
    marked = MARKER.match(lines[i-1]) if i else None
    text="\n".join(lines[i+1:end])+"\n"
    blocks.append(dict(task=task, kind=marked.group(1) if marked else None, path=marked.group(2) if marked else None,
                       info=f.group(2).strip(), text=text, line=i+1, end=end+1, marker_line=i))
    i=end+1
pickle.dump(blocks, open(sys.argv[1] if len(sys.argv)>1 else "blocks.pkl","wb"))
print(len(blocks), sum(1 for b in blocks if b["kind"]=="file"), sum(1 for b in blocks if b["kind"]=="patch"))
