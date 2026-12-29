"""Parse 3.4's family table (my own parse) and check each (family, stat) against ledgers of the fixtures."""
import re, json, sys, collections
sys.path.insert(0, '../copy')
from parse_contract import lines, split_row
start = next(i for i,l in enumerate(lines) if l.startswith('### 3.4'))
end = next(i for i,l in enumerate(lines) if l.startswith('### 3.5'))
fam = {}
for l in lines[start:end]:
    if l.startswith('|'):
        c = split_row(l)
        if len(c)==3 and c[0].startswith('`') :
            name = c[0].strip('`')
            fam[name] = (c[1], c[2])
print(len(fam), list(fam))
# stats: backticked tokens in the third cell
statset = {}
for name,(keys,stats) in fam.items():
    toks = re.findall(r'`([a-z_0-9]+)`', stats)
    statset[name]=toks
json.dump({k:v for k,v in statset.items()}, open('families_contract.json','w'), indent=1)
for k,v in statset.items(): print(k, len(v), v)
