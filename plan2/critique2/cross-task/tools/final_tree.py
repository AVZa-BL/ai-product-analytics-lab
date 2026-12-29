import pickle, os
from pathlib import Path
blocks=pickle.load(open("blocks.pkl","rb"))
root=Path("final")
for b in blocks:
    if b["kind"]=="file":
        p=root/b["path"]; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(b["text"])
print(sum(1 for _ in root.rglob("*") if _.is_file()))
