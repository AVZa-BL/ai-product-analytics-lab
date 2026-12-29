import re, glob, collections, os
tree=""
for f in glob.glob("final/analyst-iv-diagnose/**/*",recursive=True):
    if os.path.isfile(f) and "case_numbers" not in f: tree+=open(f,errors="ignore").read()+"\n"
# also slice-1 names ok
missing=collections.defaultdict(list)
pat=re.compile(r"`([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)(?:\(\))?`")
seen=set()
for t in range(0,38):
    txt=open(f"prose/T{t:02d}.txt").read()
    for m in pat.finditer(txt):
        name=m.group(1)
        if not (("_" in name) or re.search(r"[a-z][A-Z]",name) or "." in name): continue
        if name.endswith((".py",".json",".csv",".md")): continue
        parts=name.split(".")
        key=(t,name)
        if key in seen: continue
        seen.add(key)
        # check last component and the full
        ok = name in tree or all(p in tree for p in parts)
        last=parts[-1]
        if not re.search(r"(?<![A-Za-z0-9_])"+re.escape(last)+r"(?![A-Za-z0-9_])",tree): ok=False
        if not ok: missing[name].append(t)
for n,ts in sorted(missing.items()): print(n, ts)
print(len(missing))
