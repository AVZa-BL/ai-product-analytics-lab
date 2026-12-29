"""Extract the last block of every file path of the plan into a folder (no git needed). usage: extract_final.py PLAN OUT"""
import re, sys
from pathlib import Path
MARKER = re.compile(r"^<!-- (file|patch): (\S+) -->\s*$")
FENCE = re.compile(r"^(`{3,})([^`]*)$")
TASK = re.compile(r"^## (?:Manual task|Task) (T\d\d)\b")
lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
task=None; i=0; files={}; patches=[]
history={}
while i < len(lines):
    line=lines[i]
    if line.startswith("## "):
        f=TASK.match(line); task=f.group(1) if f else None
    fence=FENCE.match(line)
    if not fence: i+=1; continue
    end=i+1
    while end < len(lines):
        c=lines[end].strip()
        if c and set(c)=={"`"} and len(c)>=len(fence.group(1)) and lines[end][0]=="`": break
        end+=1
    m=MARKER.match(lines[i-1]) if i else None
    if task and m:
        text="".join(f"{r}\n" for r in lines[i+1:end])
        if m.group(1)=="file":
            files[m.group(2)]=text; history.setdefault(m.group(2),[]).append(task)
        else:
            patches.append((task,m.group(2),text))
    i=end+1
for p,t in files.items():
    q=out/p; q.parent.mkdir(parents=True,exist_ok=True); q.write_bytes(t.encode())
for n,(task,p,t) in enumerate(patches):
    (out/f"_patch{n}_{task}.diff").write_text(t)
import json
(out/"_history.json").write_text(json.dumps(history,indent=0))
print(len(files),"files",len(patches),"patches")
