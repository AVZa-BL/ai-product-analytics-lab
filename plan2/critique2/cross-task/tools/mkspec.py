import sys, json, os
sys.argv=[sys.argv[0]]
exec(open("tools/drift.py").read().split("res={}")[0])
def applicable(t,files):
    out=[]
    for f in files:
        fp=f"{P}/work/{t}/{f}"
        if not os.path.exists(fp): continue
        ml=load(fp) or []
        for m in ml:
            n=norm(m)
            if not n: continue
            desc,edits=n
            ok=True; fixed=[]
            for path,old,new in edits:
                rp=find(path)
                if rp is None or open(f"{FINAL}/{rp}").read().count(old)!=1: ok=False;break
                fixed.append((rp,old,new))
            if ok: out.append((desc,fixed))
    return out
specs={}
tests={"T31":["tests/test_players.py","tests/test_lifecycle.py"],
 "T24":["tests/test_report_sections.py","tests/test_report.py","tests/test_tables.py"],
 "T27":["tests/test_log_pipeline.py","tests/test_rules.py","tests/test_rank.py","tests/test_report_sections.py","tests/test_verify_claims.py"]}
files={"T31":["mutate.py"],"T24":["mutations_list.py"],"T27":["mutations_list.py"]}
for t in tests:
    a=applicable(t,files[t])
    k=10; step=len(a)/k
    idx=sorted({int(i*step+step/2) for i in range(k)})
    pick=[a[i] for i in idx]
    specs[t]={"tests":tests[t],"mutations":[{"desc":d,"edits":e} for d,e in pick],"applicable":len(a)}
    print(t,len(a),len(pick))
    for d,e in pick: print("   ",d[:150])
json.dump(specs,open("spec.json","w"),indent=1)
