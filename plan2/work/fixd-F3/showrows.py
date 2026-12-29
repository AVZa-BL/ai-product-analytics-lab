import sys
sys.path.insert(0, 'src'); sys.path.insert(1, '.')
from tests import rules_harness as h
rows = h.load_rows()
lo, hi = int(sys.argv[1]), int(sys.argv[2])
for name, row in rows.items():
    if not name.startswith("reasons:"):
        continue
    n = int(name.split(":")[1])
    if lo <= n <= hi:
        probs = h.run(row)
        verdict = h.refusal(row, probs)
        print(n, row["id"], "ok" if row["ok"] else "FAIL", row["fixture"], "->", "MET" if verdict is None else "NOT MET")
        for p in probs:
            print("     ", p.code, p.message[:150])
