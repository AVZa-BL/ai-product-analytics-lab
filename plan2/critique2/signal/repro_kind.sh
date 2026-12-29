#!/bin/bash
# SIG-02: retention.kind changes nothing but the header's own name and hash. Run from this folder.
set -e
cd "$(dirname "$0")"
PY=../../sandbox2/analyst-iv-diagnose/.venv/bin/python
export PYTHONPATH=../../sandbox2/analyst-iv-diagnose/src
mkdir -p edge
for k in "on" "on_or_after" "bracket 1-7"; do
  n=$(echo "$k" | tr ' ' '_')
  sed "s/^retention.kind: on$/retention.kind: $k/" data/header.md > edge/header_k_$n.md
  rm -rf edge/out_k_$n
  $PY -m analyst_iv_diagnose diagnose --header edge/header_k_$n.md --breakdown data/breakdown.csv \
    --retention data/retention.csv --changelog data/changelog.csv --no-model --out edge/out_k_$n >/dev/null
done
# only the two lines that name the header file differ (file name and its sha256)
diff edge/out_k_on/diagnosis.md edge/out_k_on_or_after/diagnosis.md | grep -c '^[<>]'
diff edge/out_k_on/diagnosis.md edge/out_k_bracket_1-7/diagnosis.md | grep -c '^[<>]'
# the cell states, whatever the kind: D1 of the cohorts to 2026-11-29 read observable at as_of 2026-12-01
grep -E '^\| all \| observable' edge/out_k_on_or_after/diagnosis.md | cut -c1-120
