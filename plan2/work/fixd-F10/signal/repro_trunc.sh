#!/bin/bash
# Reproduces SIG-01: a breakdown that ends inside the current window, or starts inside the base
# window, passes every data check and gives a wrong movement. Run from this folder.
# Needs data/ (made by case/make_files.py, seed 44) and the sandbox venv; edits nothing.
set -e
cd "$(dirname "$0")"
PY=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python
export PYTHONPATH=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/src
mkdir -p edge
cut() { # name lo hi : the rows of data/breakdown.csv whose period is in [lo, hi]
  $PY - "$1" "$2" "$3" <<'EOF'
import csv, sys
name, lo, hi = sys.argv[1:4]
rows = list(csv.reader(open('data/breakdown.csv')))
out = [rows[0]] + [r for r in rows[1:] if lo <= r[0] <= hi]
csv.writer(open(f'edge/{name}.csv', 'w', newline=''), lineterminator='\n').writerows(out)
EOF
}
cut trunc_end 2026-08-24 2026-11-27       # the export stops two days before the current window ends
cut start_mid_base 2026-11-19 2026-11-29  # the export starts inside the base window
for n in data/breakdown trunc_end start_mid_base; do
  f=edge/$n.csv; [ "$n" = data/breakdown ] && f=data/breakdown.csv
  rm -rf edge/rep_$(basename $n)
  $PY -m analyst_iv_diagnose diagnose --header data/header.md --breakdown $f --no-model --out edge/rep_$(basename $n) >/dev/null
  echo "== $(basename $n)"
  grep -E '^\| (missing or duplicate rows|partial window|parts sum)' edge/rep_$(basename $n)/diagnosis.md
  grep -E '^\| Daily active players \| current against base \|' edge/rep_$(basename $n)/diagnosis.md | head -1
done
# the same table with an honest data_through (the export was taken on 12-01): every check passes
(cat data/header.md; echo "data_through: 2026-12-01 06:00") > edge/header_dt.md
rm -rf edge/rep_dt
$PY -m analyst_iv_diagnose diagnose --header edge/header_dt.md --breakdown edge/trunc_end.csv --no-model --out edge/rep_dt >/dev/null
echo "== trunc_end with data_through"
grep -E '^\| (window shape|partial window|missing or duplicate rows|parts sum)' edge/rep_dt/diagnosis.md
grep -E '^\| Daily active players \| current against base \| [0-9]' edge/rep_dt/diagnosis.md
