import re,sys
t=open('work/patches/r4c-text/close-questions.md').read()
blocks=re.split(r'(?m)^### Q\. ',t)[1:]
print(len(blocks),'blocks')
import json
keys=[]
for i,b in enumerate(blocks,1):
    lines=b.split('\n')
    title=lines[0]
    d={}
    opts=[]
    inopts=False
    for l in lines[1:]:
        m=re.match(r'^(Key|Status|Summary|Why|Example|Options|Recommended|Basis|Built|Meanwhile|Affects|Source):\s?(.*)',l)
        if m:
            d[m.group(1)]=m.group(2); inopts=(m.group(1)=='Options'); continue
        if inopts and l.startswith('- '):
            opts.append(l[2:].split(' :: ')[0].strip())
    keys.append(d['Key'])
    rec=d.get('Recommended','')
    rl=rec.split(' :: ')[0].strip()
    built=d.get('Built')
    problems=[]
    if d.get('Status')!='withdrawn':
        if rl not in opts: problems.append('REC not in options: '+rl[:70])
        if built is not None and built!='recommended' and built not in opts: problems.append('BUILT not option: '+built[:70])
    miss=[k for k in ['Key','Status','Summary','Why','Example','Options','Recommended','Basis','Built','Meanwhile','Affects','Source'] if k not in d]
    if miss: problems.append('missing '+str(miss))
    if problems: print(i,d['Key'],problems)
    if len(opts)<2 and d.get('Status') not in ('withdrawn',): print(i,d['Key'],'fewer than two options',opts)
print(keys[-3:], len(keys), len(set(keys)))
