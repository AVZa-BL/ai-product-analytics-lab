import re,sys,unicodedata,collections
text=open(sys.argv[1],encoding='utf-8').read()
lines=text.split('\n')
heads=[]; inside=False; fence=None
for n,ln in enumerate(lines,1):
    if inside:
        s=ln.strip()
        if s and set(s)=={'`'} and len(s)>=len(fence) and ln[0]=='`': inside=False
        continue
    f=re.match(r'^(`{3,})',ln)
    if f: inside=True; fence=f.group(1); continue
    m=re.match(r'^(#{1,6}) +(.*?)\s*#*\s*$',ln)
    if m: heads.append((n,m.group(2)))
def gh_slug(t):
    # github: strip markdown links/emphasis/code marks, lowercase, remove all but word chars, spaces, hyphens, replace spaces with -
    t=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',t)
    t=t.replace('`','').replace('*','')
    t=t.lower()
    t=re.sub(r'[^\w\- ]','',t,flags=re.UNICODE)
    return t.replace(' ','-')
seen=collections.Counter(); anchors={}
for n,t in heads:
    s=gh_slug(t); k=seen[s]; seen[s]+=1
    a=s if k==0 else f'{s}-{k}'
    anchors[a]=(n,t)
# links outside fences and outside code spans
bad=[]; total=0; nonfrag=[]
inside=False
for n,ln in enumerate(lines,1):
    if inside:
        s=ln.strip()
        if s and set(s)=={'`'} and len(s)>=len(fence) and ln[0]=='`': inside=False
        continue
    f=re.match(r'^(`{3,})',ln)
    if f: inside=True; fence=f.group(1); continue
    ln2=re.sub(r'(`+)(?:(?!\1).)+?\1','',ln)
    for m in re.finditer(r'\]\(#([^)\s]+)\)',ln2):
        total+=1
        if m.group(1) not in anchors: bad.append((n,m.group(1)))
print('fragment links',total,'broken (my slugs)',len(bad)); print(bad[:10])
print('headings',len(heads),'unique anchors',len(anchors))
