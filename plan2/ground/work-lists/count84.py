import json, re, sys
rows = json.load(open(sys.argv[1]))
def items(group):
    group = group.strip()
    return [x.strip() for x in group.split(",") if x.strip()]
tot = 0
for r in rows:
    cls, words = r["cells"][0], r["cells"][1]
    words = words.replace("**", "")
    if cls.startswith("Range phrases"):
        print(r["line"], cls, "-> prose row, skip raw count"); continue
    groups = [g.strip() for g in words.split(";")]
    print(r["line"], cls)
    n = 0
    for g in groups:
        m = re.match(r"^([A-Za-z ]+): (.*)$", g)
        label = None
        body = g
        if m and not g.startswith("a lemma table"):
            label, body = m.group(1), m.group(2)
        its = items(body)
        n += len(its)
        print("   ", repr(label), len(its), its if len(its) < 12 else its[:5] + ["..."])
    print("   total raw items", n)
    tot += n
print("TOTAL", tot)
