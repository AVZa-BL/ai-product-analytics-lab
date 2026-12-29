import pickle, collections
blocks=pickle.load(open("blocks.pkl","rb"))
by=collections.defaultdict(list)
for b in blocks:
    if b["kind"]=="file": by[b["path"]].append(b)
multi={p:v for p,v in by.items() if len(v)>1}
print(len(by), len(multi))
for p,v in sorted(multi.items()):
    print(p, [ (b["task"], b["line"], b["text"].count("\n")) for b in v])
