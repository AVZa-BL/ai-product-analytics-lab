#!/usr/bin/env bash
# whole-suite run of every uncovered mutant, one at a time, in the scratch copy unc/chk (never the sandbox)
D=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/classify
cd "$D"
while read -r id; do
  python3 -I cls.py reset "$D/unc/chk" >/dev/null 2>&1
  python3 -I cls.py apply "$D/unc/chk" "$D/unc/results.jsonl" "$id" >/dev/null 2>&1
  SECONDS=0
  out=$(timeout 1500 nice -n 15 python3 -I cls.py test "$D/unc/chk" -x -q --no-header --tb=line 2>&1)
  rc=$?
  python3 -I cls.py reset "$D/unc/chk" >/dev/null 2>&1
  echo "$id | rc $rc | ${SECONDS}s | $(echo "$out" | grep -E 'Error|assert|Failed|passed|failed|DID NOT' | head -2 | tr '\n' ' ' | cut -c1-260)"
done < "$D/unc/ids.txt"
echo "unc done"
