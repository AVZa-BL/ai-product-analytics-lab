import subprocess, re, sys, collections, json
P='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
proj=P+'sandbox2/analyst-iv-diagnose'
files=sys.argv[1:]
out={}
for f in files:
    r=subprocess.run([proj+'/.venv/bin/python','-m','pytest',f'tests/{f}.py','--collect-only','-q','-p','no:cacheprovider'],cwd=proj,capture_output=True,text=True)
    c=collections.OrderedDict()
    for l in r.stdout.splitlines():
        m=re.match(r'tests/'+f+r'\.py::(\w+)',l)
        if m: c[m.group(1)]=c.get(m.group(1),0)+1
    out[f]=c
json.dump(out,open(P+'work/review-T37/tests/counts.json','w'),indent=1)
for f,c in out.items():
    print(f,len(c),'tests',sum(c.values()),'rows')
