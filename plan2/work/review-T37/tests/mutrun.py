import json, subprocess, sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
import loadmuts
P='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
PY=P+'sandbox2/analyst-iv-diagnose/.venv/bin/python'
copy, out, *ids = sys.argv[1:]
allm={}
for f in (loadmuts.t33,loadmuts.t34,loadmuts.t35,loadmuts.t36):
    for m in f(): allm[m['id']]=m
extra_tests=json.loads(os.environ.get('EXTRA_TESTS','{}'))
res=[]
for i in ids:
    m=allm[i]
    f=m['file']
    path=copy+'/'+(f if f.startswith(('src/','tests/')) else 'src/analyst_iv_diagnose/'+f)
    orig=open(path).read()
    edits=m.get('edits') or [(m['old'],m['new'])]
    text=orig
    for old,new in edits:
        assert text.count(old)==1,(i,old[:60],text.count(old))
        text=text.replace(old,new)
    open(path,'w').write(text)
    tests=extra_tests.get(i, m['tests'])
    t0=time.time()
    try:
        r=subprocess.run([PY,'-m','pytest','-q','--tb=no','-rf','--no-header','-p','no:cacheprovider',*tests],cwd=copy,env={**os.environ,'PYTHONPATH':copy+'/src'},capture_output=True,text=True,timeout=1500)
    finally:
        open(path,'w').write(orig)
    failed=[l for l in r.stdout.splitlines() if l.startswith('FAILED') or l.startswith('ERROR')]
    last=r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]
    res.append(dict(id=i,change=m['change'],tests=tests,nfailed=len(failed),failed=[x[:400] for x in failed],tail=last,secs=round(time.time()-t0)))
    print(i,'FAILS' if failed else 'SURVIVES',len(failed),last,flush=True)
    json.dump(res,open(out,'w'),indent=1)
