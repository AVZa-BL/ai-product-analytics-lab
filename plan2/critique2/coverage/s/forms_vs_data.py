import json, glob, collections
cf = json.load(open('contract_forms.json'))
data = collections.defaultdict(set)
for f in sorted(glob.glob('../copy/tests/data/forms/*.json')):
    d=json.load(open(f))
    for r in d['forms']:
        data[r['class']].add(r['form'].lower())
alld = set().union(*data.values())
print({k:len(v) for k,v in data.items()})
tot=0; missing_all=[]
for cname, fs in cf.items():
    flat = fs if not (fs and isinstance(fs[0], list)) else [x for _,b in fs for x in b]
    flat = [x.lower() for x in flat]
    miss=[x for x in flat if x not in alld]
    tot+=len(flat)
    print(f"{cname:45s} contract {len(flat):3d}  missing-from-forms-data {len(miss)}: {miss}")
print("total contract forms", tot, "data forms (non-variant)", sum(len(v) for k,v in data.items() if k!='marker_variant'))
# data forms not in contract
cflat=set(x.lower() for fs in cf.values() for x in (fs if not (fs and isinstance(fs[0], list)) else [y for _,b in fs for y in b]))
extra = {k:sorted(v-cflat) for k,v in data.items() if v-cflat}
print("data forms not in the contract's lists:", json.dumps(extra, indent=0)[:3000])
