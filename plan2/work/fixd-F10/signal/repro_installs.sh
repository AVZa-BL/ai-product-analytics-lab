#!/bin/bash
# SIG-03: a total-only retention table that omits a not-yet-due cohort row reads it as 0 installs.
set -e
cd "$(dirname "$0")"
PY=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python
export PYTHONPATH=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/src
mkdir -p edge
sed 's/as_of: 2026-12-01/as_of: 2026-11-30/' data/header.md > edge/header_asof1130.md
$PY - <<'PYEOF'
import csv
rows = list(csv.reader(open('data/retention.csv')))
hdr = rows[0]
tot = [r[:6] for r in rows[1:] if r[6] == 'all']
w = lambda p, rs: csv.writer(open(p, 'w', newline=''), lineterminator='\n').writerows([hdr[:6]] + rs)
w('edge/ret_all_full.csv', tot)
w('edge/ret_all_no1129.csv', [r for r in tot if r[0] != '2026-11-29'])
PYEOF
for t in ret_all_full ret_all_no1129; do
  rm -rf edge/out_$t
  $PY -m analyst_iv_diagnose diagnose --header edge/header_asof1130.md --breakdown data/breakdown.csv \
    --retention edge/$t.csv --changelog data/changelog.csv --no-model --out edge/out_$t >/dev/null
  echo "== $t"
  grep -E '^\| (missing or duplicate rows|parts sum to total)' edge/out_$t/diagnosis.md | cut -c1-80
  sed -n '/^## Installs/,/^In series/p' edge/out_$t/diagnosis.md | grep -E '^\| all \|'
done
