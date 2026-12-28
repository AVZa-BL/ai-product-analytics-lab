import json, sys
from tests import rules_harness as h
ex = json.load(open('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/oracle-reuse/data/examples.json'))
want = [int(a) for a in sys.argv[1:]] or list(range(115, 169))
for i in want:
    r = ex[i-1]
    row = {k: r[k] for k in h.ROW_KEYS}
    try:
        probs = h.run(row)
        res = h.refusal(row, probs)
        print(i, r['id'], 'ok' if r['ok'] else 'FAIL', r['fixture'], '->', 'MET' if res is None else res[:300])
    except Exception as e:
        print(i, r['id'], 'ok' if r['ok'] else 'FAIL', r['fixture'], '-> ERR', type(e).__name__, str(e)[:200])
