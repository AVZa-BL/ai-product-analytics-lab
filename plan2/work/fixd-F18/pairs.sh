#!/usr/bin/env bash
# run check_headers.py over the 19 pairs of gate.sh; usage: pairs.sh [PROJECT_DIR]
P=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2
proj="${1:-$P/sandbox2/analyst-iv-diagnose}"
HEAVY="$P/base/analyst-iv/src/analyst_iv"
PY="${PY:-$P/baseline2/venv/bin/python}"
n=0; bad=0
while read -r mine theirs; do
  out="$("$PY" -I "$P/tools/check_headers.py" "$HEAVY/$theirs" "$proj/src/analyst_iv_diagnose/$mine" 2>&1)"; code=$?
  n=$((n+1)); [ $code -eq 0 ] || bad=$((bad+1))
  echo "$out" | sed "s#$proj/src/analyst_iv_diagnose/##"
done <<'PAIRS'
cli.py cli.py
draft.py draft.py
inputs.py inputs.py
quotes.py mapping.py
readers/table.py readers/csv.py
report.py report.py
tables.py report.py
errors.py errors.py
vocab.py vocab.py
fence.py fence.py
ledger.py ledger.py
problems.py problems.py
readers/text.py readers/text.py
repair.py repair.py
verify_evidence.py verify_evidence.py
figures.py figures.py
verify_figures.py verify_figures.py
verify_claims.py verify_claims.py
verify.py verify.py
PAIRS
echo "pairs: $n, with problems: $bad"
