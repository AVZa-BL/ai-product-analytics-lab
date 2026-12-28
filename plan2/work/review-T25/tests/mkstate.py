"""mkstate.py T STAGE: build a project state in states/T<T>-<STAGE>/analyst-iv-diagnose from the
quotes of the sections T00..T<T> (latest quote wins). STAGE = pre  : state before Step 2 of T (all
earlier tasks complete + the Step-1 files of T);  STAGE = post : after Step 3 (all quotes <= T)."""
import re, sys, os, shutil
base='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
here=os.path.dirname(os.path.abspath(__file__))
T=int(sys.argv[1]); stage=sys.argv[2]
sandbox=base+'sandbox2/analyst-iv-diagnose/'
dst=f'{here}/states/T{T}-{stage}/analyst-iv-diagnose/'
if os.path.exists(f'{here}/states/T{T}-{stage}'): shutil.rmtree(f'{here}/states/T{T}-{stage}')
# start: every sandbox file that is NOT quoted by any section (base/copies) stays; quoted files are rebuilt
allq={}
for t in range(0,26):
    txt=open(f'{base}sections/T{t:02d}.md').read()
    s2=txt.find('### Step 2'); s3=txt.find('### Step 3')
    for m in re.finditer(r'<!-- file: ([^\n]+?) -->\n(`{3,4})(\w*)\n(.*?)^\2$',txt,re.S|re.M):
        f=m.group(1).replace('analyst-iv-diagnose/','')
        region='step1' if m.start()<s2 else 'impl'
        allq.setdefault(f,[]).append((t,region,m.group(4).rstrip('\n')))
for root,dirs,files in os.walk(sandbox):
    dirs[:]=[d for d in dirs if d not in('__pycache__','.venv') and not d.endswith('.egg-info')]
    for fn in files:
        if fn.endswith('.pyc'): continue
        p=os.path.join(root,fn); rel=os.path.relpath(p,sandbox)
        if rel in allq: continue
        os.makedirs(os.path.dirname(dst+rel),exist_ok=True); shutil.copy(p,dst+rel)
for f,qs in allq.items():
    chosen=None
    for t,region,code in qs:
        if t<T or (t==T and (stage=='post' or region=='step1')): chosen=code
    if chosen is None: continue
    os.makedirs(os.path.dirname(dst+f),exist_ok=True)
    open(dst+f,'w').write(chosen+'\n')
print('built',dst)
