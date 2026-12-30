"""usage: prose_same.py Tnn : expand sections/Tnn.tpl.md and compare, outside fenced blocks, with sections/Tnn.md"""
import re, subprocess, sys, os, difflib
P='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
tid=sys.argv[1]
out=subprocess.run([sys.executable,P+'tools/embed.py',P+f'sections/{tid}.tpl.md'],capture_output=True,text=True,env=os.environ)
if out.returncode: sys.exit('embed failed: '+out.stderr[:500])
def prose(text):
    res=[];fence=None
    for line in text.split('\n'):
        m=re.match(r'^(`{3,})',line)
        if fence is None and m: fence=m.group(1); continue
        if fence is not None:
            if line.startswith(fence) and line.strip()==fence: fence=None
            continue
        res.append(line)
    return res
a=prose(out.stdout); b=prose(open(P+f'sections/{tid}.md',encoding='utf8').read())
d=list(difflib.unified_diff(a,b,'expanded template','section',lineterm='',n=0))
print(tid,'prose differences:',len([x for x in d if x.startswith(('+','-')) and not x.startswith(('+++','---'))]))
for x in d[:30]: print(x[:300])
