import sys
def load(p):
    d={}
    for line in open(p):
        n,f=line.split(None,1); d[f.strip()]=int(n)
    return d
a=load(sys.argv[1]); b=load(sys.argv[2])
tot=0
for f in sorted(set(a)|set(b)):
    x=a.get(f,0); y=b.get(f,0)
    if x!=y:
        print(f"{f:55s} {x:5d} -> {y:5d} ({y-x:+d})"); tot+=y-x
print('total diff',tot,'old',sum(a.values()),'new',sum(b.values()))
