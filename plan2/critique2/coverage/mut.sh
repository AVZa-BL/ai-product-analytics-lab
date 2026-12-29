#!/usr/bin/env bash
# usage: mut.sh NAME FILE-RELATIVE-TO-src/analyst_iv_diagnose 'python regex old' 'new' TESTS...
set -u
name=$1; file=$2; old=$3; new=$4; shift 4
PY=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python
base=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/coverage
d=$base/m_$name
rm -rf $d; mkdir -p $d; cp -r $base/copy/src $d/src; ln -s $base/copy/tests $d/tests; cp $base/copy/pyproject.toml $d/
$PY - "$d/src/analyst_iv_diagnose/$file" "$old" "$new" <<'PYEOF'
import sys,re,pathlib
p=pathlib.Path(sys.argv[1]); t=p.read_text()
n=t.count(sys.argv[2])
if n!=1: print("MUTATION TARGET COUNT",n); sys.exit(3)
p.write_text(t.replace(sys.argv[2],sys.argv[3],1))
PYEOF
[ $? -eq 0 ] || exit 3
cd $d && PYTHONPATH=$d/src PYTHONDONTWRITEBYTECODE=1 timeout 900 $PY -m pytest -q -p no:cacheprovider -x "$@" 2>&1 | tail -4
