import sys, json
from tests.rules_harness import load_rows, run, fixture
rows = load_rows()
names = [n for n in rows if n.startswith(sys.argv[1])]
for n in names:
    r = rows[n]
    print("==", n, "|", r["text"][:90])
    for p in run(r):
        print("  ", p.code, p.message[:300])
