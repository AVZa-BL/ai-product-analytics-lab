import sys,re
t=open(sys.argv[1]).read().split('\n')
out=[];fence=False;fn=None
for i,l in enumerate(t,1):
    if l.startswith('```'):
        if not fence: fence=True; out.append(f'{i}: [code {l[3:]}]')
        else: fence=False
        continue
    if not fence: out.append(f'{i}: {l}')
print('\n'.join(out))
