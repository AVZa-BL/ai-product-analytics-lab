import json, glob, sys
want = {"diagnose.py":[168,221,222,461,462,463,464], "hypotheses.py":[672], "quality.py":[244]}
hit=set()
files=glob.glob("hit_*.json")
for f in files:
    for fn,l in json.load(open(f)): hit.add((fn,l))
print(len(files),"hit files:", [f[4:-5] for f in files])
for fn,ls in want.items():
    print(fn, {l:((fn,l) in hit) for l in ls})
