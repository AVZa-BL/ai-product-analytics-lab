import pickle, collections, re
blocks=pickle.load(open("blocks.pkl","rb"))
lines=open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md").read().split("\n")
seen=set(); per=collections.defaultdict(lambda: {"created":[], "changed":[]})
for b in blocks:
    if b["kind"]!="file": 
        if b["kind"]=="patch": per[b["task"]]["changed"].append(b["path"])
        continue
    t=b["task"]; p=b["path"]
    if p in seen: per[t]["changed"].append(p)
    else: per[t]["created"].append(p); seen.add(p)
for l in lines[368:408]:
    if not l.startswith("| [T"): continue
    cells=[c.strip() for c in l.strip().strip("|").split("|")]
    t=re.search(r"T\d\d",cells[0]).group(0)
    creates=re.findall(r"`([^`]+)`",cells[6]); changes=re.findall(r"`([^`]+)`",cells[7])
    def norm(x):
        x=x.replace("deletes ","")
        return x if x.startswith("..") else "analyst-iv-diagnose/"+x
    cr=set(norm(x) for x in creates); chg=set(norm(x) for x in changes)
    ac=set(per[t]["created"]); ach=set(per[t]["changed"])
    # '..' paths
    cr={x.replace("analyst-iv-diagnose/../","") for x in cr}; chg={x.replace("analyst-iv-diagnose/../","") for x in chg}
    if cr!=ac or chg!=ach:
        print(t,"creates only-index",sorted(cr-ac),"only-actual",sorted(ac-cr),"| changes only-index",sorted(chg-ach),"only-actual",sorted(ach-chg))
