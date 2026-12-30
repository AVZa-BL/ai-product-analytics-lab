import json, sys
from tests import rules_harness as h
base = json.loads(open(sys.argv[1]).read())
tests = json.loads(open(sys.argv[2]).read())
for t in tests:
    row = dict(base); row.update(t)
    try:
        probs = h.run(row)
        print(repr(row['text'][:110]), '->', 'PASS' if not probs else 'REFUSED: ' + '; '.join(f"{p.code} {p.message[:90]}" for p in probs))
    except Exception as e:
        print(repr(row['text'][:80]), '-> ERROR', type(e).__name__, str(e)[:200])
