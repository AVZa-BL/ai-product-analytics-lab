#!/usr/bin/env bash
# usage: run.sh <label> <file-rel-to-src> <python regex old> <new> <pytest args...>
# Applies one change (exact string replace, must match once), runs the tests, restores the file byte for byte.
set -u
P2=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2
SB=$P2/sandbox2/analyst-iv-diagnose
label=$1; rel=$2; old=$3; new=$4; shift 4
f=$SB/src/analyst_iv_diagnose/$rel
cp -p "$f" "$P2/work/fixd-F2/mut/orig.$$"
python3 -I - "$f" "$old" "$new" <<'PY'
import sys
f, old, new = sys.argv[1:4]
t = open(f, encoding="utf-8").read()
assert t.count(old) == 1, (t.count(old), old)
open(f, "w", encoding="utf-8").write(t.replace(old, new))
PY
rc=$?
if [ $rc -ne 0 ]; then cp -p "$P2/work/fixd-F2/mut/orig.$$" "$f"; rm -f "$P2/work/fixd-F2/mut/orig.$$"; echo "$label: PATCH FAILED"; exit 1; fi
cd "${WD:-$SB}"
export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true
out=$($SB/.venv/bin/python -m pytest "$@" -q --no-header 2>&1 | tail -14)
cp -p "$P2/work/fixd-F2/mut/orig.$$" "$f"; rm -f "$P2/work/fixd-F2/mut/orig.$$"
echo "== $label"; echo "$out" | grep -E "^FAILED|passed|failed" | head -9
