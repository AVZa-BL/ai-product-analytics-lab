import re, subprocess, json
from parse_contract import lines, split_row
start = next(i for i,l in enumerate(lines) if l.startswith('### 9.5'))
end = next(i for i,l in enumerate(lines) if l.startswith('### 9.6'))
codes=[]
for l in lines[start:end]:
    if l.startswith('|'):
        c=split_row(l)
        if c[0].startswith('`'): codes.append((c[0].strip('`'), c[1], c[2]))
print(len(codes))
COPY='../copy'
for code, when, clears in codes:
    src = subprocess.run(['grep','-rlw',code,COPY+'/src','--include=*.py'],capture_output=True,text=True).stdout.split()
    tst = subprocess.run(['grep','-rlw',code,COPY+'/tests','--include=*.py'],capture_output=True,text=True).stdout.split()
    print(f"{code:28s} src:{len(src)} {[s.split('/')[-1] for s in src][:4]}  tests:{len(tst)} {[t.split('/')[-1] for t in tst][:6]}")
json.dump([c[0] for c in codes], open('blocker_codes.json','w'))
