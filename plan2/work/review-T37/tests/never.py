import json,glob,subprocess,sys
H='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests/'
def node(s): return s.replace('FAILED ','').split(' - ')[0].strip()
def norm(n):
    n=n.strip()
    if not n.startswith('tests/'): n='tests/'+n
    return n
res={}
for f in sorted(glob.glob(H+'matrix/s*.json')):
    for r in json.load(open(f)): res[r['id']]=r
prefix=sys.argv[1]; files=sys.argv[2:]
ids=[i for i in res if i.startswith(prefix)]
failed={}
for i in ids:
    for x in res[i]['failed']:
        n=norm(node(x)); failed.setdefault(n,[]).append(i)
out=subprocess.run(['bash',H+'run.sh',H+'copy','--collect-only','-q',*files],capture_output=True,text=True).stdout.splitlines()
nodes=[l.strip() for l in out if '::' in l]
print(len(ids),'mutations;',len(nodes),'nodes;',len(failed),'ever fail')
for n in nodes:
    k=failed.get(n,[])
    solos=[i for i in k if len(res[i]['failed'])==1]
    if not k: print('NEVER   ',n.split('::',1)[1][:140])
