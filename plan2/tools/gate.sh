#!/usr/bin/env bash
# The gate of RULES (f). usage: gate.sh PROJECT_DIR [SECTIONS_DIR]
#   PROJECT_DIR  the analyst-iv-diagnose folder of a scratch tree (its sibling analyst-iv/ is main's slice 1)
#   SECTIONS_DIR (optional) the folder with the plan sections, to check that no copy marker is left
# env PY      python with pytest, ruff, pyyaml, defusedxml (default: the baseline venv)
#     HEAVY   slice 1's plan tree, the read-only origin of the derived files
# Prints one line per check and "gate: PASS" or "gate: FAIL" (exit 0 / 1). Runs every check even after a failure.
set -u
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
proj="$(cd "$1" && pwd)"
sections="${2:-}"
PY="${PY:-$here/baseline2/venv/bin/python}"
HEAVY="${HEAVY:-$here/base/analyst-iv/src/analyst_iv}"
SLICE1="$proj/../analyst-iv/src/analyst_iv"
[ -d "$SLICE1" ] || SLICE1="$here/base2/analyst-iv/src/analyst_iv"
fail=0
cd "$proj"
export PYTHONPATH="$proj/src${PYTHONPATH:+:$PYTHONPATH}" PYTHONDONTWRITEBYTECODE=1

out="$("$PY" -m pytest -q -p no:cacheprovider 2>&1)"; code=$?
echo "pytest: $(echo "$out" | tail -1)"; [ $code -eq 0 ] || { fail=1; echo "$out" | tail -30; }

out="$("$PY" -m ruff check --no-cache src tests 2>&1)"; code=$?
echo "ruff: $(echo "$out" | tail -1)"; [ $code -eq 0 ] || { fail=1; echo "$out" | tail -30; }

out="$("$PY" "$here/tools/check_imports.py" . "$SLICE1" 2>&1)"; code=$?
echo "check_imports: $(echo "$out" | tail -1)"; [ $code -eq 0 ] || { fail=1; echo "$out" | grep -i problem | head -20; }

while read -r mine theirs; do
  [ -f "src/analyst_iv_diagnose/$mine" ] || continue
  out="$("$PY" "$here/tools/check_headers.py" "$HEAVY/$theirs" "src/analyst_iv_diagnose/$mine" 2>&1)"; code=$?
  echo "check_headers $mine: $(echo "$out" | tail -1)"; [ $code -eq 0 ] || { fail=1; echo "$out" | head -10; }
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

if [ -n "$sections" ]; then
  n="$(cat "$sections"/T*.md 2>/dev/null | grep -c '^<!-- copy:' || true)"
  echo "copy markers in sections: $n"; [ "$n" = "0" ] || fail=1
fi
[ $fail -eq 0 ] && { echo "gate: PASS"; exit 0; } || { echo "gate: FAIL"; exit 1; }
