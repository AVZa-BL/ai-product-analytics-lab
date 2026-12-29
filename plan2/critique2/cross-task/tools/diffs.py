import pickle, collections, difflib, os
blocks=pickle.load(open("blocks.pkl","rb"))
by=collections.defaultdict(list)
for b in blocks:
    if b["kind"]=="file": by[b["path"]].append(b)
os.makedirs("diffs",exist_ok=True)
tot=0
for p,v in sorted(by.items()):
    if len(v)<2: continue
    safe=p.replace("analyst-iv-diagnose/","").replace("/","__")
    for a,b in zip(v,v[1:]):
        d=list(difflib.unified_diff(a["text"].splitlines(), b["text"].splitlines(), f"{p}@{a['task']}", f"{p}@{b['task']}", lineterm="", n=2))
        n=sum(1 for l in d if l[:1] in "+-" and not l.startswith(("+++","---")))
        tot+=n
        open(f"diffs/{safe}.{a['task']}-{b['task']}.diff","w").write("\n".join(d)+"\n")
        print(f"{safe:40s} {a['task']}->{b['task']}  changed lines {n}")
print(tot)
