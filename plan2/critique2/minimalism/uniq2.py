import pickle, collections, re
ctx, files, arc_ctx = pickle.load(open('arcs.pkl','rb'))
def fileof(c):
    name = ctx[c]
    m = re.match(r'(tests\.[A-Za-z0-9_]+)\.', name)
    return m.group(1) if m else name or '(none)'
# per function unique arcs
uniq_fn = collections.Counter(); uniq_file = collections.Counter()
total_fn = collections.Counter()
for arc, cs in arc_ctx.items():
    fl = {fileof(c) for c in cs}
    for c in cs: total_fn[c]+=1
    if len(cs)==1:
        uniq_fn[next(iter(cs))]+=1
    if len(fl)==1:
        uniq_file[next(iter(fl))]+=1
byfile = collections.defaultdict(list)
for c in ctx: byfile[fileof(c)].append(c)
print("FILE level: unique arcs (covered by no other test file)")
for f in sorted(byfile):
    print(f"{uniq_file[f]:5d}  {f}   ({len(byfile[f])} fns)")
print()
print("FUNCTION level: functions with 0 unique arcs")
zero = [c for c in ctx if uniq_fn[c]==0]
for c in sorted(zero, key=lambda c: ctx[c]): print(f"  {ctx[c]}  (covers {total_fn[c]} arcs)")
print(len(zero), 'of', len(ctx))
