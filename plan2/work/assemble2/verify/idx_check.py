import json, re, sys, collections
P2=sys.argv[1]
D=open(P2+'/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md').read().split('\n')
F=json.load(open(P2+'/final.json'))
tasks={t['id']:t for t in F['tasks']}
# index rows
s=D.index('## Index of the tasks')
rows={}
for ln in D[s:]:
    if ln.startswith('## ') and ln!='## Index of the tasks': break
    if re.match(r'^\| \[?T\d\d',ln):
        cells=[c.strip() for c in ln.strip().strip('|').split(' | ')]
        tid=re.match(r'\[?(T\d\d)',cells[0]).group(1)
        rows[tid]=cells
print(len(rows),'rows')
print(list(tasks['T07'].keys()))
# doc file blocks per task
MARK=re.compile(r'^<!-- (file|patch|copy): (\S+)(?: from (\S+))? -->\s*$')
cur=None; seen=set(); docfiles=collections.defaultdict(list); docmod=collections.defaultdict(list)
i=0
inside=False; fence=None
for n,ln in enumerate(D):
    if not inside:
        m=re.match(r'^## (?:Manual task|Task) (T\d\d)',ln)
        if m: cur=m.group(1)
        elif ln.startswith('## '): cur=None
        f=re.match(r'^(`{3,})',ln)
        if f:
            inside=True; fence=f.group(1)
            if n and cur:
                mm=MARK.match(D[n-1])
                if mm:
                    kind,path=mm.group(1),mm.group(2)
                    docfiles[cur].append((kind,path))
    else:
        s2=ln.strip()
        if s2 and set(s2)=={'`'} and len(s2)>=len(fence) and ln[0]=='`': inside=False
def rel(p): return p[len('analyst-iv-diagnose/'):] if p.startswith('analyst-iv-diagnose/') else '../'+p
bad=0
for tid,t in tasks.items():
    if tid not in rows: print('NO ROW',tid); bad+=1; continue
    c=rows[tid]
    # columns: Task, Title, Step, Layer, Depends on, Part, Creates, Changes, Tests, Risk
    title=c[1]; step=c[2]; layer=c[3]; dep=c[4]; part=c[5]; cr=c[6]; ch=c[7]; tests=c[8]; risk=c[9]
    exp_dep=', '.join(t['depends_on']) or 'none'
    if dep!=exp_dep: print(tid,'DEPENDS',dep,'vs',exp_dep); bad+=1
    if step!=str(t['step']): print(tid,'STEP',step,t['step']); bad+=1
    if risk!=t['risk']: print(tid,'RISK',risk,t['risk']); bad+=1
    if 'layer' in t and layer!=str(t['layer']): print(tid,'LAYER',layer,t['layer']); bad+=1
    if title!=t['title']: print(tid,'TITLE',repr(title),repr(t['title']))
    if 'cut' in t:
        pass
print('bad',bad)
print({k:tasks['T07'][k] for k in tasks['T07'] if k not in ('assertions','behaviours_guarded','contract_refs')})
json.dump({k:[list(x) for x in v] for k,v in docfiles.items()},open(sys.argv[2],'w'))
json.dump(rows,open(sys.argv[2]+'.rows','w'))

print("=== Creates / Changes / Tests / Part")
import collections
first_seen=set()
order=[t['id'] for t in F['tasks']]
for tid in order:
    t=tasks[tid]; c=rows[tid]
    cr=[x.strip('`') for x in c[6].split(', ')] if c[6]!='none' else []
    ch=[x.strip('`') for x in c[7].split(', ')] if c[7]!='none' else []
    fj_cr=[rel(p) for p in t['source_files']+t['test_files']]
    fj_ch=[rel(p) for p in t['modifies_existing']]
    if cr!=fj_cr:
        print(tid,'CREATES differs from final.json: set-equal' if set(cr)==set(fj_cr) else 'CREATES set differs', set(cr)^set(fj_cr))
    if ch!=fj_ch:
        print(tid,'CHANGES differs from final.json:', 'set-equal' if set(ch)==set(fj_ch) else 'set differs', set(ch)^set(fj_ch))
    # from document blocks
    dfiles=[(k,p) for k,p in json.load(open(sys.argv[2])).get(tid,[])]
    dpaths_file=[rel(p) for k,p in dfiles if k=='file']
    dpaths_patch=[rel(p) for k,p in dfiles if k=='patch']
    newp=[p for p in dict.fromkeys(dpaths_file) if p not in first_seen]
    laterp=[p for p in dict.fromkeys(dpaths_file) if p in first_seen]
    for p in dpaths_file: first_seen.add(p)
    # compare
    if set(newp)!=set(cr): print(tid,'index Creates vs doc first-quote paths: only index',sorted(set(cr)-set(newp)),'only doc',sorted(set(newp)-set(cr)))
    exp_ch=set(laterp)|set(dpaths_patch)
    if set(ch)!=exp_ch: print(tid,'index Changes vs doc later-quote+patch: only index',sorted(set(ch)-exp_ch),'only doc',sorted(exp_ch-set(ch)))
    # Part
    cut=t['cut']; 
    print(tid, 'cut=',cut,'part=',c[5], 'tests=',c[8]) if tid in ('T24','T25','T26','T38') else None
