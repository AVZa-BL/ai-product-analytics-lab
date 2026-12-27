import sys, re, importlib.util, collections
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("words", "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/oracle-reuse/data/words.py")
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
C = W.CLASSES
# within class duplicates (exact and case-insensitive)
for k, forms in C.items():
    c = collections.Counter(f.lower() for f in forms)
    d = [f for f, n in c.items() if n > 1]
    if d: print("DUP within", k, d)
print("-- within-class duplicates checked")
# lemma-level duplicate within closed world / causal (flat) handled above
# across classes: exact string
where = collections.defaultdict(list)
for k, forms in C.items():
    for f in forms: where[f.lower()].append(k)
for f, ks in sorted(where.items()):
    if len(ks) > 1: print("SAME STRING in classes:", repr(f), ks)
# containment: form A (multiword or word) contained as whole words in form B of another/same class
pairs = []
items = [(k, f) for k, forms in C.items() for f in forms]
for k1, f1 in items:
    for k2, f2 in items:
        if (k1, f1) == (k2, f2) or f1.lower() == f2.lower(): continue
        if re.search(r"(?<!\w)" + re.escape(f1.lower()) + r"(?!\w)", f2.lower()):
            pairs.append((k2, f2, k1, f1))
print("-- containment (B contains A as whole words): count", len(pairs))
for k2, f2, k1, f1 in pairs:
    if k1.startswith("direction") or k2.startswith("direction"): continue
    print(f"  {k2}:{f2!r} contains {k1}:{f1!r}")
print("distinct strings (case-insensitive) in all classes:", len(where))
