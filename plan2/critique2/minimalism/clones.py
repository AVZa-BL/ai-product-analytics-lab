import sys, pathlib, collections, re
root = pathlib.Path(sys.argv[1]); W=int(sys.argv[2]); sub=sys.argv[3]
files = sorted((root/sub).rglob('*.py'))
def norm(l): return re.sub(r'\s+',' ',l.strip())
seen = collections.defaultdict(list)
text = {}
for f in files:
    ls = [norm(l) for l in f.read_text().splitlines()]
    text[f]=ls
    for i in range(len(ls)-W+1):
        win = ls[i:i+W]
        if sum(1 for x in win if len(x)>12 and not x.startswith('#') and x not in ('"""',')',']','}','),')) < W-1: continue
        seen[tuple(win)].append((f.name,i+1))
# merge overlapping windows into regions
pairs = collections.defaultdict(list)
for k,v in seen.items():
    if len(v)>1:
        pairs[tuple(sorted(set(f for f,_ in v)))].append(v)
for k, groups in sorted(pairs.items(), key=lambda x:-len(x[1])):
    # count distinct start lines in the first file
    print(k, len(groups), 'windows; e.g.', groups[0])
