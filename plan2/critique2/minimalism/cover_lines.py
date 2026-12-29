"""Which tests cover given lines of a src file (from arcs.pkl, dynamic contexts per test function)."""
import pickle, sys
ctx, files, arcs = pickle.load(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism/arcs.pkl", "rb"))
name, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fid = [i for i, p in files.items() if p.endswith("/" + name)][0]
tests = set()
for (f, a, b), cs in arcs.items():
    if f == fid and ((lo <= a <= hi and a > 0) or (lo <= b <= hi and b > 0)):
        tests |= {ctx[c] for c in cs if ctx[c]}
mods = sorted({t.split(".")[1] for t in tests})
print(name, lo, hi, "covered by", len(tests), "test functions in", mods)
