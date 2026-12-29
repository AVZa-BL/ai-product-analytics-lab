import re, json, glob, collections
from parse_contract import lines, split_row
# --- parse 8.4 words column
start = next(i for i,l in enumerate(lines) if l.startswith('### 8.4'))
end = next(i for i,l in enumerate(lines) if l.startswith('### 8.5'))
classes = {}
for l in lines[start:end]:
    if not l.startswith('|'): continue
    c = split_row(l)
    if len(c) != 5 or c[0] in ('Class',) or set(''.join(c)) <= set('- :'): continue
    classes[c[0]] = c[1]
def forms_of(cell):
    out=[]
    for grp in cell.split(';'):
        grp = grp.strip()
        if not grp: continue
        # lemma tables: "label: f1, f2" -> after last ':' (only when the group has ':')
        if ':' in grp:
            grp = grp.rsplit(':',1)[1]
        for f in grp.split(','):
            f=f.strip().strip('`')
            if f: out.append(f)
    return out
allforms = {}
for name, cell in classes.items():
    cell = re.sub(r'\*\*(.*?)\*\*', r'\1', cell)
    if name.startswith('Causal') or name.startswith('Closed world'):
        fs = forms_of(cell)
    elif name.startswith('Retention and lifecycle'):
        # "refused: a, b; in kind `hypothesis` only: x, y; allowed with ...: p, q, r"
        fs=[]
        for grp in cell.split(';'):
            lab, _, rest = grp.partition(':')
            fs.append((lab.strip(), [x.strip() for x in rest.split(',')]))
    elif name.startswith('Verdict'):
        fs=[]
        # "verdict, ..., demonstrated; refutation: contradict, ...; fit words: fit, ..."
        for grp in cell.split(';'):
            rest = grp.split(':',1)[1] if ':' in grp else grp
            fs += [x.strip() for x in rest.split(',') if x.strip()]
    elif name.startswith('Noise'):
        fs = [x.strip() for x in re.split(r'[;,]', cell) if x.strip()]
    elif name.startswith('Direction'):
        fs=[]
        for grp in cell.split(';'):
            rest = grp.split(':',1)[1]
            fs += [x.strip() for x in rest.split(',') if x.strip()]
    elif name.startswith('Share'):
        fs = [x.strip() for x in re.split(r'[;,]', cell) if x.strip()]
    else:
        fs = [x.strip() for x in re.split(r'[;,]', cell) if x.strip()]
    allforms[name] = fs
for k,v in allforms.items():
    n = len(v) if v and not isinstance(v[0], tuple) else sum(len(b) for _,b in v)
    print(f"{n:4d}  {k}")
json.dump({k:v for k,v in allforms.items()}, open('contract_forms.json','w'), indent=1)
