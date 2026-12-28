import re,os,glob
base='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
proj=base+'sandbox2/'
last={}
for t in range(0,26):
    txt=open(f'{base}sections/T{t:02d}.md').read()
    for m in re.finditer(r'<!-- file: ([^\n]+?) -->\n(`{3,4})(\w*)\n(.*?)\n\2',txt,re.S):
        last[m.group(1)]=(t,m.group(4))
root=proj+'analyst-iv-diagnose/'
files=[]
for d in ('src','tests'):
    for p in glob.glob(root+d+'/**/*',recursive=True):
        if os.path.isfile(p) and '__pycache__' not in p and not p.endswith('.pyc'):
            files.append(p[len(proj):])
for f in sorted(files):
    if f not in last:
        print('NOT QUOTED in T00-T25:',f)
    else:
        cur=open(proj+f).read().rstrip('\n')
        if cur!=last[f][1].rstrip('\n'):
            print('DIFFERS from last quote (T%d):'%last[f][0],f)
for f in last:
    if not os.path.exists(proj+f): print('quoted but missing in sandbox',f,last[f][0])
