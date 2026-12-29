import re, glob, os, collections
rows=[]
for f in sorted(glob.glob("diffs/*.diff")):
    name=os.path.basename(f)
    m=re.match(r"(.*)\.(T\d\d)-(T\d\d)\.diff$",name)
    safe,a,b=m.groups()
    n=sum(1 for l in open(f) if l[:1] in "+-" and not l.startswith(("+++","---")))
    base=safe.split("__")[-1]
    stem=base.rsplit(".",1)[0]
    prose=open(f"prose/{b}.txt").read().split("\n")
    # lines that mention the stem, excluding the "- Modify:"/"Create:" file list and <!-- file --> markers
    hits=[l for l in prose if re.search(r"(?<![\w])"+re.escape(stem)+r"(?![\w])",l) and "<!-- file" not in l and "Modify:" not in l and "Create:" not in l]
    rows.append((b,safe,a,n,len(hits)))
for r in sorted(rows): 
    flag="  <-- NOT MENTIONED" if r[4]==0 else ""
    print(f"{r[0]} {r[1]:45s} from {r[2]} changed {r[3]:4d} mentions {r[4]}{flag}")
