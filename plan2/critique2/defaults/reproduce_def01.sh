#!/bin/bash
# DEF-01: a 0/0 day in the current window withholds the headline range with no blocker. Read-only on the sandbox.
D=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/defaults
V=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose
OUT=$(mktemp -d)
for c in ratio ratio2; do
  PYTHONDONTWRITEBYTECODE=1 $V/.venv/bin/python -m analyst_iv_diagnose diagnose --header $D/$c/header.md --breakdown $D/$c/breakdown.csv --no-model --out $OUT/$c >/dev/null 2>$OUT/$c.err; echo "$c exit=$?"
  $V/.venv/bin/python - "$OUT/$c/diagnosis.json" <<'PY'
import json,sys
j=json.load(open(sys.argv[1])); g=j['gates']
print(' status', j.get('status'), '| range', g['range'])
print(' blocker codes', sorted({b['code'] for b in g['blockers']}))
print(' looks m,k', [(e['label'],e['text']) for e in j['ledger'] if e['location'].startswith('looks|') and e['label'].split(',')[-1].strip() in ('m (number)','k (number)')])
PY
done
